import re

POSITIVE_WORDS = {
    "good", "great", "awesome", "excellent", "thanks", "thank", "super",
    "nalla", "semma", "superb", "happy", "love", "perfect", "helpful"
}

NEGATIVE_WORDS = {
    "bad", "worst", "terrible", "poor", "disappointed", "angry", "hate",
    "problem", "issue", "broken", "damaged", "waste", "useless", "pathetic",
    "kevalam", "mosam", "bad", "wrong", "delay", "delayed", "late"
}

URGENT_WORDS = {
    "urgent", "immediately", "asap", "emergency", "seekiram", "now",
    "escalate", "complaint", "cheat", "fraud", "scam", "refund now",
    "cancel now", "not working"
}


def _tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def analyze_sentiment(text):
    """Returns one of: positive, negative, urgent, neutral
    Simple lexicon based scoring. In production this could be swapped
    for a proper ML/LLM based sentiment classifier."""
    tokens = set(_tokenize(text))
    lower_text = text.lower()

    urgent_hit = any(word in lower_text for word in URGENT_WORDS)
    if urgent_hit:
        return "urgent"

    pos_score = len(tokens & POSITIVE_WORDS)
    neg_score = len(tokens & NEGATIVE_WORDS)

    if neg_score > pos_score and neg_score > 0:
        return "negative"
    if pos_score > neg_score and pos_score > 0:
        return "positive"
    return "neutral"


def get_priority_from_sentiment(sentiment):
    mapping = {
        "urgent": "High",
        "negative": "Medium",
        "neutral": "Normal",
        "positive": "Low"
    }
    return mapping.get(sentiment, "Normal")
