import json
import os
import re
from config import DATA_DIR

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "i", "you", "he", "she",
    "it", "we", "they", "my", "your", "his", "her", "its", "our", "their",
    "to", "of", "in", "on", "at", "for", "with", "about", "how", "what",
    "do", "does", "did", "can", "could", "will", "would", "should", "please"
}


def _tokenize(text):
    text = text.lower()
    words = re.findall(r"[a-z0-9]+", text)
    return [w for w in words if w not in STOPWORDS]


def _load(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


FAQ_DATA = _load("faq.json")
KB_DATA = _load("knowledge_base.json")


def search_faq(user_message, threshold=1):
    """Simple keyword overlap scoring across FAQ keywords + question text."""
    tokens = set(_tokenize(user_message))
    if not tokens:
        return None

    best_match = None
    best_score = 0

    for item in FAQ_DATA:
        haystack_tokens = set(_tokenize(item["question"]))
        for kw in item["keywords"]:
            haystack_tokens |= set(_tokenize(kw))

        score = len(tokens & haystack_tokens)
        if score > best_score:
            best_score = score
            best_match = item

    if best_match and best_score >= threshold:
        return best_match["answer"]
    return None


def search_knowledge_base(user_message, top_k=1):
    """RAG-lite: retrieve most relevant knowledge base doc(s) using
    token overlap scoring. In production, swap this scoring function
    with a real vector DB (e.g. Chroma/Pinecone) + embeddings call."""
    tokens = set(_tokenize(user_message))
    if not tokens:
        return []

    scored = []
    for doc in KB_DATA:
        doc_tokens = set(_tokenize(doc["title"] + " " + doc["content"]))
        score = len(tokens & doc_tokens)
        if score > 0:
            scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]
