"""API tests for date-range filtering on exports."""
import json

from app.db import db


def _create(client, url, name="Produk"):
    res = client.post(
        "/api/products",
        json={
            "url": url,
            "name": name,
            "marketplace": "shopee",
            "current_price": 1000,
        },
    )
    assert res.status_code == 200
    return res.json()["id"]


def test_export_filters_by_date_from(client):
    _create(client, "https://shopee.co.id/a-i.1.1", "A")
    _create(client, "https://shopee.co.id/b-i.1.2", "B")
    with db() as conn:
        conn.execute("UPDATE products SET updated_at='2026-11-01 08:00:00' WHERE id=1")
        conn.execute("UPDATE products SET updated_at='2026-12-01 08:00:00' WHERE id=2")

    res = client.get("/api/products/export/json", params={"date_from": "2026-11-20"})
    assert res.status_code == 200
    assert [p["name"] for p in json.loads(res.content)] == ["B"]


def test_export_filters_by_date_to(client):
    _create(client, "https://shopee.co.id/c-i.1.3", "C")
    with db() as conn:
        conn.execute("UPDATE products SET updated_at='2026-11-01 08:00:00' WHERE id=1")

    res = client.get("/api/products/export/json", params={"date_to": "2026-11-20"})
    assert res.status_code == 200
    assert [p["name"] for p in json.loads(res.content)] == ["C"]


def test_export_rejects_invalid_date(client):
    res = client.get("/api/products/export/csv", params={"date_from": "20-11-2026"})
    assert res.status_code == 400
