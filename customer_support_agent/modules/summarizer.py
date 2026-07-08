import re
from collections import Counter

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "i", "you", "he", "she",
    "it", "we", "they", "my", "your", "his", "her", "its", "our", "their",
    "to", "of", "in", "on", "at", "for", "with", "about", "and", "or", "but",
    "this", "that", "have", "has", "had", "not", "so", "please", "will"
}


def _split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s]


def summarize_text(text, max_sentences=2):
    """Simple frequency-based extractive summarization.
    Good enough for shortening long complaint text without an LLM call."""
    sentences = _split_sentences(text)
    if len(sentences) <= max_sentences:
        return text

    words = re.findall(r"[a-z0-9]+", text.lower())
    freq = Counter(w for w in words if w not in STOPWORDS)

    scored = []
    for idx, sentence in enumerate(sentences):
        sent_words = re.findall(r"[a-z0-9]+", sentence.lower())
        score = sum(freq.get(w, 0) for w in sent_words)
        scored.append((score, idx, sentence))

    top = sorted(scored, key=lambda x: x[0], reverse=True)[:max_sentences]
    top_sorted_by_position = sorted(top, key=lambda x: x[1])

    return " ".join(s for _, _, s in top_sorted_by_position)


def summarize_conversation(chat_pairs):
    """chat_pairs: list of (user_message, bot_reply) tuples"""
    if not chat_pairs:
        return "No conversation yet."

    full_text = " ".join(u for u, _ in chat_pairs)
    key_points = summarize_text(full_text, max_sentences=3)

    return (
        f"Conversation had {len(chat_pairs)} messages. "
        f"Key points raised by customer: {key_points}"
    )
