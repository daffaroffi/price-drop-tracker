"""Tests for per-product retention windows in history pruning."""
from datetime import datetime, timedelta

from app.db import db
from app.services.pruning import prune_history


def _insert_point(product_id, days_ago, price):
    ts = (datetime.utcnow() - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        conn.execute(
            "INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)",
            (product_id, price, ts),
        )


def _set_retention(product_id, days):
    with db() as conn:
        conn.execute(
            "UPDATE products SET retention_days=? WHERE id=?", (days, product_id)
        )


def test_product_retention_window_overrides_global(client, sample_product):
    client.post("/api/products", json=sample_product)
    _set_retention(1, 30)
    _insert_point(1, 10, 90000)   # inside the 30-day window: kept
    _insert_point(1, 45, 80000)   # outside the 30-day window: deleted

    assert prune_history(older_than_days=90) == 1
    prices = [p["price"] for p in client.get("/api/products/1/history").json()]
    assert 80000 not in prices
    assert 90000 in prices


def test_product_without_retention_uses_global_window(client, sample_product):
    client.post("/api/products", json=sample_product)
    _insert_point(1, 45, 80000)

    assert prune_history(older_than_days=90) == 0
    assert prune_history(older_than_days=30) == 1


def test_retention_zero_is_treated_as_one_day(client, sample_product):
    client.post("/api/products", json=sample_product)
    _set_retention(1, 0)
    _insert_point(1, 5, 70000)

    assert prune_history(older_than_days=90) == 1
