"""Daily digest: summarise the last day of price changes."""
from datetime import datetime, timedelta

from ..db import db


def build_digest(hours: int = 24):
    """Return a digest entry per product changed in the last ``hours``."""
    since = (datetime.utcnow() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        rows = conn.execute(
            """
            SELECT p.id, p.name, p.url, p.marketplace,
                   COUNT(h.id) AS points,
                   MIN(h.price) AS low,
                   MAX(h.price) AS high,
                   MAX(h.price) - MIN(h.price) AS spread
            FROM price_history h
            JOIN products p ON p.id = h.product_id
            WHERE h.recorded_at >= ? AND p.archived = 0
            GROUP BY p.id
            ORDER BY spread DESC
            """,
            (since,),
        ).fetchall()
    return [
        {
            "id": r["id"],
            "name": r["name"],
            "marketplace": r["marketplace"],
            "url": r["url"],
            "points": r["points"],
            "low": r["low"],
            "high": r["high"],
            "spread": r["spread"],
        }
        for r in rows
    ]


def format_digest(entries):
    """Return a Telegram-friendly digest message, or '' when empty."""
    if not entries:
        return ""
    lines = ["📊 *RINGKASAN HARIAN*"]
    for entry in entries:
        lines.append(
            f"• *{entry['name']}* ({entry['marketplace']}): "
            f"Rp {entry['low']:,.0f} – Rp {entry['high']:,.0f}"
        )
    return "\n".join(lines)
