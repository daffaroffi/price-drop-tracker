"""API test: a flash crash from a recent high sends a velocity alert."""


def test_velocity_alert_is_sent_on_upsert(client, monkeypatch):
    sample = {
        "url": "https://shopee.co.id/flash-i.9.9",
        "name": "Contoh Produk",
        "marketplace": "shopee",
        "image": "",
        "current_price": 40000,
    }
    sent = []
    monkeypatch.setattr(
        "app.routers.products.send_telegram", lambda text: sent.append(text) or True
    )

    client.post("/api/products", json=sample)                       # all-time low
    client.post("/api/products", json={**sample, "current_price": 100000})  # recent high
    res = client.post("/api/products", json={**sample, "current_price": 85000})

    assert res.status_code == 200
    assert any("TURUN CEPAT" in text for text in sent)


def test_no_velocity_alert_for_a_small_dip(client, monkeypatch):
    sample = {
        "url": "https://shopee.co.id/flash-i.9.10",
        "name": "Contoh Produk",
        "marketplace": "shopee",
        "image": "",
        "current_price": 40000,
    }
    sent = []
    monkeypatch.setattr(
        "app.routers.products.send_telegram", lambda text: sent.append(text) or True
    )

    client.post("/api/products", json=sample)
    client.post("/api/products", json={**sample, "current_price": 100000})
    client.post("/api/products", json={**sample, "current_price": 97000})

    assert not any("TURUN CEPAT" in text for text in sent)
