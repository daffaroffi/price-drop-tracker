"""Command handlers for the PriceDrop Tracker Telegram bot.

Kept as pure functions that receive (backend_client, args) so the
message routing stays thin and the handlers are unit-testable.
"""
import re


def fmt_rp(n):
    return f"Rp {n:,.0f}" if n else "Rp —"


def parse_target_arg(arg):
    """Parse '/target <id> <price>' into (product_id, price) or None."""
    m = re.match(r"(\d+)\s+([\d.]+)", arg)
    if not m:
        return None
    return int(m.group(1)), float(m.group(2).replace(".", ""))


def cmd_start():
    return (
        "PriceDrop Tracker bot\n\n"
        "/track <url> - mulai pantau harga produk Shopee/TikTok\n"
        "/list - daftar produk yang dipantau\n"
        "/search <kata> - cari produk yang dipantau\n"
        "/target <id> <harga> - set target harga\n"
        "/archive <id> - arsipkan produk\n"
        "/stats - statistik pemantauan\n"
        "/export - unduh daftar produk (JSON)\n"
        "/ping - cek koneksi backend\n"
        "/drop on|off - aktifkan/nonaktifkan notifikasi chat\n"
        "/untrack <id> - hapus produk dari pantauan\n\n"
        "Kirim link produk, dan saya akan kabari kalau harganya turun."
    )


def cmd_list(products):
    if not products:
        return "Belum ada produk yang dipantau."
    lines = ["Produk yang dipantau:\n"]
    for p in products:
        lines.append(
            f"#{p['id']} {p['marketplace']} - {fmt_rp(p['current_price'])} "
            f"(min {fmt_rp(p['min_price'])})\n  {p['name'][:60]}"
        )
    return "\n".join(lines)


def cmd_stats(products):
    if not products:
        return "Belum ada data untuk statistik."
    total = len(products)
    with_target = sum(1 for p in products if p.get("target_price"))
    drops = sum(
        1 for p in products
        if p.get("min_price") and p.get("current_price")
        and p["current_price"] < p["min_price"]
    )
    marketplaces = {}
    for p in products:
        marketplaces[p.get("marketplace", "?")] = (
            marketplaces.get(p.get("marketplace", "?"), 0) + 1
        )
    lines = [
        "Statistik pemantauan:",
        f"Total produk: {total}",
        f"Produk dengan target: {with_target}",
        f"Harga di bawah minimum: {drops}",
        "Per marketplace: " + ", ".join(f"{k}={v}" for k, v in marketplaces.items()),
    ]
    return "\n".join(lines)
