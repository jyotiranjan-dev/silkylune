"""Environment-driven application configuration for Silkylune."""

from __future__ import annotations

import os
import secrets
import urllib.parse
from dataclasses import dataclass
from pathlib import Path


def _parse_int(value: str | None, default: int, minimum: int = 0) -> int:
    if value is None or value.strip() == "":
        return default
    try:
        parsed = int(value.strip())
    except ValueError:
        return default
    return max(minimum, parsed)


def normalize_database_url(raw_url: str) -> str:
    """Normalize PostgreSQL connection URLs (e.g. Render's postgres:// -> postgresql://).

    Adds sslmode=prefer for non-local hosts when no explicit sslmode is supplied
    so both Render internal URLs and TLS-only managed databases (Neon/Supabase)
    connect cleanly.
    """
    url = raw_url.strip()
    if not url:
        return ""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        parsed = urllib.parse.urlsplit(url)
        host = (parsed.hostname or "").lower()
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        if host not in {"", "localhost", "127.0.0.1", "::1"} and "sslmode" not in params:
            params["sslmode"] = ["prefer"]
            query = urllib.parse.urlencode(params, doseq=True)
            url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, query, parsed.fragment))
    return url


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


SECRET_KEY_FILENAME = ".silkylune_secret_key"


def _load_or_create_secret_key(directory: Path) -> str:
    """Return a stable session-signing key stored beside the SQLite database.

    Hosts with a persistent disk (Render, Fly volumes) then keep admin sessions
    across deploys even when SILKYLUNE_SECRET_KEY is not configured. Returns an
    empty string when the directory is not writable.
    """
    key_path = directory / SECRET_KEY_FILENAME
    try:
        directory.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            generated = secrets.token_hex(32)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(generated + "\n")
            return generated
        existing = key_path.read_text(encoding="utf-8").strip()
        if existing:
            return existing
        regenerated = secrets.token_hex(32)
        fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(regenerated + "\n")
        return regenerated
    except OSError:
        return ""


def load_dotenv(path: Path) -> None:
    """Load simple KEY=VALUE lines from a local .env file without overriding os.environ."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True)
class Config:
    env: str
    host: str
    port: int
    base_url: str
    db_path: Path
    code_length: int
    retention_days: int
    create_rate_limit: int
    create_rate_window: int
    lookup_rate_limit: int
    lookup_rate_window: int
    report_rate_limit: int
    report_rate_window: int
    admin_username: str
    admin_password: str
    admin_password_hash: str
    secret_key: str
    cookie_secure: bool
    trust_proxy_headers: bool
    secret_key_ephemeral: bool = False
    secret_key_source: str = "env"
    database_url: str = ""
    sqlite_persistent: bool = False

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"

    @property
    def db_engine(self) -> str:
        return "postgresql" if self.database_url.startswith("postgresql://") else "sqlite"

    @property
    def admin_configured(self) -> bool:
        return bool(self.admin_username and (self.admin_password_hash or self.admin_password))

    @classmethod
    def from_env(cls, project_root: Path | None = None) -> "Config":
        root = project_root or Path(__file__).resolve().parent.parent
        # Capture platform-injected PORT / explicit host & port before reading local .env
        env_before_dotenv_has_port = bool(os.environ.get("PORT", "").strip())
        env_before_dotenv_has_sl_port = bool(os.environ.get("SILKYLUNE_PORT", "").strip())
        env_before_dotenv_has_sl_host = bool(os.environ.get("SILKYLUNE_HOST", "").strip())

        load_dotenv(root / ".env")

        env = os.environ.get("SILKYLUNE_ENV", "development").strip().lower() or "development"
        platform_port = os.environ.get("PORT", "").strip()

        if env_before_dotenv_has_port and not env_before_dotenv_has_sl_port:
            # Cloud hosts (Render, Railway, Fly, Cloud Run) inject PORT; never let a local .env shadow it.
            port = _parse_int(platform_port, 8000, minimum=0)
        else:
            port = _parse_int(os.environ.get("SILKYLUNE_PORT") or platform_port, 8000, minimum=0)

        if env_before_dotenv_has_port and not env_before_dotenv_has_sl_host:
            host = "0.0.0.0"
        else:
            default_host = "0.0.0.0" if (platform_port or env == "production") else "127.0.0.1"
            host = os.environ.get("SILKYLUNE_HOST", default_host).strip() or default_host

        display_host = "127.0.0.1" if host == "0.0.0.0" else host
        default_base = (
            os.environ.get("RENDER_EXTERNAL_URL", "").strip()
            or (f"http://{display_host}:{port}" if port else "http://127.0.0.1:8000")
        )
        base_url = (os.environ.get("SILKYLUNE_BASE_URL", default_base).strip() or default_base).rstrip("/")

        raw_db = os.environ.get("SILKYLUNE_DB_PATH", "data/silkylune.db").strip() or "data/silkylune.db"
        db_path = Path(raw_db)
        if not db_path.is_absolute():
            db_path = root / db_path

        # Enforce minimum 8 base62 characters per PRD & AGENTS.md
        code_length = _parse_int(os.environ.get("SILKYLUNE_CODE_LENGTH"), 8, minimum=8)
        retention_days = _parse_int(os.environ.get("SILKYLUNE_RETENTION_DAYS"), 365, minimum=0)

        secret_key = os.environ.get("SILKYLUNE_SECRET_KEY", "").strip()
        secret_key_source = "env"
        if not secret_key:
            secret_key = _load_or_create_secret_key(db_path.parent)
            secret_key_source = "file" if secret_key else "ephemeral"
        secret_key_ephemeral = not bool(secret_key)
        if secret_key_ephemeral:
            secret_key = secrets.token_hex(32)

        raw_db_url = (
            os.environ.get("SILKYLUNE_DATABASE_URL", "").strip()
            or os.environ.get("DATABASE_URL", "").strip()
        )
        database_url = normalize_database_url(raw_db_url) if raw_db_url else ""

        return cls(
            env=env,
            host=host,
            port=port,
            base_url=base_url,
            db_path=db_path,
            code_length=code_length,
            retention_days=retention_days,
            create_rate_limit=_parse_int(os.environ.get("SILKYLUNE_CREATE_RATE_LIMIT"), 15, minimum=1),
            create_rate_window=_parse_int(os.environ.get("SILKYLUNE_CREATE_RATE_WINDOW"), 300, minimum=1),
            lookup_rate_limit=_parse_int(os.environ.get("SILKYLUNE_LOOKUP_RATE_LIMIT"), 120, minimum=1),
            lookup_rate_window=_parse_int(os.environ.get("SILKYLUNE_LOOKUP_RATE_WINDOW"), 60, minimum=1),
            report_rate_limit=_parse_int(os.environ.get("SILKYLUNE_REPORT_RATE_LIMIT"), 10, minimum=1),
            report_rate_window=_parse_int(os.environ.get("SILKYLUNE_REPORT_RATE_WINDOW"), 300, minimum=1),
            admin_username=os.environ.get("SILKYLUNE_ADMIN_USERNAME", "admin").strip(),
            admin_password=os.environ.get("SILKYLUNE_ADMIN_PASSWORD", ""),
            admin_password_hash=os.environ.get("SILKYLUNE_ADMIN_PASSWORD_HASH", "").strip(),
            secret_key=secret_key,
            cookie_secure=_parse_bool(os.environ.get("SILKYLUNE_COOKIE_SECURE"), env == "production"),
            trust_proxy_headers=_parse_bool(os.environ.get("SILKYLUNE_TRUST_PROXY_HEADERS"), env == "production"),
            secret_key_ephemeral=secret_key_ephemeral,
            secret_key_source=secret_key_source,
            database_url=database_url,
            sqlite_persistent=_parse_bool(os.environ.get("SILKYLUNE_PERSISTENT_DISK"), False),
        )
