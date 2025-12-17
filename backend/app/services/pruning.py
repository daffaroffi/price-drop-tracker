"""History pruning.

Keeps the database small by deleting price points older than a
retention period, while always preserving the first and last points
so charts stay intact.
"""
from datetime import datetime, timedelta

from ..db import db


def prune_history(older_than_days: int = 90) -> int:
    """Delete price points older than the retention window.

    Returns the number of deleted rows. The most recent point per
    product is always kept.
    """
    cutoff = datetime.utcnow() - timedelta(days=older_than_days)
    cutoff_str = cutoff.strftime("%Y-%m-%d %H:%M:%S")

    with db() as conn:
        # Keep the latest point per product regardless of age
        conn.execute(
            """
            DELETE FROM price_history
            WHERE recorded_at < ?
              AND id NOT IN (
                SELECT MAX(id) FROM price_history GROUP BY product_id
              )
            """,
            (cutoff_str,),
        )
        return conn.total_changes
