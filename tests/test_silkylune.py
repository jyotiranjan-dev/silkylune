"""Unit and HTTP integration tests for Silkylune."""

from __future__ import annotations

import http.cookiejar
import json
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta
from pathlib import Path

from silkylune.catalog import LIMITS, RESERVED_PATHS
from silkylune.codes import (
    generate_delete_token,
    generate_short_code,
    hash_delete_token,
    is_valid_code_format,
    verify_delete_token,
)
from silkylune.config import Config
from silkylune.db import GreetingRepository, format_iso, utc_now
from silkylune.pages import build_share_url, build_whatsapp_url
from silkylune.security import hash_password
from silkylune.server import SilkyluneApp
from silkylune.validation import validate_greeting_input


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class CodesAndValidationTests(unittest.TestCase):
    def test_short_code_format_and_uniqueness(self) -> None:
        codes = {generate_short_code(8) for _ in range(200)}
        self.assertEqual(len(codes), 200)
        for code in codes:
            self.assertTrue(is_valid_code_format(code))
            self.assertGreaterEqual(len(code), 8)
            self.assertNotIn(code.lower(), RESERVED_PATHS)

    def test_short_code_enforces_minimum_length_8(self) -> None:
        code = generate_short_code(4)
        self.assertGreaterEqual(len(code), 8)

    def test_delete_token_hashing_and_verification(self) -> None:
        token = generate_delete_token()
        stored_hash = hash_delete_token(token)
        self.assertNotEqual(token, stored_hash)
        self.assertTrue(verify_delete_token(token, stored_hash))
        self.assertFalse(verify_delete_token("wrong-token", stored_hash))
        self.assertFalse(verify_delete_token(token + "x", stored_hash))

    def test_validation_accepts_valid_input_and_trims(self) -> None:
        res = validate_greeting_input(
            {
                "occasion": "new-year",
                "template_id": "lunar-dream",
                "recipient_name": "  Maya  ",
                "sender_name": "  Alex ",
                "message": "  Happy New Year!\r\n\r\n\r\nWishing you peace.  ",
                "personal_note": "  See you soon! ",
                "final_quote": "  Bright days ahead. ",
                "settings": {"sound_enabled": True, "arbitrary_css": "body{display:none}"},
            }
        )
        self.assertTrue(res.ok)
        assert res.data is not None
        self.assertEqual(res.data.recipient_name, "Maya")
        self.assertEqual(res.data.sender_name, "Alex")
        self.assertEqual(res.data.message, "Happy New Year!\n\nWishing you peace.")
        self.assertTrue(res.data.settings["sound_enabled"])
        self.assertNotIn("arbitrary_css", res.data.settings)

    def test_validation_enforces_limits_and_allowlists(self) -> None:
        res = validate_greeting_input(
            {
                "occasion": "unsupported-occasion",
                "template_id": "hacker-theme",
                "recipient_name": "A" * (LIMITS["recipient_name_max"] + 1),
                "sender_name": "S" * (LIMITS["sender_name_max"] + 1),
                "message": "",
                "personal_note": "N" * (LIMITS["personal_note_max"] + 1),
                "final_quote": "Q" * (LIMITS["final_quote_max"] + 1),
            }
        )
        self.assertFalse(res.ok)
        for field in (
            "occasion",
            "template_id",
            "recipient_name",
            "sender_name",
            "message",
            "personal_note",
            "final_quote",
        ):
            self.assertIn(field, res.errors)

    def test_whatsapp_share_url_encoding(self) -> None:
        share_url = build_share_url("https://silkylune.com", "aB3x9K2m")
        self.assertEqual(share_url, "https://silkylune.com/aB3x9K2m")
        wa_url = build_whatsapp_url(f"I made a little surprise for you: {share_url}")
        self.assertTrue(wa_url.startswith("https://wa.me/?text="))
        parsed = urllib.parse.urlsplit(wa_url)
        decoded = urllib.parse.parse_qs(parsed.query)["text"][0]
        self.assertIn(share_url, decoded)


class RepositoryTests(unittest.TestCase):
    def test_collision_retry_generates_unique_code(self) -> None:
        sequence = iter(["DupCode1", "DupCode1", "UniqueC2"])
        repo = GreetingRepository(
            Path(":memory:"),
            code_length=8,
            code_generator=lambda _n: next(sequence),
        )
        try:
            inp = validate_greeting_input(
                {
                    "occasion": "new-year",
                    "template_id": "midnight-galaxy",
                    "recipient_name": "Maya",
                    "message": "Warm wishes!",
                }
            ).data
            assert inp is not None
            first = repo.create_greeting(inp)
            second = repo.create_greeting(inp)
            self.assertEqual(first.record.code, "DupCode1")
            self.assertEqual(second.record.code, "UniqueC2")
        finally:
            repo.close()

    def test_delete_scrubs_personal_fields_and_requires_valid_token(self) -> None:
        repo = GreetingRepository(Path(":memory:"))
        try:
            inp = validate_greeting_input(
                {
                    "occasion": "new-year",
                    "template_id": "golden-celebration",
                    "recipient_name": "SecretName",
                    "sender_name": "SecretSender",
                    "message": "Private message text",
                    "personal_note": "Private note",
                    "final_quote": "Private quote",
                }
            ).data
            assert inp is not None
            created = repo.create_greeting(inp)
            code = created.record.code

            self.assertEqual(repo.delete_with_token(code, "badtoken" * 4), "unauthorized")
            record, state = repo.get_by_code(code)
            self.assertEqual(state, "active")
            assert record is not None
            self.assertEqual(record.recipient_name, "SecretName")

            self.assertEqual(repo.delete_with_token(code, created.delete_token), "deleted")
            self.assertEqual(repo.delete_with_token(code, created.delete_token), "already_deleted")
            record_after, state_after = repo.get_by_code(code)
            self.assertIsNone(record_after)
            self.assertEqual(state_after, "deleted")

            raw = repo.admin_lookup(code)
            assert raw is not None
            self.assertEqual(raw.recipient_name, "")
            self.assertEqual(raw.sender_name, "")
            self.assertEqual(raw.message, "")
            self.assertEqual(raw.personal_note, "")
            self.assertEqual(raw.final_quote, "")
        finally:
            repo.close()

    def test_expired_greeting_state(self) -> None:
        repo = GreetingRepository(Path(":memory:"))
        try:
            inp = validate_greeting_input(
                {
                    "occasion": "new-year",
                    "template_id": "minimal-elegance",
                    "recipient_name": "Jordan",
                    "message": "Happy New Year!",
                }
            ).data
            assert inp is not None
            created = repo.create_greeting(inp)
            past = format_iso(utc_now() - timedelta(days=2))
            with repo._lock:
                repo._conn.execute("UPDATE greetings SET expires_at = ? WHERE code = ?", (past, created.record.code))
                repo._conn.commit()
            record, state = repo.get_by_code(created.record.code)
            self.assertIsNone(record)
            self.assertEqual(state, "expired")
        finally:
            repo.close()


class HttpIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.admin_password = "Strong-Test-Password-123!"
        self.config = Config(
            env="development",
            host="127.0.0.1",
            port=0,
            base_url="https://silkylune.com",
            db_path=self.db_path,
            code_length=8,
            retention_days=365,
            create_rate_limit=20,
            create_rate_window=60,
            lookup_rate_limit=50,
            lookup_rate_window=60,
            report_rate_limit=10,
            report_rate_window=60,
            admin_username="admin",
            admin_password="",
            admin_password_hash=hash_password(self.admin_password, iterations=20_000),
            secret_key="test-secret-key",
            cookie_secure=False,
            trust_proxy_headers=False,
        )
        self.app = SilkyluneApp(self.config)
        self.server = self.app.make_server()
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.app.repo.close()
        self.tmpdir.cleanup()

    def _request(
        self,
        method: str,
        path: str,
        *,
        data: bytes | None = None,
        headers: dict[str, str] | None = None,
        opener: urllib.request.OpenerDirector | None = None,
    ) -> tuple[int, dict[str, str], str]:
        req = urllib.request.Request(
            f"{self.base}{path}",
            data=data,
            headers=headers or {},
            method=method,
        )
        open_fn = opener.open if opener else urllib.request.urlopen
        try:
            with open_fn(req) as resp:
                return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            try:
                return err.code, {k.lower(): v for k, v in err.headers.items()}, err.read().decode("utf-8")
            finally:
                err.close()

    def test_public_pages_and_static_assets(self) -> None:
        for path, snippet in (
            ("/", "Make someone's moment unforgettable."),
            ("/", "hero-preview-frame"),
            ("/", "hero-actions--pair"),
            ("/", "styles.css?v=7"),
            ("/", "Explore 26 themes"),
            ("/", "Emerald Velvet"),
            ("/", "Cherry Blossom"),
            ("/health", '"status": "ok"'),
            ("/healthz", '"database": "connected"'),
            ("/gallery", "Explore themes"),
            ("/gallery?style=Cosmic", "Sapphire Starlight"),
            ("/gallery?style=Cosmic", "Bioluminescent Tide"),
            ("/gallery?style=Festive", "Crimson Gala"),
            ("/gallery?style=Festive", "Starburst Fireworks"),
            ("/gallery?style=Warm", "Lotus Pond"),
            ("/gallery?style=Warm", "Terracotta Sun"),
            ("/gallery?style=Minimal", "Matcha Mist"),
            ("/gallery?style=Minimal", "Rose Quartz"),
            ("/gallery?style=Minimal", "Slate Monograph"),
            ("/create", "Create a greeting"),
            ("/create", "stage-emblem"),
            ("/create", "26 animated themes"),
            ("/preview?demo=1", "noindex"),
            ("/about", "About Silkylune"),
            ("/help", "Help &amp; FAQ"),
            ("/privacy", "Privacy Policy"),
            ("/terms", "Terms of Use"),
            ("/robots.txt", "Disallow: /admin"),
            ("/static/styles.css", "--color-violet-strong"),
            ("/static/app.js", "ambient-sound-btn"),
        ):
            status, _, body = self._request("GET", path)
            self.assertEqual(status, 200, f"GET {path} failed with {status}")
            self.assertIn(snippet, body, f"Missing {snippet!r} in {path}")

    def test_create_view_xss_escape_share_and_delete_flow(self) -> None:
        payload = json.dumps(
            {
                "occasion": "new-year",
                "template_id": "midnight-galaxy",
                "recipient_name": '<script>alert("xss")</script>',
                "sender_name": '<b>Bob</b>',
                "message": 'Happy New Year! <img src=x onerror="alert(1)">',
                "personal_note": "See you soon.",
                "final_quote": "Warm light ahead.",
                "settings": {"sound_enabled": False},
            }
        ).encode("utf-8")
        status, _, body = self._request(
            "POST",
            "/api/greetings",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 201)
        created = json.loads(body)
        code = created["code"]
        delete_token = created["delete_token"]

        self.assertTrue(is_valid_code_format(code))
        self.assertEqual(created["share_url"], f"https://silkylune.com/{code}")
        self.assertNotIn(delete_token, created["share_url"])
        self.assertNotIn(delete_token, created["whatsapp_url"])
        self.assertNotIn("id", created["greeting"])
        self.assertNotIn("delete_token_hash", created["greeting"])

        # Open recipient HTML page — verify safe escaping and noindex headers.
        r_status, r_headers, r_body = self._request("GET", f"/{code}")
        self.assertEqual(r_status, 200)
        self.assertIn("noindex", r_headers.get("x-robots-tag", ""))
        self.assertEqual(r_headers.get("referrer-policy"), "no-referrer")
        self.assertNotIn("<script>alert(", r_body)
        self.assertNotIn('<img src=x onerror="alert(1)">', r_body)
        self.assertIn("&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;", r_body)
        self.assertIn("&lt;img src=x onerror=&quot;alert(1)&quot;&gt;", r_body)

        # Reject deletion without valid token.
        d_unauth, _, _ = self._request("DELETE", f"/api/greetings/{code}")
        self.assertEqual(d_unauth, 401)
        d_bad, _, _ = self._request(
            "DELETE",
            f"/api/greetings/{code}",
            headers={"X-Delete-Token": "invalid" * 6},
        )
        self.assertEqual(d_bad, 403)

        # Valid deletion works and subsequent view returns 410 Gone.
        d_ok, _, _ = self._request(
            "DELETE",
            f"/api/greetings/{code}",
            headers={"X-Delete-Token": delete_token},
        )
        self.assertEqual(d_ok, 200)
        gone_status, _, gone_body = self._request("GET", f"/{code}")
        self.assertEqual(gone_status, 410)
        self.assertIn("no longer available", gone_body)

        # Unknown code returns 404.
        nf_status, _, _ = self._request("GET", "/NotReal99")
        self.assertEqual(nf_status, 404)

    def test_html_create_form_returns_share_screen_without_token_in_url(self) -> None:
        form = urllib.parse.urlencode(
            {
                "_form_submitted": "1",
                "occasion": "new-year",
                "template_id": "romantic-glow",
                "recipient_name": "Elena",
                "sender_name": "Sam",
                "message": "Wishing you a calm and joyful year.",
                "effect_starlight": "1",
                "effect_reveal_glow": "1",
            }
        ).encode("utf-8")
        status, headers, body = self._request(
            "POST",
            "/create",
            data=form,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(status, 201)
        self.assertIn("Your greeting is ready", body)
        self.assertIn("no-store", headers.get("cache-control", ""))
        self.assertIn("noindex", headers.get("x-robots-tag", ""))
        self.assertIn("Private deletion key (shown once)", body)

        # Also test non-JS HTML fallback opening (?open=1) on the created greeting.
        m_code = re.search(r"href=\"/([A-Za-z0-9]{8,24})\"", body)
        self.assertIsNotNone(m_code)
        code = m_code.group(1)
        open_status, _, open_body = self._request("GET", f"/{code}?open=1")
        self.assertEqual(open_status, 200)
        self.assertIn('data-opened="true"', open_body)
        self.assertIn("Elena", open_body)
        self.assertIn("Sam", open_body)

    def test_all_twenty_six_distinct_animated_themes_render(self) -> None:
        from silkylune.catalog import THEMES

        self.assertEqual(len(THEMES), 26)
        layout_styles = {t.layout_style for t in THEMES}
        self.assertEqual(len(layout_styles), 26, "Each theme must use a distinct layout style")
        bg_hexes = {t.bg_hex.lower() for t in THEMES}
        self.assertEqual(len(bg_hexes), 26, "Each theme must have a distinct background color")
        for theme in THEMES:
            status, _, body = self._request("GET", f"/preview?demo=1&theme={theme.id}")
            self.assertEqual(status, 200)
            self.assertIn(f"t-scene-{theme.id}", body)
            self.assertIn(f"layout-{theme.layout_style}", body)
            self.assertIn("emblem-svg", body)
            self.assertIn("reveal-seq-4", body)
            self.assertIn("divider-diamond", body)
            self.assertIn(f'name="theme-color" content="{theme.bg_hex}"', body)

    def test_admin_locked_when_unconfigured(self) -> None:
        locked_cfg = Config(
            **{
                **self.config.__dict__,
                "admin_password": "",
                "admin_password_hash": "",
                "db_path": Path(self.tmpdir.name) / "locked.db",
            }
        )
        locked_app = SilkyluneApp(locked_cfg)
        locked_server = locked_app.make_server()
        l_port = locked_server.server_address[1]
        l_thread = threading.Thread(target=locked_server.serve_forever, daemon=True)
        l_thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{l_port}/admin") as resp:
                self.assertEqual(resp.status, 200)
                text = resp.read().decode("utf-8")
            self.assertIn("Admin access is locked.", text)
            self.assertNotIn('action="/admin/login"', text)
        finally:
            locked_server.shutdown()
            locked_server.server_close()
            locked_app.repo.close()

    def test_admin_auth_csrf_report_and_moderation(self) -> None:
        # Create a greeting and report it.
        c_status, _, c_body = self._request(
            "POST",
            "/api/greetings",
            data=json.dumps(
                {
                    "occasion": "new-year",
                    "template_id": "midnight-galaxy",
                    "recipient_name": "Chris",
                    "message": "Hello there!",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(c_status, 201)
        code = json.loads(c_body)["code"]

        rep_status, _, _ = self._request(
            "POST",
            "/api/reports",
            data=json.dumps({"code": code, "reason": "spam", "details": "Test report"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(rep_status, 201)

        # Unauthenticated POST to /admin/moderate must redirect away and NOT mutate greeting.
        mod_unauth, mod_headers, _ = self._request(
            "POST",
            "/admin/moderate",
            data=urllib.parse.urlencode({"code": code, "action": "disable"}).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            opener=urllib.request.build_opener(NoRedirect()),
        )
        self.assertEqual(mod_unauth, 303)
        self.assertEqual(mod_headers.get("location"), "/admin")
        _, state_still = self.app.repo.get_by_code(code)
        self.assertEqual(state_still, "active")

        # Sign in as admin with cookie jar.
        jar = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        login_status, _, dash_body = self._request(
            "POST",
            "/admin/login",
            data=urllib.parse.urlencode({"username": "admin", "password": self.admin_password}).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            opener=opener,
        )
        self.assertEqual(login_status, 200)
        self.assertIn("Service overview", dash_body)
        self.assertIn(code, dash_body)

        match = re.search(r'name="csrf_token"\s+value="([^"]+)"', dash_body)
        self.assertIsNotNone(match)
        csrf = match.group(1)

        # Disable greeting with valid CSRF.
        mod_status, _, mod_dash = self._request(
            "POST",
            "/admin/moderate",
            data=urllib.parse.urlencode(
                {"csrf_token": csrf, "code": code, "action": "disable", "note": "Moderation test"}
            ).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            opener=opener,
        )
        self.assertEqual(mod_status, 200)
        self.assertIn("Moderation test", mod_dash)
        self.assertIn("Recent greetings", mod_dash)
        self.assertIn("Theme popularity", mod_dash)
        g_status, _, _ = self._request("GET", f"/{code}")
        self.assertEqual(g_status, 410)

        # Trailing slash /admin/ works and full pasted URL lookup resolves the code.
        slash_status, _, slash_body = self._request(
            "GET",
            f"/admin/?code={urllib.parse.quote(f'https://8000.inc1.devtunnels.ms/{code}', safe='')}",
            opener=opener,
        )
        self.assertEqual(slash_status, 200)
        self.assertIn(f"<code>{code}</code>", slash_body)
        self.assertIn("Restore", slash_body)

        # Deleting scrubs greeting; attempting to disable or restore afterwards must fail cleanly.
        ok_del, _ = self.app.repo.admin_moderate("admin", code, "delete", "Removed")
        self.assertTrue(ok_del)
        ok_dis, dis_msg = self.app.repo.admin_moderate("admin", code, "disable", "Should fail")
        self.assertFalse(ok_dis)
        self.assertIn("already deleted", dis_msg)
        ok_res, res_msg = self.app.repo.admin_moderate("admin", code, "restore", "Should fail")
        self.assertFalse(ok_res)
        self.assertIn("cannot be restored", res_msg)

        # Expiry cleanup action succeeds via CSRF-protected POST.
        exp_status, _, exp_body = self._request(
            "POST",
            "/admin/expire",
            data=urllib.parse.urlencode({"csrf_token": csrf}).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            opener=opener,
        )
        self.assertEqual(exp_status, 200)
        self.assertIn("Cleanup complete", exp_body)

    def test_rate_limiting_returns_429(self) -> None:
        self.app.config = Config(
            **{
                **self.config.__dict__,
                "create_rate_limit": 2,
                "create_rate_window": 60,
            }
        )
        payload = json.dumps(
            {
                "occasion": "new-year",
                "template_id": "midnight-galaxy",
                "recipient_name": "Sam",
                "message": "Cheers!",
            }
        ).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        s1, _, _ = self._request("POST", "/api/greetings", data=payload, headers=headers)
        s2, _, _ = self._request("POST", "/api/greetings", data=payload, headers=headers)
        s3, h3, _ = self._request("POST", "/api/greetings", data=payload, headers=headers)
        self.assertEqual(s1, 201)
        self.assertEqual(s2, 201)
        self.assertEqual(s3, 429)
        self.assertIn("retry-after", h3)

    def test_config_platform_port_overrides_local_dotenv(self) -> None:
        import os

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("SILKYLUNE_HOST=127.0.0.1\nSILKYLUNE_PORT=8000\n", encoding="utf-8")
            old_port = os.environ.get("PORT")
            old_sl_port = os.environ.get("SILKYLUNE_PORT")
            old_sl_host = os.environ.get("SILKYLUNE_HOST")
            try:
                os.environ["PORT"] = "9123"
                os.environ.pop("SILKYLUNE_PORT", None)
                os.environ.pop("SILKYLUNE_HOST", None)
                cfg = Config.from_env(project_root=root)
                self.assertEqual(cfg.port, 9123)
                self.assertEqual(cfg.host, "0.0.0.0")

                # RENDER_EXTERNAL_URL is used automatically when SILKYLUNE_BASE_URL is unset
                old_base = os.environ.pop("SILKYLUNE_BASE_URL", None)
                old_render = os.environ.get("RENDER_EXTERNAL_URL")
                try:
                    os.environ["RENDER_EXTERNAL_URL"] = "https://silkylune-demo.onrender.com/"
                    render_cfg = Config.from_env(project_root=root)
                    self.assertEqual(render_cfg.base_url, "https://silkylune-demo.onrender.com")
                finally:
                    if old_base is not None:
                        os.environ["SILKYLUNE_BASE_URL"] = old_base
                    if old_render is None:
                        os.environ.pop("RENDER_EXTERNAL_URL", None)
                    else:
                        os.environ["RENDER_EXTERNAL_URL"] = old_render
            finally:
                for key, val in (
                    ("PORT", old_port),
                    ("SILKYLUNE_PORT", old_sl_port),
                    ("SILKYLUNE_HOST", old_sl_host),
                ):
                    if val is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = val

    def test_secret_key_persists_beside_database(self) -> None:
        import os
        import stat

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old_secret = os.environ.pop("SILKYLUNE_SECRET_KEY", None)
            old_db = os.environ.get("SILKYLUNE_DB_PATH")
            try:
                os.environ["SILKYLUNE_DB_PATH"] = str(root / "data" / "silkylune.db")
                first = Config.from_env(project_root=root)
                second = Config.from_env(project_root=root)
                self.assertEqual(first.secret_key, second.secret_key)
                self.assertFalse(first.secret_key_ephemeral)
                self.assertEqual(first.secret_key_source, "file")
                key_file = root / "data" / ".silkylune_secret_key"
                self.assertTrue(key_file.is_file())
                if os.name != "nt":
                    self.assertEqual(stat.S_IMODE(key_file.stat().st_mode), 0o600)
            finally:
                if old_secret is not None:
                    os.environ["SILKYLUNE_SECRET_KEY"] = old_secret
                if old_db is None:
                    os.environ.pop("SILKYLUNE_DB_PATH", None)
                else:
                    os.environ["SILKYLUNE_DB_PATH"] = old_db

    def test_gzip_and_production_headers(self) -> None:
        import gzip

        req = urllib.request.Request(
            f"{self.base}/static/styles.css",
            headers={"Accept-Encoding": "gzip"},
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(resp.headers.get("Content-Encoding"), "gzip")
            self.assertIn("Accept-Encoding", resp.headers.get("Vary", ""))
            decompressed = gzip.decompress(resp.read()).decode("utf-8")
            self.assertIn("--color-violet-strong", decompressed)

        # Verify HSTS is emitted when cookie_secure=True.
        prod_cfg = Config(
            **{
                **self.config.__dict__,
                "env": "production",
                "cookie_secure": True,
                "db_path": Path(self.tmpdir.name) / "prod.db",
            }
        )
        prod_app = SilkyluneApp(prod_cfg)
        prod_server = prod_app.make_server()
        p_port = prod_server.server_address[1]
        p_thread = threading.Thread(target=prod_server.serve_forever, daemon=True)
        p_thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{p_port}/health") as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("max-age=31536000", resp.headers.get("Strict-Transport-Security", ""))
                self.assertEqual(resp.headers.get("Cross-Origin-Opener-Policy"), "same-origin")
        finally:
            prod_server.shutdown()
            prod_server.server_close()
            prod_app.repo.close()

    def test_preview_does_not_persist_greeting(self) -> None:
        before = self.app.repo.admin_stats()["total"]
        form = urllib.parse.urlencode(
            {
                "_form_submitted": "1",
                "occasion": "new-year",
                "template_id": "lunar-dream",
                "recipient_name": "Temporary",
                "message": "Should not save!",
            }
        ).encode("utf-8")
        status, _, body = self._request(
            "POST",
            "/preview",
            data=form,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(status, 200)
        self.assertIn("Preview mode", body)
        self.assertIn("Temporary", body)
        after = self.app.repo.admin_stats()["total"]
        self.assertEqual(before, after)

    def test_production_sqlite_shows_ephemeral_warning_and_health_engine(self) -> None:
        # /health includes engine name without leaking any connection string
        status, _, body = self._request("GET", "/health")
        self.assertEqual(status, 200)
        health = json.loads(body)
        self.assertEqual(health["engine"], "sqlite")

        # In production on SQLite without SILKYLUNE_PERSISTENT_DISK, /admin displays a clear warning
        prod_cfg = Config(
            **{
                **self.config.__dict__,
                "env": "production",
                "database_url": "",
                "sqlite_persistent": False,
                "db_path": Path(self.tmpdir.name) / "ephemeral_warn.db",
            }
        )
        prod_app = SilkyluneApp(prod_cfg)
        prod_server = prod_app.make_server()
        p_port = prod_server.server_address[1]
        p_thread = threading.Thread(target=prod_server.serve_forever, daemon=True)
        p_thread.start()
        try:
            jar = http.cookiejar.CookieJar()
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
            req = urllib.request.Request(
                f"http://127.0.0.1:{p_port}/admin/login",
                data=urllib.parse.urlencode({"username": "admin", "password": self.admin_password}).encode("utf-8"),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                method="POST",
            )
            with opener.open(req) as resp:
                self.assertEqual(resp.status, 200)
                dash = resp.read().decode("utf-8")
            self.assertIn("ephemeral storage detected", dash)
            self.assertIn("DATABASE_URL", dash)
        finally:
            prod_server.shutdown()
            prod_server.server_close()
            prod_app.repo.close()


class PostgresLayerTests(unittest.TestCase):
    """Test PostgreSQL URL normalization, SQL translation, rollback retry, and auto-reconnect."""

    def test_normalize_database_url(self) -> None:
        from silkylune.config import normalize_database_url

        self.assertEqual(
            normalize_database_url("postgres://u:p@ep-demo.neon.tech/neondb"),
            "postgresql://u:p@ep-demo.neon.tech/neondb?sslmode=prefer",
        )
        self.assertEqual(
            normalize_database_url("postgresql://u:p@ep-demo.neon.tech/neondb?sslmode=require"),
            "postgresql://u:p@ep-demo.neon.tech/neondb?sslmode=require",
        )
        self.assertEqual(
            normalize_database_url("postgresql://u:p@localhost:5432/silkylune"),
            "postgresql://u:p@localhost:5432/silkylune",
        )

    def test_sql_to_postgres_translation(self) -> None:
        from silkylune.db import sql_to_postgres

        ddl = "CREATE TABLE g (id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT)"
        self.assertEqual(
            sql_to_postgres(ddl),
            "CREATE TABLE g (id SERIAL PRIMARY KEY, code TEXT)",
        )
        self.assertEqual(
            sql_to_postgres("SELECT * FROM g WHERE code = ? AND status = ?"),
            "SELECT * FROM g WHERE code = %s AND status = %s",
        )

    def test_postgres_repository_collision_rollback_and_reconnect(self) -> None:
        import sqlite3 as _sqlite3
        from silkylune.db import PostgresGreetingRepository

        class FakeConnectionError(Exception):
            pass

        # Back a fake psycopg-style dict-row connection with in-memory SQLite so we
        # execute real SQL while verifying %s placeholders, rollback, and reconnect.
        backing = _sqlite3.connect(":memory:", check_same_thread=False)
        backing.row_factory = _sqlite3.Row
        state = {"rollbacks": 0, "connects": 0, "drop_next": False, "seen_placeholders": []}

        class FakePgConn:
            def execute(self, sql, params=()):
                if state["drop_next"]:
                    state["drop_next"] = False
                    raise FakeConnectionError("SSL connection has been closed unexpectedly")
                state["seen_placeholders"].append("%s" in sql or "?" not in sql)
                # Translate back to SQLite strictly inside the fake driver
                local_sql = sql.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT").replace("%s", "?")
                return backing.execute(local_sql, params)

            def commit(self):
                backing.commit()

            def rollback(self):
                state["rollbacks"] += 1
                backing.rollback()

            def close(self):
                pass

        def fake_connector(_url):
            state["connects"] += 1
            return FakePgConn(), (_sqlite3.IntegrityError,), (FakeConnectionError,)

        codes = iter(["SameCode", "SameCode", "NextCode"])
        repo = PostgresGreetingRepository(
            "postgresql://u:p@db.example/app",
            code_generator=lambda _n: next(codes),
            connector=fake_connector,
        )
        try:
            self.assertEqual(repo.engine, "postgresql")
            self.assertTrue(all(state["seen_placeholders"]))
            self.assertTrue(repo.health_check())

            inp = validate_greeting_input(
                {
                    "occasion": "new-year",
                    "template_id": "emerald-velvet",
                    "recipient_name": "Nora",
                    "message": "Cheers to the new year!",
                }
            ).data
            assert inp is not None
            first = repo.create_greeting(inp)
            second = repo.create_greeting(inp)
            self.assertEqual(first.record.code, "SameCode")
            self.assertEqual(second.record.code, "NextCode")
            self.assertEqual(state["rollbacks"], 1, "Postgres must rollback before retrying collision")

            # Simulate idle SSL connection drop — repository must reconnect transparently
            state["drop_next"] = True
            fetched, status = repo.get_by_code("SameCode", increment_open=True)
            self.assertEqual(status, "active")
            assert fetched is not None
            self.assertEqual(fetched.open_count, 1)
            self.assertEqual(state["connects"], 2)

            # Admin summary, stats, report, moderation, and delete all work cleanly
            self.assertTrue(repo.create_report("SameCode", "spam", "test"))
            stats = repo.admin_stats()
            self.assertEqual(stats["total"], 2)
            self.assertEqual(stats["total_opens"], 1)
            self.assertEqual(stats["open_reports"], 1)
            tpl = repo.admin_template_summary()
            self.assertTrue(any(row["id"] == "emerald-velvet" and row["total_uses"] == 2 for row in tpl))
            ok_mod, _ = repo.admin_moderate("admin", "SameCode", "disable", "check")
            self.assertTrue(ok_mod)
            self.assertEqual(repo.delete_with_token("NextCode", second.delete_token), "deleted")
        finally:
            backing.close()


if __name__ == "__main__":
    unittest.main()
