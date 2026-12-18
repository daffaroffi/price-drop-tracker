"""Tests for date-range filtering on product exports."""
from app.services.export import filter_by_date_range


PRODUCTS = [
    {"id": 1, "name": "Lama", "updated_at": "2026-11-01 10:00:00"},
    {"id": 2, "name": "Tengah", "updated_at": "2026-11-15 10:00:00"},
    {"id": 3, "name": "Baru", "updated_at": "2026-12-01 10:00:00"},
]


def test_filter_from_only():
    kept = filter_by_date_range(PRODUCTS, date_from="2026-11-15")
    assert [p["id"] for p in kept] == [2, 3]


def test_filter_to_only():
    kept = filter_by_date_range(PRODUCTS, date_to="2026-11-15")
    assert [p["id"] for p in kept] == [1, 2]


def test_filter_both_inclusive():
    kept = filter_by_date_range(PRODUCTS, date_from="2026-11-15", date_to="2026-11-15")
    assert [p["id"] for p in kept] == [2]


def test_filter_no_bounds_returns_all():
    assert filter_by_date_range(PRODUCTS) == PRODUCTS
