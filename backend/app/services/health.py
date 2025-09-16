"""Health check helpers."""
import time

from ..db import db

STARTED_AT = time.time()


def health_status():
    """Return a health payload with database connectivity."""
    db_ok = True
    try:
        with db() as conn:
            conn.execute("SELECT 1").fetchone()
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "uptime_seconds": round(time.time() - STARTED_AT),
        "database": "ok" if db_ok else "error",
    }
