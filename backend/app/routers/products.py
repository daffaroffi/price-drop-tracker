"""Product endpoints: upsert, list, history, affiliate link."""
from fastapi import APIRouter, HTTPException

from ..db import db
from ..models import AffiliateOut, HistoryPoint, ProductIn, ProductOut
from ..services.affiliate import get_affiliate_url
from ..services.detector import check_drop, describe_drop
from ..services.notifier import send_telegram

router = APIRouter(prefix="/api/products", tags=["products"])


def _row_to_out(row) -> dict:
    return {
        "id": row["id"],
        "url": row["url"],
        "name": row["name"],
        "marketplace": row["marketplace"],
        "image": row["image"],
        "current_price": row["current_price"],
        "min_price": row["min_price"],
        "max_price": row["max_price"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


@router.post("", response_model=ProductOut)
def upsert_product(payload: ProductIn):
    """Create or update a product and record the reported price.

    A price drop is detected when the newly reported price sits below
    the previous all-time minimum by more than the configured threshold.
    """
    previous_min = None
    product_id = None
    notify_drop = None

    with db() as conn:
        row = conn.execute(
            "SELECT * FROM products WHERE url = ?", (payload.url,)
        ).fetchone()

        if row:
            product_id = row["id"]
            previous_min = row["min_price"]
            conn.execute(
                "UPDATE products SET name=?, marketplace=?, image=?, updated_at=datetime('now') WHERE id=?",
                (payload.name, payload.marketplace, payload.image, product_id),
            )
        else:
            cur = conn.execute(
                "INSERT INTO products (url, name, marketplace, image) VALUES (?, ?, ?, ?)",
                (payload.url, payload.name, payload.marketplace, payload.image),
            )
            product_id = cur.lastrowid

        # Record the price point if a price was reported
        if payload.current_price is not None:
            conn.execute(
                "INSERT INTO price_history (product_id, price) VALUES (?, ?)",
                (product_id, payload.current_price),
            )

            # Refresh min/max stats
            stats = conn.execute(
                "SELECT MIN(price) AS mn, MAX(price) AS mx FROM price_history WHERE product_id=?",
                (product_id,),
            ).fetchone()
            conn.execute(
                "UPDATE products SET current_price=?, min_price=?, max_price=?, updated_at=datetime('now') WHERE id=?",
                (payload.current_price, stats["mn"], stats["mx"], product_id),
            )

            # Detect drop against the PREVIOUS min (before this update)
            is_drop, drop_pct = check_drop(previous_min, payload.current_price)
            if is_drop:
                notify_drop = (product_id, payload.current_price, drop_pct)
        else:
            conn.execute(
                "UPDATE products SET updated_at=datetime('now') WHERE id=?", (product_id,)
            )

        row = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()

    # Notify after the DB transaction closes
    if notify_drop:
        pid, new_price, drop_pct = notify_drop
        product_dict = _row_to_out(row)
        send_telegram(describe_drop(product_dict, new_price, drop_pct))

    return _row_to_out(row)


@router.get("", response_model=list[ProductOut])
def list_products():
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM products ORDER BY updated_at DESC"
        ).fetchall()
    return [_row_to_out(r) for r in rows]


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int):
    with db() as conn:
        row = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Product not found")
    return _row_to_out(row)


@router.get("/{product_id}/history", response_model=list[HistoryPoint])
def product_history(product_id: int):
    with db() as conn:
        rows = conn.execute(
            "SELECT price, recorded_at FROM price_history "
            "WHERE product_id=? ORDER BY recorded_at ASC",
            (product_id,),
        ).fetchall()
    return [
        HistoryPoint(price=r["price"], date=r["recorded_at"]) for r in rows
    ]


@router.post("/{product_id}/affiliate", response_model=AffiliateOut)
def product_affiliate(product_id: int):
    with db() as conn:
        row = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Product not found")
    return get_affiliate_url(row)


@router.delete("/{product_id}")
def delete_product(product_id: int):
    """Remove a product and its price history."""
    with db() as conn:
        cur = conn.execute("DELETE FROM products WHERE id=?", (product_id,))
        if cur.rowcount == 0:
            raise HTTPException(404, "Product not found")
    return {"deleted": product_id}
