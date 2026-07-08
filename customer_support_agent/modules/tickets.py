from database.db import get_connection


def create_ticket(session_id, issue, priority="Normal"):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO tickets (session_id, issue, priority) VALUES (?, ?, ?)",
        (session_id, issue, priority)
    )
    conn.commit()
    ticket_id = c.lastrowid
    conn.close()
    return ticket_id


def get_ticket(ticket_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def update_ticket_status(ticket_id, status):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE tickets SET status = ? WHERE id = ?", (status, ticket_id))
    conn.commit()
    conn.close()


def list_tickets():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM tickets ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]
