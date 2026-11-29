"""Velocity alerts: a product drops X% within Y hours.

Unlike :mod:`detector` (which compares against the all-time minimum), a
velocity hit compares the new price against the highest price seen inside
a short window — a flash crash from a recent high still counts even when
the product sits above its all-time low.
"""
import os
from datetime import datetime, timedelta

from ..db import db

VELOCITY_PCT = float(os.getenv("VELOCITY_PCT", "10"))
VELOCITY_HOURS = float(os.getenv("VELOCITY_HOURS", "24"))


def check_velocity(product_id, new_price, pct=VELOCITY_PCT, hours=VELOCITY_HOURS):
    """Return (is_velocity: bool, change_pct: float).

    change_pct is negative when the new price sits below the peak of the
    last ``hours`` hours. A drop of ``pct`` percent or more is a hit.
    """
    if not new_price or pct <= 0 or hours <= 0:
        return False, 0.0
    since = (datetime.utcnow() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        row = conn.execute(
            "SELECT MAX(price) AS mx FROM price_history "
            "WHERE product_id = ? AND recorded_at >= ?",
            (product_id, since),
        ).fetchone()
    peak = row["mx"] if row else None
    if not peak or peak <= 0 or new_price >= peak:
        return False, 0.0
    change = ((new_price - peak) / peak) * 100
    return abs(change) >= pct, change


def describe_velocity(product, new_price, change_pct):
    """Human-readable message for Telegram velocity alerts."""
    lines = [
        "⚡ *TURUN CEPAT*",
        f"*{product['name']}*",
        f"Marketplace: {product['marketplace']}",
        f"Harga baru: *Rp {new_price:,.0f}*",
        f"Turun: *{abs(change_pct):.1f}%* dalam {VELOCITY_HOURS:.0f} jam",
        product["url"],
    ]
    return "\n".join(lines)
