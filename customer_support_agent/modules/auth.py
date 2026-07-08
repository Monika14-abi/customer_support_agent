import random
from database.db import get_connection


def generate_otp(phone):
    otp = str(random.randint(1000, 9999))
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE phone = ?", (phone,))
    row = c.fetchone()
    if row:
        c.execute("UPDATE users SET otp = ?, verified = 0 WHERE phone = ?", (otp, phone))
    else:
        c.execute("INSERT INTO users (phone, otp, verified) VALUES (?, ?, 0)", (phone, otp))
    conn.commit()
    conn.close()

    # NOTE: This is DEMO MODE. In production, plug a real SMS gateway
    # here (Twilio / MSG91 / Fast2SMS) inside modules/integrations.py
    # and do NOT return the otp back in the API response.
    return otp


def verify_otp(phone, otp):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT otp FROM users WHERE phone = ?", (phone,))
    row = c.fetchone()
    conn.close()

    if row and row["otp"] == otp:
        conn = get_connection()
        c = conn.cursor()
        c.execute("UPDATE users SET verified = 1 WHERE phone = ?", (phone,))
        conn.commit()
        conn.close()
        return True
    return False
