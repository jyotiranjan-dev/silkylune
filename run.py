"""Run Silkylune (local development and production)."""

from __future__ import annotations

import signal
import sys
import threading

from silkylune.config import Config
from silkylune.server import SilkyluneApp


def main() -> None:
    config = Config.from_env()
    app = SilkyluneApp(config)
    server = app.make_server()
    host, port = server.server_address[:2]

    print(
        f"Silkylune ({config.env}) running at http://{host}:{port} "
        f"(public base URL: {config.base_url})",
        flush=True,
    )
    if app.repo.engine == "postgresql":
        print("Database engine: PostgreSQL (persistent via DATABASE_URL)", flush=True)
    else:
        print(f"Database engine: SQLite ({config.db_path})", flush=True)

    if config.secret_key_source == "file":
        print(
            "[INFO] SILKYLUNE_SECRET_KEY is not set; using the key persisted beside the database. "
            "Set SILKYLUNE_SECRET_KEY on hosts without a persistent disk.",
            flush=True,
        )

    if config.is_production:
        if app.repo.engine == "sqlite" and not config.sqlite_persistent:
            print(
                "[WARNING] Running in production on local SQLite WITHOUT DATABASE_URL. "
                "Ephemeral hosts (such as Render Free) WIPE local files on every redeploy! "
                "Attach a PostgreSQL database via DATABASE_URL (Render Postgres or Neon) to persist data permanently, "
                "or set SILKYLUNE_PERSISTENT_DISK=true if a persistent disk is mounted.",
                file=sys.stderr,
                flush=True,
            )
        if config.secret_key_ephemeral:
            print(
                "[WARNING] SILKYLUNE_SECRET_KEY is not set and the database directory is not writable; "
                "admin sessions will reset on restart.",
                file=sys.stderr,
                flush=True,
            )
        if not config.cookie_secure:
            print(
                "[WARNING] SILKYLUNE_COOKIE_SECURE is false in production; enable it behind HTTPS.",
                file=sys.stderr,
                flush=True,
            )
        if not config.admin_configured:
            print(
                "[INFO] Admin panel is locked until SILKYLUNE_ADMIN_USERNAME and "
                "SILKYLUNE_ADMIN_PASSWORD_HASH are configured.",
                flush=True,
            )
        if "127.0.0.1" in config.base_url or "localhost" in config.base_url:
            print(
                "[WARNING] SILKYLUNE_BASE_URL points to localhost; set it to your public https:// domain.",
                file=sys.stderr,
                flush=True,
            )

    def _request_shutdown(signum: int, _frame: object) -> None:
        print(f"\nReceived signal {signum}; shutting down Silkylune...", flush=True)
        threading.Thread(target=server.shutdown, daemon=True).start()

    for sig_name in ("SIGINT", "SIGTERM"):
        sig = getattr(signal, sig_name, None)
        if sig is not None:
            try:
                signal.signal(sig, _request_shutdown)
            except (ValueError, OSError):
                pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Silkylune...", flush=True)
    finally:
        server.server_close()
        app.repo.close()
        print("Silkylune stopped cleanly.", flush=True)


if __name__ == "__main__":
    main()
