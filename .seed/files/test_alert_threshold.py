"""Per-product alert threshold tests."""

from app.db import db
from app.services.cooldown import reset
from app.services.detector import check_drop


def test_check_drop_uses_custom_threshold():
    is_drop, pct = check_drop(100000, 90000, threshold_pct=15)
    assert (is_drop, round(pct, 1)) == (False, -10.0)
    is_drop, pct = check_drop(100000, 80000, threshold_pct=15)
    assert (is_drop, round(pct, 1)) == (True, -20.0)


def test_custom_threshold_works_through_the_api(client, sample_product, monkeypatch):
    sent = []
    monkeypatch.setattr(
        "app.routers.products.send_telegram", lambda text: sent.append(text) or True
    )

    client.post("/api/products", json={**sample_product, "current_price": 100000})
    with db() as conn:
        conn.execute("UPDATE products SET alert_threshold_pct=50 WHERE id=1")
    reset()
    client.post("/api/products", json={**sample_product, "current_price": 90000})
    assert not any("HARGA TURUN" in text for text in sent)  # 10% drop, below the 50% threshold
    reset()
    client.post("/api/products", json={**sample_product, "current_price": 40000})
    assert any("HARGA TURUN" in text for text in sent)  # more than 50% below the previous minimum
