"""SQLite & PostgreSQL data layer, schema migrations, and repository functions for Silkylune.

Local development and unit tests use stdlib SQLite with zero external dependencies.
In production (Render, Railway, Fly, Neon, Supabase), setting DATABASE_URL (or
SILKYLUNE_DATABASE_URL) automatically switches Silkylune to PostgreSQL so greetings,
reports, and moderation logs survive every redeploy and restart.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from .catalog import ALLOWED_EFFECT_KEYS, DEFAULT_EFFECTS, LIMITS, OCCASIONS, THEMES
from .codes import generate_delete_token, generate_short_code, hash_delete_token, verify_delete_token
from .validation import GreetingInput


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def format_iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def sql_to_postgres(sql: str) -> str:
    """Convert internal ANSI SQLite queries/DDL to PostgreSQL syntax."""
    converted = sql.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    return converted.replace("?", "%s")


def _split_sql_statements(script: str) -> List[str]:
    return [stmt.strip() for stmt in script.split(";") if stmt.strip()]


@dataclass(frozen=True)
class GreetingRecord:
    code: str
    occasion: str
    template_id: str
    recipient_name: str
    sender_name: str
    message: str
    personal_note: str
    final_quote: str
    settings: Dict[str, bool]
    status: str
    created_at: str
    expires_at: Optional[str]
    open_count: int

    def public_dict(self) -> Dict[str, Any]:
        """Public representation — excludes internal DB IDs and deletion token hashes."""
        return {
            "code": self.code,
            "occasion": self.occasion,
            "template_id": self.template_id,
            "recipient_name": self.recipient_name,
            "sender_name": self.sender_name,
            "message": self.message,
            "personal_note": self.personal_note,
            "final_quote": self.final_quote,
            "settings": dict(self.settings),
            "status": self.status,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
        }


@dataclass(frozen=True)
class CreatedGreeting:
    record: GreetingRecord
    delete_token: str


MIGRATIONS: List[Tuple[int, str]] = [
    (
        1,
        f"""
        CREATE TABLE IF NOT EXISTS templates (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            occasion TEXT NOT NULL,
            style_group TEXT NOT NULL,
            mood TEXT NOT NULL,
            description TEXT NOT NULL,
            theme_tokens TEXT NOT NULL,
            animation_preset TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
        );

        CREATE TABLE IF NOT EXISTS greetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            occasion TEXT NOT NULL,
            template_id TEXT NOT NULL,
            recipient_name TEXT NOT NULL CHECK (length(recipient_name) <= {LIMITS['recipient_name_max']}),
            sender_name TEXT NOT NULL DEFAULT '' CHECK (length(sender_name) <= {LIMITS['sender_name_max']}),
            message TEXT NOT NULL CHECK (length(message) <= {LIMITS['message_max']}),
            personal_note TEXT NOT NULL DEFAULT '' CHECK (length(personal_note) <= {LIMITS['personal_note_max']}),
            final_quote TEXT NOT NULL DEFAULT '' CHECK (length(final_quote) <= {LIMITS['final_quote_max']}),
            settings_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'disabled', 'expired', 'deleted')),
            created_at TEXT NOT NULL,
            expires_at TEXT,
            deleted_at TEXT,
            delete_token_hash TEXT NOT NULL DEFAULT '',
            open_count INTEGER NOT NULL DEFAULT 0 CHECK (open_count >= 0)
        );

        CREATE INDEX IF NOT EXISTS idx_greetings_status_expires
            ON greetings (status, expires_at);

        CREATE INDEX IF NOT EXISTS idx_greetings_created_at
            ON greetings (created_at);

        CREATE TABLE IF NOT EXISTS abuse_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            greeting_code TEXT NOT NULL,
            reason TEXT NOT NULL,
            details TEXT NOT NULL DEFAULT '' CHECK (length(details) <= {LIMITS['report_note_max']}),
            status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'reviewed', 'dismissed')),
            created_at TEXT NOT NULL,
            FOREIGN KEY (greeting_code) REFERENCES greetings (code) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_abuse_reports_status
            ON abuse_reports (status, created_at);

        CREATE TABLE IF NOT EXISTS moderation_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_user TEXT NOT NULL,
            action TEXT NOT NULL,
            target_code TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );
        """,
    ),
]


class GreetingRepository:
    """Thread-safe repository supporting SQLite (default) and PostgreSQL (via DATABASE_URL)."""

    engine: str = "sqlite"

    def __init__(
        self,
        db_path: Path,
        code_length: int = 8,
        retention_days: int = 365,
        code_generator: Callable[[int], str] = generate_short_code,
    ) -> None:
        self.db_path = Path(db_path)
        self.code_length = max(8, int(code_length))
        self.retention_days = max(0, int(retention_days))
        self._code_generator = code_generator
        self._lock = threading.Lock()
        self.engine = "sqlite"
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: Any = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._integrity_errors: Tuple[type[BaseException], ...] = (sqlite3.IntegrityError,)
        self._connection_errors: Tuple[type[BaseException], ...] = ()
        self._configure()
        self.migrate()
        self.seed_templates()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _reconnect_locked(self) -> None:
        """Override in networked backends (PostgreSQL) to reopen dropped idle connections."""
        return

    def _configure(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON")
            if str(self.db_path) != ":memory:":
                self._conn.execute("PRAGMA journal_mode = WAL")
            self._conn.execute("PRAGMA busy_timeout = 5000")

    def _translate(self, sql: str) -> str:
        return sql

    def _exec_locked(self, sql: str, params: Sequence[Any] = ()) -> Any:
        query = self._translate(sql)
        try:
            return self._conn.execute(query, params)
        except self._connection_errors:
            self._reconnect_locked()
            return self._conn.execute(query, params)

    def _exec_script_locked(self, script: str) -> None:
        if self.engine == "sqlite":
            self._conn.executescript(script)
            return
        for stmt in _split_sql_statements(script):
            self._exec_locked(stmt)

    def _commit_locked(self) -> None:
        self._conn.commit()

    def _rollback_locked(self) -> None:
        try:
            self._conn.rollback()
        except Exception:
            pass

    def _row_dict(self, row: Any) -> Dict[str, Any]:
        if isinstance(row, dict):
            return dict(row)
        return dict(row)

    def migrate(self) -> None:
        with self._lock:
            self._exec_locked(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    applied_at TEXT NOT NULL
                )
                """
            )
            self._commit_locked()
            applied = {
                int(row["version"])
                for row in self._exec_locked("SELECT version FROM schema_migrations").fetchall()
            }
            now = format_iso(utc_now())
            for version, script in MIGRATIONS:
                if version in applied:
                    continue
                self._exec_script_locked(script)
                self._exec_locked(
                    "INSERT INTO schema_migrations (version, applied_at) VALUES (?, ?)",
                    (version, now),
                )
            self._commit_locked()

    def seed_templates(self) -> None:
        with self._lock:
            for theme in THEMES:
                tokens = json.dumps(
                    {
                        "bg": theme.bg_hex,
                        "surface": theme.surface_hex,
                        "accent": theme.accent_hex,
                        "secondary": theme.secondary_hex,
                        "text": theme.text_hex,
                        "muted": theme.muted_hex,
                    },
                    sort_keys=True,
                )
                self._exec_locked(
                    """
                    INSERT INTO templates (
                        id, name, occasion, style_group, mood, description,
                        theme_tokens, animation_preset, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ON CONFLICT(id) DO UPDATE SET
                        name = excluded.name,
                        occasion = excluded.occasion,
                        style_group = excluded.style_group,
                        mood = excluded.mood,
                        description = excluded.description,
                        theme_tokens = excluded.theme_tokens,
                        animation_preset = excluded.animation_preset
                    """,
                    (
                        theme.id,
                        theme.name,
                        "new-year",
                        theme.style_group,
                        theme.mood,
                        theme.description,
                        tokens,
                        theme.animation_preset,
                    ),
                )
            self._commit_locked()

    def health_check(self) -> bool:
        try:
            with self._lock:
                row = self._exec_locked("SELECT 1 AS ok").fetchone()
            return bool(row and row["ok"] == 1)
        except Exception:
            return False

    def create_greeting(self, data: GreetingInput, max_attempts: int = 8) -> CreatedGreeting:
        delete_token = generate_delete_token()
        delete_token_hash = hash_delete_token(delete_token)
        now = utc_now()
        created_at = format_iso(now)
        expires_at = format_iso(now + timedelta(days=self.retention_days)) if self.retention_days > 0 else None

        safe_settings = {
            key: bool(data.settings.get(key, DEFAULT_EFFECTS[key])) for key in ALLOWED_EFFECT_KEYS
        }
        settings_json = json.dumps(safe_settings, sort_keys=True)

        with self._lock:
            for _ in range(max_attempts):
                code = self._code_generator(self.code_length)
                try:
                    self._exec_locked(
                        """
                        INSERT INTO greetings (
                            code, occasion, template_id, recipient_name, sender_name,
                            message, personal_note, final_quote, settings_json,
                            status, created_at, expires_at, delete_token_hash
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?, ?, ?)
                        """,
                        (
                            code,
                            data.occasion,
                            data.template_id,
                            data.recipient_name,
                            data.sender_name,
                            data.message,
                            data.personal_note,
                            data.final_quote,
                            settings_json,
                            created_at,
                            expires_at,
                            delete_token_hash,
                        ),
                    )
                    self._commit_locked()
                    record = GreetingRecord(
                        code=code,
                        occasion=data.occasion,
                        template_id=data.template_id,
                        recipient_name=data.recipient_name,
                        sender_name=data.sender_name,
                        message=data.message,
                        personal_note=data.personal_note,
                        final_quote=data.final_quote,
                        settings=safe_settings,
                        status="active",
                        created_at=created_at or "",
                        expires_at=expires_at,
                        open_count=0,
                    )
                    return CreatedGreeting(record=record, delete_token=delete_token)
                except self._integrity_errors:
                    # PostgreSQL aborts the current transaction on constraint errors; rollback before retrying.
                    self._rollback_locked()
                    continue
        raise RuntimeError("Could not allocate a unique greeting code after multiple attempts.")

    def _row_to_record(self, row: Mapping[str, Any]) -> GreetingRecord:
        try:
            raw_settings = json.loads(row["settings_json"])
        except (TypeError, json.JSONDecodeError):
            raw_settings = {}
        safe_settings = {
            key: bool(raw_settings.get(key, DEFAULT_EFFECTS[key])) for key in ALLOWED_EFFECT_KEYS
        }
        return GreetingRecord(
            code=str(row["code"]),
            occasion=str(row["occasion"]),
            template_id=str(row["template_id"]),
            recipient_name=str(row["recipient_name"]),
            sender_name=str(row["sender_name"]),
            message=str(row["message"]),
            personal_note=str(row["personal_note"]),
            final_quote=str(row["final_quote"]),
            settings=safe_settings,
            status=str(row["status"]),
            created_at=str(row["created_at"]),
            expires_at=str(row["expires_at"]) if row["expires_at"] else None,
            open_count=int(row["open_count"]),
        )

    def get_by_code(self, code: str, increment_open: bool = False) -> Tuple[Optional[GreetingRecord], str]:
        """Fetch a greeting by opaque code. Returns (record, state) where state is active/not_found/deleted/disabled/expired."""
        with self._lock:
            row = self._exec_locked(
                """
                SELECT code, occasion, template_id, recipient_name, sender_name,
                       message, personal_note, final_quote, settings_json,
                       status, created_at, expires_at, open_count
                FROM greetings
                WHERE code = ?
                """,
                (code,),
            ).fetchone()
            if row is None:
                return None, "not_found"

            status = str(row["status"])
            expires_at = parse_iso(row["expires_at"])
            if status == "active" and expires_at is not None and expires_at <= utc_now():
                self._exec_locked(
                    "UPDATE greetings SET status = 'expired' WHERE code = ?",
                    (code,),
                )
                self._commit_locked()
                return None, "expired"

            if status != "active":
                return None, status

            if increment_open:
                self._exec_locked(
                    "UPDATE greetings SET open_count = open_count + 1 WHERE code = ?",
                    (code,),
                )
                self._commit_locked()
                row = self._exec_locked(
                    """
                    SELECT code, occasion, template_id, recipient_name, sender_name,
                           message, personal_note, final_quote, settings_json,
                           status, created_at, expires_at, open_count
                    FROM greetings
                    WHERE code = ?
                    """,
                    (code,),
                ).fetchone()
            return self._row_to_record(row), "active"

    def delete_with_token(self, code: str, delete_token: str) -> str:
        """Delete and scrub personal fields when code + delete token match.

        Returns one of: 'deleted', 'not_found', 'already_deleted', 'unauthorized'.
        """
        with self._lock:
            row = self._exec_locked(
                "SELECT status, delete_token_hash FROM greetings WHERE code = ?",
                (code,),
            ).fetchone()
            if row is None:
                return "not_found"
            stored_hash = str(row["delete_token_hash"])
            if row["status"] == "deleted" and not stored_hash:
                return "already_deleted"
            if not verify_delete_token(delete_token, stored_hash):
                return "unauthorized"
            now = format_iso(utc_now())
            self._exec_locked(
                """
                UPDATE greetings
                SET status = 'deleted',
                    recipient_name = '',
                    sender_name = '',
                    message = '',
                    personal_note = '',
                    final_quote = '',
                    delete_token_hash = '',
                    deleted_at = ?
                WHERE code = ?
                """,
                (now, code),
            )
            self._commit_locked()
            return "deleted"

    def create_report(self, code: str, reason: str, details: str) -> bool:
        """Record an abuse report for an existing greeting code."""
        with self._lock:
            row = self._exec_locked("SELECT status FROM greetings WHERE code = ?", (code,)).fetchone()
            if row is None or row["status"] == "deleted":
                return False
            self._exec_locked(
                """
                INSERT INTO abuse_reports (greeting_code, reason, details, status, created_at)
                VALUES (?, ?, ?, 'open', ?)
                """,
                (code, reason, details, format_iso(utc_now())),
            )
            self._commit_locked()
            return True

    def expire_old_greetings(self) -> int:
        """Mark past-due active greetings as expired."""
        now = format_iso(utc_now())
        with self._lock:
            cursor = self._exec_locked(
                """
                UPDATE greetings
                SET status = 'expired'
                WHERE status = 'active' AND expires_at IS NOT NULL AND expires_at <= ?
                """,
                (now,),
            )
            self._commit_locked()
            return max(0, int(cursor.rowcount or 0))

    # --- Admin operations (caller must enforce authenticated admin session + CSRF) ---

    def admin_stats(self) -> Dict[str, int]:
        with self._lock:
            counts = {
                "total": 0,
                "active": 0,
                "disabled": 0,
                "expired": 0,
                "deleted": 0,
                "total_opens": 0,
                "open_reports": 0,
                "active_templates": 0,
                "active_occasions": sum(1 for o in OCCASIONS if o.is_active),
            }
            for row in self._exec_locked(
                "SELECT status, COUNT(*) AS cnt, COALESCE(SUM(open_count), 0) AS opens FROM greetings GROUP BY status"
            ).fetchall():
                status = str(row["status"])
                cnt = int(row["cnt"])
                counts["total"] += cnt
                if status in counts:
                    counts[status] = cnt
                counts["total_opens"] += int(row["opens"])
            rep = self._exec_locked("SELECT COUNT(*) AS cnt FROM abuse_reports WHERE status = 'open'").fetchone()
            counts["open_reports"] = int(rep["cnt"]) if rep else 0
            tpl = self._exec_locked("SELECT COUNT(*) AS cnt FROM templates WHERE is_active = 1").fetchone()
            counts["active_templates"] = int(tpl["cnt"]) if tpl else 0
            return counts

    def admin_lookup(self, code: str) -> Optional[GreetingRecord]:
        with self._lock:
            row = self._exec_locked(
                """
                SELECT code, occasion, template_id, recipient_name, sender_name,
                       message, personal_note, final_quote, settings_json,
                       status, created_at, expires_at, open_count
                FROM greetings
                WHERE code = ?
                """,
                (code,),
            ).fetchone()
            return self._row_to_record(row) if row else None

    def admin_list_recent_greetings(self, status_filter: str = "all", limit: int = 30) -> List[Dict[str, Any]]:
        """List recent greeting metadata only (no private message text) for admin review."""
        allowed_statuses = {"active", "disabled", "expired", "deleted"}
        with self._lock:
            if status_filter in allowed_statuses:
                rows = self._exec_locked(
                    """
                    SELECT code, occasion, template_id, status, open_count, created_at, expires_at
                    FROM greetings
                    WHERE status = ?
                    ORDER BY id DESC
                    LIMIT ?
                    """,
                    (status_filter, limit),
                ).fetchall()
            else:
                rows = self._exec_locked(
                    """
                    SELECT code, occasion, template_id, status, open_count, created_at, expires_at
                    FROM greetings
                    ORDER BY id DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
            return [self._row_dict(row) for row in rows]

    def admin_template_summary(self) -> List[Dict[str, Any]]:
        """Return template status and aggregate greeting counts per theme."""
        with self._lock:
            rows = self._exec_locked(
                """
                SELECT t.id, t.name, t.style_group, t.is_active,
                       COUNT(g.id) AS total_uses,
                       COALESCE(SUM(CASE WHEN g.status = 'active' THEN 1 ELSE 0 END), 0) AS active_uses
                FROM templates t
                LEFT JOIN greetings g ON g.template_id = t.id
                GROUP BY t.id, t.name, t.style_group, t.is_active
                ORDER BY total_uses DESC, t.name ASC
                """
            ).fetchall()
            return [self._row_dict(row) for row in rows]

    def admin_list_reports(self, status_filter: str = "all", limit: int = 50) -> List[Dict[str, Any]]:
        allowed = {"open", "reviewed", "dismissed"}
        with self._lock:
            if status_filter in allowed:
                rows = self._exec_locked(
                    """
                    SELECT r.id, r.greeting_code, r.reason, r.details, r.status, r.created_at,
                           g.status AS greeting_status
                    FROM abuse_reports r
                    LEFT JOIN greetings g ON g.code = r.greeting_code
                    WHERE r.status = ?
                    ORDER BY r.created_at DESC
                    LIMIT ?
                    """,
                    (status_filter, limit),
                ).fetchall()
            else:
                rows = self._exec_locked(
                    """
                    SELECT r.id, r.greeting_code, r.reason, r.details, r.status, r.created_at,
                           g.status AS greeting_status
                    FROM abuse_reports r
                    LEFT JOIN greetings g ON g.code = r.greeting_code
                    ORDER BY CASE r.status WHEN 'open' THEN 0 ELSE 1 END, r.created_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
            return [self._row_dict(row) for row in rows]

    def admin_list_audit(self, limit: int = 25) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._exec_locked(
                """
                SELECT admin_user, action, target_code, note, created_at
                FROM moderation_audit
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [self._row_dict(row) for row in rows]

    def admin_moderate(self, admin_user: str, code: str, action: str, note: str = "") -> Tuple[bool, str]:
        """Apply moderation action ('disable', 'delete', 'restore') and record audit log.

        Returns (ok, message). Prevents resurrecting or disabling already-deleted greetings.
        """
        if action not in {"disable", "delete", "restore"}:
            return False, "Unsupported moderation action."
        now = format_iso(utc_now())
        with self._lock:
            row = self._exec_locked("SELECT status FROM greetings WHERE code = ?", (code,)).fetchone()
            if row is None:
                return False, f"Greeting {code} was not found."
            current_status = str(row["status"])
            if action == "disable":
                if current_status == "deleted":
                    return False, f"Greeting {code} is already deleted and cannot be disabled."
                if current_status == "disabled":
                    return False, f"Greeting {code} is already disabled."
                self._exec_locked("UPDATE greetings SET status = 'disabled' WHERE code = ?", (code,))
                self._exec_locked(
                    "UPDATE abuse_reports SET status = 'reviewed' WHERE greeting_code = ? AND status = 'open'",
                    (code,),
                )
                msg = f"Greeting {code} has been disabled."
            elif action == "delete":
                if current_status == "deleted":
                    return False, f"Greeting {code} is already deleted."
                self._exec_locked(
                    """
                    UPDATE greetings
                    SET status = 'deleted',
                        recipient_name = '',
                        sender_name = '',
                        message = '',
                        personal_note = '',
                        final_quote = '',
                        delete_token_hash = '',
                        deleted_at = ?
                    WHERE code = ?
                    """,
                    (now, code),
                )
                self._exec_locked(
                    "UPDATE abuse_reports SET status = 'reviewed' WHERE greeting_code = ? AND status = 'open'",
                    (code,),
                )
                msg = f"Greeting {code} was permanently deleted and scrubbed."
            else:
                if current_status == "deleted":
                    return False, f"Greeting {code} was permanently deleted and cannot be restored."
                if current_status == "active":
                    return False, f"Greeting {code} is already active."
                self._exec_locked("UPDATE greetings SET status = 'active' WHERE code = ?", (code,))
                msg = f"Greeting {code} has been restored."

            self._exec_locked(
                """
                INSERT INTO moderation_audit (admin_user, action, target_code, note, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (admin_user, action, code, note[:200], now),
            )
            self._commit_locked()
            return True, msg

    def admin_dismiss_report(self, admin_user: str, report_id: int) -> Tuple[bool, str]:
        with self._lock:
            row = self._exec_locked(
                "SELECT greeting_code, status FROM abuse_reports WHERE id = ?",
                (report_id,),
            ).fetchone()
            if row is None:
                return False, "Report not found."
            if row["status"] == "dismissed":
                return False, "Report is already dismissed."
            self._exec_locked("UPDATE abuse_reports SET status = 'dismissed' WHERE id = ?", (report_id,))
            self._exec_locked(
                """
                INSERT INTO moderation_audit (admin_user, action, target_code, note, created_at)
                VALUES (?, 'dismiss_report', ?, ?, ?)
                """,
                (admin_user, str(row["greeting_code"]), f"Report #{report_id}", format_iso(utc_now())),
            )
            self._commit_locked()
            return True, f"Report #{report_id} dismissed."


class _Psycopg2ConnectionAdapter:
    """Normalizes psycopg2 connections to match psycopg v3's conn.execute() + dict rows."""

    def __init__(self, conn: Any, cursor_factory: Any) -> None:
        self._conn = conn
        self._cursor_factory = cursor_factory

    def execute(self, sql: str, params: Sequence[Any] = ()) -> Any:
        cur = self._conn.cursor(cursor_factory=self._cursor_factory)
        cur.execute(sql, params)
        return cur

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()

    def close(self) -> None:
        self._conn.close()


def _default_pg_connector(database_url: str) -> Tuple[Any, Tuple[type[BaseException], ...], Tuple[type[BaseException], ...]]:
    """Open a PostgreSQL connection using psycopg v3 (preferred) or psycopg2 (fallback)."""
    try:
        import psycopg  # type: ignore[import-not-found]
        from psycopg.rows import dict_row  # type: ignore[import-not-found]

        conn = psycopg.connect(database_url, row_factory=dict_row, connect_timeout=10)
        return conn, (psycopg.IntegrityError,), (psycopg.OperationalError, psycopg.InterfaceError)
    except ImportError:
        pass

    try:
        import psycopg2  # type: ignore[import-not-found]
        from psycopg2.extras import RealDictCursor  # type: ignore[import-not-found]

        raw_conn = psycopg2.connect(database_url, connect_timeout=10)
        return (
            _Psycopg2ConnectionAdapter(raw_conn, RealDictCursor),
            (psycopg2.IntegrityError,),
            (psycopg2.OperationalError, psycopg2.InterfaceError),
        )
    except ImportError as exc:
        raise RuntimeError(
            "DATABASE_URL is set for PostgreSQL, but no driver is installed. "
            "Install dependencies with: pip install -r requirements.txt"
        ) from exc


class PostgresGreetingRepository(GreetingRepository):
    """Persistent PostgreSQL repository (Render Postgres, Neon, Supabase, Railway, etc.)."""

    engine: str = "postgresql"

    def __init__(
        self,
        database_url: str,
        code_length: int = 8,
        retention_days: int = 365,
        code_generator: Callable[[int], str] = generate_short_code,
        connector: Optional[Callable[[str], Tuple[Any, Tuple[type[BaseException], ...], Tuple[type[BaseException], ...]]]] = None,
    ) -> None:
        self.database_url = database_url
        self.db_path = Path(":postgresql:")
        self.code_length = max(8, int(code_length))
        self.retention_days = max(0, int(retention_days))
        self._code_generator = code_generator
        self._connector = connector or _default_pg_connector
        self._lock = threading.Lock()
        self.engine = "postgresql"
        self._conn, self._integrity_errors, self._connection_errors = self._connector(self.database_url)
        self.migrate()
        self.seed_templates()

    def _reconnect_locked(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass
        self._conn, self._integrity_errors, self._connection_errors = self._connector(self.database_url)

    def _translate(self, sql: str) -> str:
        return sql_to_postgres(sql)


def open_repository(config: Any) -> GreetingRepository:
    """Create the appropriate persistent repository from application Config."""
    if getattr(config, "database_url", ""):
        return PostgresGreetingRepository(
            database_url=config.database_url,
            code_length=config.code_length,
            retention_days=config.retention_days,
        )
    return GreetingRepository(
        db_path=config.db_path,
        code_length=config.code_length,
        retention_days=config.retention_days,
    )
