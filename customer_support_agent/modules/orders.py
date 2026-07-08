import json
import os
import re
from config import DATA_DIR

with open(os.path.join(DATA_DIR, "orders.json"), "r", encoding="utf-8") as f:
    ORDERS = json.load(f)


def extract_order_id(text):
    match = re.search(r"(ORD\d+)", text.upper())
    return match.group(1) if match else None


def get_order_status(order_id):
    order = ORDERS.get(order_id.upper())
    if not order:
        return None
    return order
