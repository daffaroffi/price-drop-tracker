"""
PriceDrop Tracker — Telegram bot.

Commands:
  /start        - welcome message
  /track <url>  - start tracking a Shopee / TikTok Shop product
  /list         - show tracked products and current prices
  /untrack <id> - stop tracking a product
  /drop         - enable/disable drop alerts for this chat

The bot talks to the FastAPI backend over HTTP.
"""
import os
import re
import sys

import requests

API_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

if not TOKEN:
    print("TELEGRAM_BOT_TOKEN is not set. See .env.example")
    sys.exit(1)

BOT_API = f"https://api.telegram.org/bot{TOKEN}"


def tg(method, **params):
    url = f"{BOT_API}/{method}"
    try:
        r = requests.post(url, json=params, timeout=15)
        return r.json()
    except Exception as e:
        print("Telegram error:", e)
        return {"ok": False}


def backend(path, method="GET", payload=None):
    url = f"{API_URL}{path}"
    try:
        if method == "POST":
            r = requests.post(url, json=payload, timeout=15)
        else:
            r = requests.get(url, timeout=15)
        if r.status_code == 200:
            return r.json()
        print("Backend error:", r.status_code, r.text[:200])
    except Exception as e:
        print("Backend unreachable:", e)
    return None


def fmt_rp(n):
    return f"Rp {n:,.0f}" if n else "Rp —"


def parse_track_url(text):
    """Extract a product URL from a /track command."""
    m = re.search(r"https?://[^\s]+", text)
    if not m:
        return None
    url = m.group(0).rstrip(".,;)")
    if "shopee.co.id" in url or "tiktok.com" in url:
        return url
    return None


def handle_message(chat_id, text):
    parts = text.split(maxsplit=1)
    cmd = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    if cmd in ("/start", "/help"):
        return (
            "PriceDrop Tracker bot\n\n"
            "/track <url> - mulai pantau harga produk Shopee/TikTok\n"
            "/list - daftar produk yang dipantau\n"
            "/untrack <id> - hapus produk dari pantauan\n"
            "/drop - aktif/nonaktifkan notifikasi harga turun\n\n"
            "Kirim link produk, dan saya akan kabari kalau harganya turun."
        )

    if cmd == "/track":
        url = parse_track_url(text)
        if not url:
            return "Kasih link produk Shopee atau TikTok Shop yang valid."
        data = backend("/api/products", "POST", {
            "url": url,
            "name": "Produk (link)",
            "marketplace": "shopee" if "shopee" in url else "tiktok",
            "current_price": None,
        })
        if data:
            return (
                f"Produk terdaftar! #{data['id']}\n"
                f"{data['name']}\n"
                f"{data['url']}\n\n"
                "Harga akan tercatat otomatis saat kamu buka halamannya "
                "pakai ekstensi Chrome."
            )
        return "Gagal mendaftarkan produk. Backend aktif?"

    if cmd == "/list":
        products = backend("/api/products")
        if not products:
            return "Belum ada produk yang dipantau."
        lines = ["Produk yang dipantau:\n"]
        for p in products:
            tag = "🔻" if (p["min_price"] and p["current_price"]
                           and p["current_price"] < p["min_price"] * 1.01) else "·"
            lines.append(
                f"{tag} #{p['id']} {p['marketplace']} — {fmt_rp(p['current_price'])} "
                f"(min {fmt_rp(p['min_price'])})\n  {p['name'][:60]}"
            )
        return "\n".join(lines)

    if cmd == "/untrack":
        m = re.match(r"(\d+)", arg)
        if not m:
            return "Contoh: /untrack 3"
        product_id = int(m.group(1))
        url = f"{API_URL}/api/products/{product_id}"
        try:
            r = requests.delete(url, timeout=15)
            if r.status_code == 200:
                return f"Produk #{product_id} dihapus dari pantauan."
            return f"Produk #{product_id} tidak ditemukan."
        except Exception as e:
            print("Backend unreachable:", e)
            return "Gagal menghapus — backend aktif?"

    if cmd == "/target":
        m = re.match(r"(\d+)\s+([\d.]+)", arg)
        if not m:
            return "Contoh: /target 3 45000"
        product_id = int(m.group(1))
        target_price = float(m.group(2).replace(".", ""))
        data = backend(f"/api/products/{product_id}/target", "PUT", {
            "target_price": target_price,
        })
        if data:
            reached = "SUDAH TERCAPAI" if data["target_reached"] else "disimpan"
            return f"Target untuk #{product_id}: {fmt_rp(target_price)} ({reached})."
        return "Gagal set target — pastikan ID produk benar."

    if cmd == "/drop":
        return "Notifikasi harga turun aktif di chat ini (lihat backend .env: TELEGRAM_CHAT_ID)."

    return "Perintah tidak dikenal. Ketik /help"


def main():
    offset = 0
    print("PriceDrop Tracker bot running…")
    while True:
        updates = tg("getUpdates", offset=offset, timeout=30)
        if not updates.get("ok"):
            continue
        for upd in updates.get("result", []):
            offset = upd["update_id"] + 1
            msg = upd.get("message") or upd.get("callback_query", {}).get("message")
            text = upd.get("message", {}).get("text")
            chat_id = (upd.get("message") or {}).get("chat", {}).get("id")
            if not text or not chat_id:
                continue
            reply = handle_message(chat_id, text)
            tg("sendMessage", chat_id=chat_id, text=reply)


if __name__ == "__main__":
    main()
