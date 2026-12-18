"""Tests for velocity alert detection."""
from datetime import datetime, timedelta

from app.db import db
from app.services.velocity import check_velocity


def _new_product(url):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO products (url, name, marketplace) VALUES (?, ?, ?)",
            (url, "Velocity", "shopee"),
        )
        return cur.lastrowid


def _insert_point(product_id, hours_ago, price):
    ts = (datetime.utcnow() - timedelta(hours=hours_ago)).strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        conn.execute(
            "INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)",
            (product_id, price, ts),
        )


def test_velocity_hit_on_fast_drop(client):
    product_id = _new_product("https://shopee.co.id/v-i.1.10")
    _insert_point(product_id, 6, 100000)
    hit, change = check_velocity(product_id, 85000, pct=10, hours=24)
    assert hit is True
    assert round(change, 1) == -15.0


def test_slow_drop_outside_window_is_not_a_hit(client):
    product_id = _new_product("https://shopee.co.id/v-i.1.11")
    _insert_point(product_id, 48, 100000)
    hit, _ = check_velocity(product_id, 85000, pct=10, hours=24)
    assert hit is False


def test_small_drop_is_not_a_hit(client):
    product_id = _new_product("https://shopee.co.id/v-i.1.12")
    _insert_point(product_id, 2, 100000)
    hit, change = check_velocity(product_id, 97000, pct=10, hours=24)
    assert hit is False
    assert round(change, 1) == -3.0


def test_price_raise_is_not_a_hit(client):
    product_id = _new_product("https://shopee.co.id/v-i.1.13")
    _insert_point(product_id, 2, 100000)
    hit, _ = check_velocity(product_id, 120000, pct=10, hours=24)
    assert hit is False
