from collections import Counter
from database.db import get_connection


def get_dashboard_data():
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(DISTINCT session_id) as cnt FROM chats")
    total_chats = c.fetchone()["cnt"] or 0

    c.execute("SELECT COUNT(*) as cnt FROM tickets WHERE status = 'Resolved'")
    resolved = c.fetchone()["cnt"] or 0

    c.execute("SELECT COUNT(*) as cnt FROM chats WHERE escalated = 1")
    escalated = c.fetchone()["cnt"] or 0

    c.execute("SELECT COUNT(*) as cnt FROM tickets")
    total_tickets = c.fetchone()["cnt"] or 0

    c.execute("SELECT AVG(rating) as avg_rating FROM csat")
    csat_row = c.fetchone()
    avg_csat = round(csat_row["avg_rating"], 2) if csat_row["avg_rating"] else None

    c.execute("SELECT user_message FROM chats")
    messages = [r["user_message"] for r in c.fetchall()]

    conn.close()

    # crude "most asked" grouping by first 4 words
    grouped = Counter()
    for m in messages:
        key = " ".join(m.lower().split()[:4])
        if key:
            grouped[key] += 1
    most_asked = grouped.most_common(5)

    return {
        "total_chats": total_chats,
        "total_tickets": total_tickets,
        "resolved_tickets": resolved,
        "escalated_chats": escalated,
        "avg_csat": avg_csat,
        "most_asked": most_asked,
        "avg_response_time_sec": 1.2  # simulated - real system would measure this
    }
