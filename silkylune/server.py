"""HTTP server and router for Silkylune (HTML pages, JSON API, static files)."""

from __future__ import annotations

import gzip
import hmac
import http.cookies
import json
import mimetypes
import sys
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Mapping, Tuple

from .catalog import (
    DEFAULT_EFFECTS,
    MESSAGE_PRESETS,
    RESERVED_PATHS,
    THEMES,
    default_catalog_payload,
)
from .codes import is_valid_code_format
from .config import Config
from .db import GreetingRecord, GreetingRepository, open_repository
from .pages import (
    build_share_url,
    build_whatsapp_url,
    render_admin_dashboard,
    render_admin_login,
    render_create_page,
    render_created_page,
    render_error_page,
    render_gallery_page,
    render_homepage,
    render_manage_page,
    render_recipient_experience,
    render_report_page,
    render_static_page,
)
from .security import (
    AdminSessionStore,
    RateLimiter,
    base_security_headers,
    sign_value,
    unsign_value,
    verify_password,
)
from .validation import validate_greeting_input, validate_report_input

STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_BODY_BYTES = 64 * 1024  # 64 KiB cap protects against oversized payload abuse
ADMIN_COOKIE_NAME = "silkylune_admin_session"


class SilkyluneApp:
    """Shared application state wired to the HTTP request handler."""

    def __init__(self, config: Config, repo: GreetingRepository | None = None) -> None:
        self.config = config
        self.repo = repo or open_repository(config)
        self.rate_limiter = RateLimiter()
        self.sessions = AdminSessionStore()
        self.repo.expire_old_greetings()

    def verify_admin_credentials(self, username: str, password: str) -> bool:
        if not self.config.admin_configured:
            return False
        if not hmac.compare_digest(username.strip(), self.config.admin_username):
            return False
        if self.config.admin_password_hash:
            return verify_password(password, self.config.admin_password_hash)
        return hmac.compare_digest(password, self.config.admin_password)

    def make_server(self) -> ThreadingHTTPServer:
        app = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            server_version = "Silkylune"
            sys_version = ""

            def setup(self) -> None:
                super().setup()
                try:
                    self.connection.settimeout(15.0)
                except OSError:
                    pass

            def log_message(self, format: str, *args: object) -> None:
                # Avoid logging full greeting codes or query strings containing personal data.
                pass

            def _is_compressible(self, content_type: str) -> bool:
                return content_type.startswith("text/") or content_type.startswith(
                    ("application/json", "application/javascript", "image/svg+xml")
                )

            def _client_key(self) -> str:
                if app.config.trust_proxy_headers:
                    forwarded = self.headers.get("X-Forwarded-For", "")
                    if forwarded:
                        return forwarded.split(",", 1)[0].strip()
                return self.client_address[0] if self.client_address else "unknown"

            def _send_bytes(
                self,
                status: int,
                body: bytes,
                content_type: str,
                *,
                private_page: bool = False,
                extra_headers: Mapping[str, str] | None = None,
            ) -> None:
                compressible = self._is_compressible(content_type)
                accept_enc = self.headers.get("Accept-Encoding", "").lower()
                use_gzip = compressible and "gzip" in accept_enc and len(body) >= 1024
                payload = gzip.compress(body, compresslevel=5) if use_gzip else body
                try:
                    self.send_response(status)
                    self.send_header("Content-Type", content_type)
                    self.send_header("Content-Length", str(len(payload)))
                    if compressible:
                        self.send_header("Vary", "Accept-Encoding")
                    if use_gzip:
                        self.send_header("Content-Encoding", "gzip")
                    for key, val in base_security_headers(
                        private_page=private_page,
                        hsts=app.config.cookie_secure,
                    ).items():
                        self.send_header(key, val)
                    if extra_headers:
                        for key, val in extra_headers.items():
                            self.send_header(key, val)
                    self.end_headers()
                    if self.command != "HEAD":
                        self.wfile.write(payload)
                except (BrokenPipeError, ConnectionResetError, TimeoutError, OSError):
                    return

            def _send_html(
                self,
                status: int,
                html_body: str,
                *,
                private_page: bool = False,
                extra_headers: Mapping[str, str] | None = None,
            ) -> None:
                self._send_bytes(
                    status,
                    html_body.encode("utf-8"),
                    "text/html; charset=utf-8",
                    private_page=private_page,
                    extra_headers=extra_headers,
                )

            def _send_json(
                self,
                status: int,
                payload: object,
                *,
                private_page: bool = True,
                extra_headers: Mapping[str, str] | None = None,
            ) -> None:
                raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self._send_bytes(
                    status,
                    raw,
                    "application/json; charset=utf-8",
                    private_page=private_page,
                    extra_headers=extra_headers,
                )

            def _redirect(
                self,
                location: str,
                *,
                status: int = HTTPStatus.SEE_OTHER,
                extra_headers: Mapping[str, str] | None = None,
            ) -> None:
                headers = {"Location": location}
                if extra_headers:
                    headers.update(extra_headers)
                self._send_bytes(status, b"", "text/plain; charset=utf-8", private_page=True, extra_headers=headers)

            def _read_body(self) -> Tuple[bytes | None, str | None]:
                raw_len = self.headers.get("Content-Length", "0")
                try:
                    length = int(raw_len)
                except ValueError:
                    return None, "Invalid Content-Length header."
                if length < 0 or length > MAX_BODY_BYTES:
                    return None, "Request payload is too large."
                if length == 0:
                    return b"", None
                return self.rfile.read(length), None

            def _parse_form(self, raw: bytes) -> Dict[str, str]:
                parsed = urllib.parse.parse_qs(raw.decode("utf-8", errors="replace"), keep_blank_values=True)
                return {k: v[-1] if v else "" for k, v in parsed.items()}

            def _parse_json(self, raw: bytes) -> Tuple[Dict[str, Any] | None, str | None]:
                if not raw:
                    return {}, None
                try:
                    data = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    return None, "Invalid JSON payload."
                if not isinstance(data, dict):
                    return None, "JSON body must be an object."
                return data, None

            def _get_admin_session(self) -> Tuple[str | None, Dict[str, object] | None]:
                raw_cookie = self.headers.get("Cookie", "")
                if not raw_cookie:
                    return None, None
                jar = http.cookies.SimpleCookie()
                try:
                    jar.load(raw_cookie)
                except http.cookies.CookieError:
                    return None, None
                morsel = jar.get(ADMIN_COOKIE_NAME)
                if not morsel:
                    return None, None
                session_id = unsign_value(morsel.value, app.config.secret_key)
                if not session_id:
                    return None, None
                return session_id, app.sessions.get(session_id)

            def _build_session_cookie(self, value: str, max_age: int) -> str:
                parts = [
                    f"{ADMIN_COOKIE_NAME}={value}",
                    f"Max-Age={max_age}",
                    "Path=/",
                    "HttpOnly",
                    "SameSite=Lax",
                ]
                if app.config.cookie_secure:
                    parts.append("Secure")
                return "; ".join(parts)

            def _extract_lookup_code(self, raw_value: str) -> str:
                text = raw_value.strip()
                if not text:
                    return ""
                if "/" in text:
                    parsed_u = urllib.parse.urlsplit(text)
                    text = (parsed_u.path or text).strip("/").split("/")[-1]
                return text.strip()

            def _rate_limit_response(self, scope: str, limit: int, window: int, *, as_json: bool = False) -> bool:
                allowed, retry_after = app.rate_limiter.check(scope, self._client_key(), limit, window)
                if allowed:
                    return True
                extra = {"Retry-After": str(retry_after)}
                if as_json:
                    self._send_json(
                        HTTPStatus.TOO_MANY_REQUESTS,
                        {"error": "Too many requests. Please try again shortly."},
                        extra_headers=extra,
                    )
                else:
                    self._send_html(
                        HTTPStatus.TOO_MANY_REQUESTS,
                        render_error_page(
                            status_code=429,
                            eyebrow="Slow down",
                            title="Too many requests",
                            message="We paused requests briefly to keep Silkylune reliable. Please wait a moment and try again.",
                            cta_label="Return home",
                            cta_href="/",
                        ),
                        private_page=True,
                        extra_headers=extra,
                    )
                return False

            def _serve_static(self, rel_path: str) -> None:
                clean = rel_path.lstrip("/")
                if ".." in clean or clean.startswith("/") or "\\" in clean:
                    self._send_html(
                        HTTPStatus.NOT_FOUND,
                        render_error_page(
                            status_code=404,
                            eyebrow="404",
                            title="File not found",
                            message="That asset does not exist.",
                        ),
                        private_page=True,
                    )
                    return
                candidate = (STATIC_DIR / clean).resolve()
                if not str(candidate).startswith(str(STATIC_DIR.resolve())) or not candidate.is_file():
                    self._send_html(
                        HTTPStatus.NOT_FOUND,
                        render_error_page(
                            status_code=404,
                            eyebrow="404",
                            title="File not found",
                            message="That asset does not exist.",
                        ),
                        private_page=True,
                    )
                    return
                content_type, _ = mimetypes.guess_type(candidate.name)
                if candidate.suffix == ".svg":
                    content_type = "image/svg+xml"
                elif candidate.suffix == ".css":
                    content_type = "text/css; charset=utf-8"
                elif candidate.suffix == ".js":
                    content_type = "application/javascript; charset=utf-8"
                elif not content_type:
                    content_type = "application/octet-stream"
                self._send_bytes(
                    HTTPStatus.OK,
                    candidate.read_bytes(),
                    content_type,
                    extra_headers={"Cache-Control": "public, max-age=86400"},
                )

            def _handle_greeting_lookup_html(self, code: str, query: Dict[str, list[str]]) -> None:
                if not self._rate_limit_response(
                    "lookup",
                    app.config.lookup_rate_limit,
                    app.config.lookup_rate_window,
                ):
                    return
                auto_open = query.get("open", [""])[0] == "1"
                record, state = app.repo.get_by_code(code, increment_open=not auto_open)
                if state == "active" and record is not None:
                    self._send_html(
                        HTTPStatus.OK,
                        render_recipient_experience(record=record, is_preview=False, auto_open=auto_open),
                        private_page=True,
                    )
                    return
                if state == "deleted":
                    self._send_html(
                        HTTPStatus.GONE,
                        render_error_page(
                            status_code=410,
                            eyebrow="Unavailable",
                            title="This greeting is no longer available",
                            message="The creator has removed this greeting. You can still make a new one in under a minute.",
                        ),
                        private_page=True,
                    )
                    return
                if state == "expired":
                    self._send_html(
                        HTTPStatus.GONE,
                        render_error_page(
                            status_code=410,
                            eyebrow="Expired",
                            title="This greeting has expired",
                            message="This greeting link has passed its retention period and is no longer available.",
                        ),
                        private_page=True,
                    )
                    return
                if state == "disabled":
                    self._send_html(
                        HTTPStatus.GONE,
                        render_error_page(
                            status_code=410,
                            eyebrow="Unavailable",
                            title="This greeting is unavailable",
                            message="This greeting has been disabled and cannot be viewed.",
                        ),
                        private_page=True,
                    )
                    return
                self._send_html(
                    HTTPStatus.NOT_FOUND,
                    render_error_page(
                        status_code=404,
                        eyebrow="Not found",
                        title="We could not find that greeting",
                        message="Please double-check the link. It may have a typo or may no longer exist.",
                    ),
                    private_page=True,
                )

            def do_HEAD(self) -> None:
                self.do_GET()

            def do_GET(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                path = parsed.path
                query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)

                if path == "/":
                    self._send_html(HTTPStatus.OK, render_homepage(app.config.base_url))
                    return
                if path == "/robots.txt":
                    txt = (
                        "User-agent: *\n"
                        "Allow: /$\n"
                        "Allow: /gallery\n"
                        "Allow: /about\n"
                        "Allow: /help\n"
                        "Allow: /privacy\n"
                        "Allow: /terms\n"
                        "Disallow: /admin\n"
                        "Disallow: /manage\n"
                        "Disallow: /preview\n"
                        "Disallow: /report\n"
                        "Disallow: /api/\n"
                    )
                    self._send_bytes(HTTPStatus.OK, txt.encode("utf-8"), "text/plain; charset=utf-8")
                    return
                if path.startswith("/static/"):
                    self._serve_static(path[len("/static/"):])
                    return
                if path == "/favicon.svg":
                    self._serve_static("favicon.svg")
                    return
                if path == "/gallery":
                    style = query.get("style", ["All"])[0]
                    occasion = query.get("occasion", ["all"])[0]
                    self._send_html(HTTPStatus.OK, render_gallery_page(style, occasion))
                    return
                if path == "/create":
                    theme_q = query.get("theme", [None])[0]
                    self._send_html(
                        HTTPStatus.OK,
                        render_create_page(selected_theme_override=theme_q),
                        private_page=True,
                    )
                    return
                if path == "/preview":
                    theme_q = query.get("theme", ["midnight-galaxy"])[0]
                    valid_themes = {t.id for t in THEMES}
                    theme_id = theme_q if theme_q in valid_themes else "midnight-galaxy"
                    auto_open = query.get("open", [""])[0] == "1"
                    sample = MESSAGE_PRESETS[0]
                    demo = GreetingRecord(
                        code="preview",
                        occasion="new-year",
                        template_id=theme_id,
                        recipient_name="Maya",
                        sender_name="Alex",
                        message=sample.text,
                        personal_note="P.S. Thank you for making this past year brighter.",
                        final_quote=sample.final_quote,
                        settings={**DEFAULT_EFFECTS, "sound_enabled": True},
                        status="active",
                        created_at="",
                        expires_at=None,
                        open_count=0,
                    )
                    self._send_html(
                        HTTPStatus.OK,
                        render_recipient_experience(
                            record=demo,
                            is_preview=True,
                            auto_open=auto_open,
                            back_to_create_url=f"/create?theme={urllib.parse.quote(theme_id, safe='')}",
                        ),
                        private_page=True,
                    )
                    return
                if path in {"/about", "/help", "/privacy", "/terms"}:
                    self._send_html(HTTPStatus.OK, render_static_page(path.lstrip("/")))
                    return
                if path == "/manage":
                    code_q = query.get("code", [""])[0][:24]
                    self._send_html(HTTPStatus.OK, render_manage_page(code=code_q), private_page=True)
                    return
                if path == "/report":
                    code_q = query.get("code", [""])[0][:24]
                    self._send_html(HTTPStatus.OK, render_report_page(code=code_q), private_page=True)
                    return
                if path in {"/admin", "/admin/"}:
                    _, session = self._get_admin_session()
                    if session is None:
                        self._send_html(
                            HTTPStatus.OK,
                            render_admin_login(admin_configured=app.config.admin_configured),
                            private_page=True,
                        )
                        return
                    raw_lookup = query.get("code", [""])[0]
                    lookup_code = self._extract_lookup_code(raw_lookup)
                    lookup_record = app.repo.admin_lookup(lookup_code) if lookup_code else None
                    g_filter = query.get("gstatus", ["all"])[0].lower()
                    if g_filter not in {"all", "active", "disabled", "expired", "deleted"}:
                        g_filter = "all"
                    r_filter = query.get("rstatus", ["all"])[0].lower()
                    if r_filter not in {"all", "open", "reviewed", "dismissed"}:
                        r_filter = "all"
                    flash = query.get("flash", [None])[0]
                    flash_kind = query.get("kind", ["info"])[0]
                    if flash_kind not in {"info", "success", "danger"}:
                        flash_kind = "info"
                    show_ephemeral_warning = (
                        app.config.is_production
                        and app.repo.engine == "sqlite"
                        and not app.config.sqlite_persistent
                    )
                    self._send_html(
                        HTTPStatus.OK,
                        render_admin_dashboard(
                            username=str(session["username"]),
                            csrf_token=str(session["csrf_token"]),
                            stats=app.repo.admin_stats(),
                            reports=app.repo.admin_list_reports(status_filter=r_filter),
                            audit_logs=app.repo.admin_list_audit(),
                            recent_greetings=app.repo.admin_list_recent_greetings(status_filter=g_filter),
                            template_summary=app.repo.admin_template_summary(),
                            greeting_filter=g_filter,
                            report_filter=r_filter,
                            lookup_code=lookup_code,
                            lookup_record=lookup_record,
                            lookup_attempted=bool(lookup_code),
                            flash_message=flash,
                            flash_kind=flash_kind,
                            db_healthy=app.repo.health_check(),
                            db_engine=app.repo.engine,
                            show_ephemeral_warning=show_ephemeral_warning,
                            retention_days=app.config.retention_days,
                        ),
                        private_page=True,
                    )
                    return

                # --- JSON API GET routes & health probes ---
                if path in {"/api/health", "/health", "/healthz"}:
                    healthy = app.repo.health_check()
                    self._send_json(
                        HTTPStatus.OK if healthy else HTTPStatus.SERVICE_UNAVAILABLE,
                        {
                            "status": "ok" if healthy else "error",
                            "database": "connected" if healthy else "error",
                            "engine": app.repo.engine,
                        },
                    )
                    return
                if path == "/api/templates":
                    self._send_json(HTTPStatus.OK, default_catalog_payload(), private_page=False)
                    return
                if path.startswith("/api/greetings/"):
                    if not self._rate_limit_response(
                        "lookup",
                        app.config.lookup_rate_limit,
                        app.config.lookup_rate_window,
                        as_json=True,
                    ):
                        return
                    code = path[len("/api/greetings/"):].strip("/")
                    if not is_valid_code_format(code):
                        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Greeting not found."})
                        return
                    record, state = app.repo.get_by_code(code, increment_open=False)
                    if state == "active" and record is not None:
                        self._send_json(HTTPStatus.OK, {"greeting": record.public_dict()})
                        return
                    if state in {"deleted", "expired", "disabled"}:
                        self._send_json(HTTPStatus.GONE, {"error": f"This greeting is {state}.", "status": state})
                        return
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Greeting not found."})
                    return

                # --- Single-segment recipient code route: /{code} ---
                segment = path.strip("/")
                if "/" not in segment and segment.lower() not in RESERVED_PATHS and is_valid_code_format(segment):
                    self._handle_greeting_lookup_html(segment, query)
                    return

                self._send_html(
                    HTTPStatus.NOT_FOUND,
                    render_error_page(
                        status_code=404,
                        eyebrow="404",
                        title="Page not found",
                        message="We could not find that page or greeting link. Please check the URL and try again.",
                    ),
                    private_page=True,
                )

            def do_POST(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                path = parsed.path

                raw, read_err = self._read_body()
                if read_err or raw is None:
                    if path.startswith("/api/"):
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": read_err or "Invalid request."})
                    else:
                        self._send_html(
                            HTTPStatus.BAD_REQUEST,
                            render_error_page(
                                status_code=400,
                                eyebrow="400",
                                title="Request could not be processed",
                                message=read_err or "Invalid request payload.",
                            ),
                            private_page=True,
                        )
                    return

                if path == "/api/greetings":
                    if not self._rate_limit_response(
                        "create",
                        app.config.create_rate_limit,
                        app.config.create_rate_window,
                        as_json=True,
                    ):
                        return
                    data, json_err = self._parse_json(raw)
                    if json_err or data is None:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": json_err or "Invalid JSON."})
                        return
                    result = validate_greeting_input(data)
                    if not result.ok or result.data is None:
                        self._send_json(HTTPStatus.UNPROCESSABLE_ENTITY, {"errors": result.errors})
                        return
                    created = app.repo.create_greeting(result.data)
                    share_url = build_share_url(app.config.base_url, created.record.code)
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "code": created.record.code,
                            "share_url": share_url,
                            "whatsapp_url": build_whatsapp_url(f"I made a little surprise for you: {share_url}"),
                            "manage_url": f"{app.config.base_url.rstrip('/')}/manage?code={created.record.code}",
                            "delete_token": created.delete_token,
                            "greeting": created.record.public_dict(),
                        },
                    )
                    return

                if path == "/api/reports":
                    if not self._rate_limit_response(
                        "report",
                        app.config.report_rate_limit,
                        app.config.report_rate_window,
                        as_json=True,
                    ):
                        return
                    data, json_err = self._parse_json(raw)
                    if json_err or data is None:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": json_err or "Invalid JSON."})
                        return
                    code = str(data.get("code", "")).strip()
                    reason, details, errors = validate_report_input(data)
                    if not is_valid_code_format(code):
                        errors["code"] = "Please enter a valid greeting code."
                    if errors or reason is None:
                        self._send_json(HTTPStatus.UNPROCESSABLE_ENTITY, {"errors": errors})
                        return
                    saved = app.repo.create_report(code, reason, details or "")
                    if not saved:
                        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Greeting not found."})
                        return
                    self._send_json(HTTPStatus.CREATED, {"status": "received"})
                    return

                form = self._parse_form(raw)

                if path == "/preview":
                    result = validate_greeting_input(form)
                    if not result.ok or result.data is None:
                        self._send_html(
                            HTTPStatus.UNPROCESSABLE_ENTITY,
                            render_create_page(values=form, errors=result.errors),
                            private_page=True,
                        )
                        return
                    preview_record = GreetingRecord(
                        code="preview",
                        occasion=result.data.occasion,
                        template_id=result.data.template_id,
                        recipient_name=result.data.recipient_name,
                        sender_name=result.data.sender_name,
                        message=result.data.message,
                        personal_note=result.data.personal_note,
                        final_quote=result.data.final_quote,
                        settings=result.data.settings,
                        status="active",
                        created_at="",
                        expires_at=None,
                        open_count=0,
                    )
                    self._send_html(
                        HTTPStatus.OK,
                        render_recipient_experience(
                            record=preview_record,
                            is_preview=True,
                            auto_open=False,
                            back_to_create_url=f"/create?theme={urllib.parse.quote(result.data.template_id, safe='')}",
                        ),
                        private_page=True,
                    )
                    return

                if path == "/create":
                    if not self._rate_limit_response(
                        "create",
                        app.config.create_rate_limit,
                        app.config.create_rate_window,
                    ):
                        return
                    result = validate_greeting_input(form)
                    if not result.ok or result.data is None:
                        self._send_html(
                            HTTPStatus.UNPROCESSABLE_ENTITY,
                            render_create_page(values=form, errors=result.errors),
                            private_page=True,
                        )
                        return
                    created = app.repo.create_greeting(result.data)
                    self._send_html(
                        HTTPStatus.CREATED,
                        render_created_page(
                            base_url=app.config.base_url,
                            record=created.record,
                            delete_token=created.delete_token,
                        ),
                        private_page=True,
                    )
                    return

                if path == "/manage":
                    if not self._rate_limit_response(
                        "manage",
                        app.config.create_rate_limit,
                        app.config.create_rate_window,
                    ):
                        return
                    code = form.get("code", "").strip()
                    token = form.get("delete_token", "").strip()
                    errs: Dict[str, str] = {}
                    if not is_valid_code_format(code):
                        errs["code"] = "Please enter a valid greeting code."
                    if not token:
                        errs["delete_token"] = "Please enter your private deletion key."
                    if errs:
                        self._send_html(
                            HTTPStatus.UNPROCESSABLE_ENTITY,
                            render_manage_page(code=code, errors=errs),
                            private_page=True,
                        )
                        return
                    outcome = app.repo.delete_with_token(code, token)
                    if outcome == "deleted":
                        self._send_html(
                            HTTPStatus.OK,
                            render_manage_page(
                                status_message="Your greeting has been permanently deleted and its personal details removed.",
                                status_kind="success",
                            ),
                            private_page=True,
                        )
                        return
                    if outcome == "already_deleted":
                        self._send_html(
                            HTTPStatus.OK,
                            render_manage_page(
                                code=code,
                                status_message="This greeting has already been deleted.",
                                status_kind="info",
                            ),
                            private_page=True,
                        )
                        return
                    self._send_html(
                        HTTPStatus.FORBIDDEN,
                        render_manage_page(
                            code=code,
                            status_message="The greeting code or private deletion key could not be verified.",
                            status_kind="danger",
                        ),
                        private_page=True,
                    )
                    return

                if path == "/report":
                    if not self._rate_limit_response(
                        "report",
                        app.config.report_rate_limit,
                        app.config.report_rate_window,
                    ):
                        return
                    code = form.get("code", "").strip()
                    reason, details, errs = validate_report_input(form)
                    if not is_valid_code_format(code):
                        errs["code"] = "Please enter a valid greeting code."
                    if errs or reason is None:
                        self._send_html(
                            HTTPStatus.UNPROCESSABLE_ENTITY,
                            render_report_page(code=code, errors=errs),
                            private_page=True,
                        )
                        return
                    saved = app.repo.create_report(code, reason, details or "")
                    if not saved:
                        self._send_html(
                            HTTPStatus.NOT_FOUND,
                            render_report_page(
                                code=code,
                                status_message="We could not find an active greeting for that code.",
                                status_kind="danger",
                            ),
                            private_page=True,
                        )
                        return
                    self._send_html(
                        HTTPStatus.OK,
                        render_report_page(
                            status_message="Thank you. Your report has been recorded for moderation review.",
                            status_kind="success",
                        ),
                        private_page=True,
                    )
                    return

                if path in {"/admin/login", "/admin/login/"}:
                    if not self._rate_limit_response("admin_login", 10, 300):
                        return
                    if not app.config.admin_configured:
                        self._send_html(
                            HTTPStatus.FORBIDDEN,
                            render_admin_login(admin_configured=False),
                            private_page=True,
                        )
                        return
                    username = form.get("username", "").strip()
                    password = form.get("password", "")
                    if not app.verify_admin_credentials(username, password):
                        self._send_html(
                            HTTPStatus.UNAUTHORIZED,
                            render_admin_login(
                                admin_configured=True,
                                error="Invalid username or password.",
                            ),
                            private_page=True,
                        )
                        return
                    sid, _ = app.sessions.create(username)
                    signed = sign_value(sid, app.config.secret_key)
                    self._redirect(
                        "/admin",
                        extra_headers={"Set-Cookie": self._build_session_cookie(signed, 8 * 3600)},
                    )
                    return

                if path in {"/admin/logout", "/admin/logout/"}:
                    sid, session = self._get_admin_session()
                    if session and app.sessions.verify_csrf(sid, form.get("csrf_token", "")):
                        app.sessions.destroy(sid)
                    self._redirect(
                        "/admin",
                        extra_headers={"Set-Cookie": self._build_session_cookie("", 0)},
                    )
                    return

                if path in {"/admin/moderate", "/admin/moderate/"}:
                    sid, session = self._get_admin_session()
                    if session is None:
                        self._redirect("/admin")
                        return
                    if not app.sessions.verify_csrf(sid, form.get("csrf_token", "")):
                        self._send_html(
                            HTTPStatus.FORBIDDEN,
                            render_error_page(
                                status_code=403,
                                eyebrow="Forbidden",
                                title="Invalid session token",
                                message="Please reload the admin page and try again.",
                                cta_label="Back to admin",
                                cta_href="/admin",
                            ),
                            private_page=True,
                        )
                        return
                    code = self._extract_lookup_code(form.get("code", ""))
                    action = form.get("action", "").strip()
                    note = form.get("note", "").strip()
                    keep_code = form.get("return_code", "").strip()
                    if not is_valid_code_format(code):
                        ok, msg = False, "Invalid greeting code."
                    else:
                        ok, msg = app.repo.admin_moderate(str(session["username"]), code, action, note)
                    kind = "success" if ok else "danger"
                    params = {"flash": msg, "kind": kind}
                    if keep_code and is_valid_code_format(keep_code):
                        params["code"] = keep_code
                    self._redirect(f"/admin?{urllib.parse.urlencode(params)}")
                    return

                if path in {"/admin/reports/dismiss", "/admin/reports/dismiss/"}:
                    sid, session = self._get_admin_session()
                    if session is None:
                        self._redirect("/admin")
                        return
                    if not app.sessions.verify_csrf(sid, form.get("csrf_token", "")):
                        self._redirect("/admin?flash=Invalid+session+token.&kind=danger")
                        return
                    try:
                        report_id = int(form.get("report_id", "0"))
                    except ValueError:
                        report_id = 0
                    if report_id <= 0:
                        ok, msg = False, "Invalid report ID."
                    else:
                        ok, msg = app.repo.admin_dismiss_report(str(session["username"]), report_id)
                    kind = "success" if ok else "danger"
                    self._redirect(f"/admin?{urllib.parse.urlencode({'flash': msg, 'kind': kind})}")
                    return

                if path in {"/admin/expire", "/admin/expire/"}:
                    sid, session = self._get_admin_session()
                    if session is None:
                        self._redirect("/admin")
                        return
                    if not app.sessions.verify_csrf(sid, form.get("csrf_token", "")):
                        self._redirect("/admin?flash=Invalid+session+token.&kind=danger")
                        return
                    count = app.repo.expire_old_greetings()
                    msg = f"Cleanup complete: {count} greeting(s) marked expired."
                    self._redirect(f"/admin?{urllib.parse.urlencode({'flash': msg, 'kind': 'success'})}")
                    return

                self._send_html(
                    HTTPStatus.NOT_FOUND,
                    render_error_page(
                        status_code=404,
                        eyebrow="404",
                        title="Page not found",
                        message="That endpoint does not exist.",
                    ),
                    private_page=True,
                )

            def do_DELETE(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                path = parsed.path
                if not path.startswith("/api/greetings/"):
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})
                    return
                if not self._rate_limit_response(
                    "delete",
                    app.config.create_rate_limit,
                    app.config.create_rate_window,
                    as_json=True,
                ):
                    return
                code = path[len("/api/greetings/"):].strip("/")
                if not is_valid_code_format(code):
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Greeting not found."})
                    return
                token = self.headers.get("X-Delete-Token", "").strip()
                if not token:
                    raw, err = self._read_body()
                    if err is None and raw:
                        data, jerr = self._parse_json(raw)
                        if jerr is None and data:
                            token = str(data.get("delete_token", "")).strip()
                if not token:
                    self._send_json(HTTPStatus.UNAUTHORIZED, {"error": "Deletion token required."})
                    return
                outcome = app.repo.delete_with_token(code, token)
                if outcome == "deleted":
                    self._send_json(HTTPStatus.OK, {"status": "deleted"})
                    return
                if outcome == "already_deleted":
                    self._send_json(HTTPStatus.GONE, {"status": "already_deleted"})
                    return
                if outcome == "not_found":
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Greeting not found."})
                    return
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Invalid deletion token."})

        class SilkyluneHTTPServer(ThreadingHTTPServer):
            allow_reuse_address = True
            daemon_threads = True

        orig_get = Handler.do_GET
        orig_post = Handler.do_POST
        orig_delete = Handler.do_DELETE

        def _handle_unexpected(handler: Handler, exc: Exception) -> None:
            print(f"[Silkylune] Unhandled error ({type(exc).__name__})", file=sys.stderr, flush=True)
            try:
                if handler.path.startswith("/api/"):
                    handler._send_json(
                        HTTPStatus.INTERNAL_SERVER_ERROR,
                        {"error": "An unexpected error occurred. Please try again."},
                    )
                else:
                    handler._send_html(
                        HTTPStatus.INTERNAL_SERVER_ERROR,
                        render_error_page(
                            status_code=500,
                            eyebrow="500",
                            title="Something went wrong",
                            message="We ran into an unexpected problem. Please wait a moment and try again.",
                            cta_label="Return home",
                            cta_href="/",
                        ),
                        private_page=True,
                    )
            except OSError:
                pass

        def safe_get(self: Handler) -> None:
            try:
                orig_get(self)
            except Exception as exc:
                _handle_unexpected(self, exc)

        def safe_post(self: Handler) -> None:
            try:
                orig_post(self)
            except Exception as exc:
                _handle_unexpected(self, exc)

        def safe_delete(self: Handler) -> None:
            try:
                orig_delete(self)
            except Exception as exc:
                _handle_unexpected(self, exc)

        Handler.do_GET = safe_get  # type: ignore[method-assign]
        Handler.do_POST = safe_post  # type: ignore[method-assign]
        Handler.do_DELETE = safe_delete  # type: ignore[method-assign]

        return SilkyluneHTTPServer((self.config.host, self.config.port), Handler)
