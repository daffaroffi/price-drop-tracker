"""Tests for the daily digest builder."""
from datetime import datetime, timedelta

from app.db import db
from app.services.digest import build_digest, format_digest


def test_digest_includes_recent_changes(client, sample_product):
    client.post("/api/products", json={**sample_product, "current_price": 100000})
    with db() as conn:
        ts = (datetime.utcnow() - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO price_history (product_id, price, recorded_at) VALUES (1, 80000, ?)",
            (ts,),
        )

    entries = build_digest(hours=24)
    assert len(entries) == 1
    assert entries[0]["points"] == 2
    assert entries[0]["low"] == 80000
    assert entries[0]["high"] == 100000
    assert entries[0]["spread"] == 20000
    message = format_digest(entries)
    assert "RINGKASAN HARIAN" in message
    assert "Contoh Produk" in message


def test_digest_skips_old_changes(client, sample_product):
    client.post("/api/products", json=sample_product)
    with db() as conn:
        ts = (datetime.utcnow() - timedelta(hours=30)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("UPDATE price_history SET recorded_at=? WHERE product_id=1", (ts,))

    assert build_digest(hours=24) == []
    assert format_digest([]) == ""


def test_digest_skips_archived_products(client, sample_product):
    client.post("/api/products", json=sample_product)
    client.post("/api/products/1/archive")
    assert build_digest(hours=24) == []
