"""History pruning.

Keeps the database small by deleting price points older than a
retention period, while always preserving the single most recent point
per product so charts stay intact. Each product can override the global
window with its own ``products.retention_days`` value.
"""
from datetime import datetime, timedelta

from ..db import db

_PRUNE_PRODUCT_SQL = """
    DELETE FROM price_history
    WHERE product_id = ?
      AND recorded_at < ?
      AND id NOT IN (
        SELECT id FROM price_history
        WHERE product_id = ?
        ORDER BY recorded_at DESC, id DESC
        LIMIT 1
      )
"""


def prune_history(older_than_days: int = 90) -> int:
    """Delete price points older than each product's retention window.

    Products without ``retention_days`` use ``older_than_days``. Returns
    the number of deleted rows. The most recent point per product is always
    kept (based on recorded_at, id as tiebreaker).
    """
    now = datetime.utcnow()
    deleted = 0
    with db() as conn:
        rows = conn.execute("SELECT id, retention_days FROM products").fetchall()
        for row in rows:
            product_id = row["id"]
            window = row["retention_days"]
            days = older_than_days if window is None else max(1, int(window))
            cutoff = (now - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
            cur = conn.execute(_PRUNE_PRODUCT_SQL, (product_id, cutoff, product_id))
            deleted += cur.rowcount
    return deleted
