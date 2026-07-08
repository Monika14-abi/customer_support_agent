import re

# Order matters: dict preserves insertion order in Python 3.7+, and
# detect_intent() checks intents in this order, stopping at first match.
# More specific intents (ticket_status, escalate) are checked before
# broader ones (create_ticket) so phrases like "ticket status #1" or
# "talk to agent" aren't swallowed by a looser keyword like "ticket".
INTENT_KEYWORDS = {
    "greeting": ["hi", "hello", "hey", "vanakkam", "good morning", "good evening"],
    "escalate": ["talk to agent", "human agent", "real person", "speak to someone", "customer care number"],
    "ticket_status": ["ticket status", "ticket #", "my ticket", "status of my ticket", "status of ticket"],
    "order_status": ["order status", "track", "where is my order", "ord", "shipment"],
    "create_ticket": ["raise a ticket", "raise ticket", "complaint", "not working", "issue with", "problem with", "broken", "damaged"],
    "recommend": ["recommend", "suggest", "looking for", "need a", "want to buy"],
    "faq": ["return", "refund", "payment", "warranty", "working hours", "cancel order", "policy"],
}


def is_tamil(text):
    return bool(re.search(r"[\u0B80-\u0BFF]", text))


def detect_intent(text):
    lower = text.lower()

    for intent, keywords in INTENT_KEYWORDS.items():
        for kw in keywords:
            if kw in lower:
                return intent

    if re.search(r"ord\d+", lower):
        return "order_status"

    return "unknown"
