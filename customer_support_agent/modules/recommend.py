import json
import os
import re
from config import DATA_DIR

with open(os.path.join(DATA_DIR, "products.json"), "r", encoding="utf-8") as f:
    PRODUCTS = json.load(f)


def _tokenize(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def recommend_products(user_message, top_k=3):
    tokens = _tokenize(user_message)
    scored = []
    for p in PRODUCTS:
        tag_tokens = set()
        for t in p["tags"]:
            tag_tokens |= _tokenize(t)
        tag_tokens |= _tokenize(p["category"])
        score = len(tokens & tag_tokens)
        if score > 0:
            scored.append((score, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in scored[:top_k]]
