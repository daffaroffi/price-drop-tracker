"""Unit tests for the bot command handlers."""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from commands import cmd_list, cmd_stats, cmd_start, parse_target_arg  # noqa: E402


def test_cmd_start_lists_commands():
    text = cmd_start()
    assert "/track" in text
    assert "/stats" in text
    assert "/export" in text


def test_cmd_list_empty():
    assert "Belum ada produk" in cmd_list([])


def test_cmd_list_formats_prices():
    products = [{"id": 1, "name": "Keyboard", "marketplace": "shopee",
                 "current_price": 100000, "min_price": 90000}]
    text = cmd_list(products)
    assert "#1" in text
    assert "Keyboard" in text
    assert "Rp 100,000" in text


def test_cmd_stats_counts():
    products = [
        {"marketplace": "shopee", "target_price": 50000, "current_price": 40000, "min_price": 60000},
        {"marketplace": "tiktok", "target_price": None, "current_price": 20000, "min_price": 20000},
    ]
    text = cmd_stats(products)
    assert "Total produk: 2" in text
    assert "Produk dengan target: 1" in text
    assert "Harga di bawah minimum: 1" in text


def test_parse_target_arg():
    assert parse_target_arg("3 45000") == (3, 45000.0)
    assert parse_target_arg("12 1.500.000") == (12, 1500000.0)
    assert parse_target_arg("abc") is None
