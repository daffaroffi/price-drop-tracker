"""Export helpers: serialize tracked products to CSV or JSON."""
import csv
import io
import json


def _flatten(product):
    """Map a product row to export-friendly dict."""
    return {
        "id": product["id"],
        "name": product["name"],
        "marketplace": product["marketplace"],
        "url": product["url"],
        "current_price": product["current_price"],
        "min_price": product["min_price"],
        "max_price": product["max_price"],
        "target_price": product["target_price"],
        "created_at": product["created_at"],
        "updated_at": product["updated_at"],
    }


def to_csv(products):
    """Return a CSV string of products."""
    if not products:
        return "id,name,marketplace,url,current_price,min_price,max_price,target_price,created_at,updated_at\n"

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(_flatten(products[0]).keys()))
    writer.writeheader()
    for product in products:
        writer.writerow(_flatten(product))
    return buffer.getvalue()


def to_json(products):
    """Return a JSON string of products."""
    return json.dumps([_flatten(p) for p in products], indent=2)
