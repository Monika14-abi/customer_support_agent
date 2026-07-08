import uuid
from flask import Flask, render_template, request, jsonify, session

from config import SECRET_KEY, DEMO_MODE
from database.db import init_db, get_connection
from modules import auth, tickets, analytics, agent
from modules.summarizer import summarize_conversation

app = Flask(__name__)
app.secret_key = SECRET_KEY

init_db()


def get_session_id():
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return session["session_id"]


# ---------- PAGE ROUTES ----------

@app.route("/")
def home():
    return render_template("login.html")


@app.route("/chat")
def chat_page():
    get_session_id()
    return render_template("index.html")


@app.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


# ---------- AUTH APIs (mock OTP login) ----------

@app.route("/api/send-otp", methods=["POST"])
def send_otp():
    phone = request.json.get("phone", "").strip()
    if not phone:
        return jsonify({"error": "Phone number required"}), 400

    otp = auth.generate_otp(phone)
    response = {"status": "otp_sent"}
    if DEMO_MODE:
        response["demo_otp"] = otp  # only for demo, remove in production
    return jsonify(response)


@app.route("/api/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    phone = data.get("phone", "").strip()
    otp = data.get("otp", "").strip()

    if auth.verify_otp(phone, otp):
        session["phone"] = phone
        get_session_id()
        return jsonify({"status": "verified"})
    return jsonify({"status": "failed", "error": "Invalid OTP"}), 401


# ---------- CHAT API ----------

@app.route("/api/chat", methods=["POST"])
def chat():
    message = request.json.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message required"}), 400

    session_id = get_session_id()
    result = agent.handle_message(session_id, message)
    return jsonify(result)


@app.route("/api/summary", methods=["GET"])
def conversation_summary():
    session_id = get_session_id()
    history = agent.get_conversation_history(session_id)
    summary = summarize_conversation(history)
    return jsonify({"summary": summary, "message_count": len(history)})


# ---------- TICKET APIs ----------

@app.route("/api/ticket/<int:ticket_id>", methods=["GET"])
def ticket_status(ticket_id):
    ticket = tickets.get_ticket(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
    return jsonify(ticket)


@app.route("/api/tickets", methods=["GET"])
def all_tickets():
    return jsonify(tickets.list_tickets())


# ---------- CSAT ----------

@app.route("/api/csat", methods=["POST"])
def submit_csat():
    rating = request.json.get("rating")
    session_id = get_session_id()

    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO csat (session_id, rating) VALUES (?, ?)", (session_id, rating))
    conn.commit()
    conn.close()

    return jsonify({"status": "recorded"})


# ---------- ANALYTICS DASHBOARD ----------

@app.route("/api/analytics", methods=["GET"])
def analytics_data():
    return jsonify(analytics.get_dashboard_data())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
