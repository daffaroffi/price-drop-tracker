

def _next_day(day):
    """Return the ISO date of the day after ``day`` (YYYY-MM-DD)."""
    return (date.fromisoformat(day) + timedelta(days=1)).isoformat()


def filter_by_date_range(products, date_from=None, date_to=None):
    """Keep products updated inside [date_from, date_to], both inclusive.

    Bounds are ISO dates (YYYY-MM-DD) compared against the product's
    ``updated_at`` timestamp (UTC, "YYYY-MM-DD HH:MM:SS"). Invalid dates
    raise ``ValueError`` from ``date.fromisoformat``.
    """
    if date_from:
        date.fromisoformat(date_from)
    end = _next_day(date_to) if date_to else None
    out = []
    for product in products:
        updated = str(_field(product, "updated_at") or "")
        if date_from and updated < date_from:
            continue
        if end and updated >= end:
            continue
        out.append(product)
    return out
