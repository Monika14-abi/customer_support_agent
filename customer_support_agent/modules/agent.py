from modules import faq, orders, tickets, sentiment, recommend, nlu, escalation, integrations
from database.db import get_connection


AUTO_REPLY_SUGGESTIONS = {
    "order_status": ["Track another order", "Cancel this order", "Talk to agent"],
    "create_ticket": ["Check ticket status", "Add more details", "Talk to agent"],
    "faq": ["Ask another question", "Talk to agent"],
    "recommend": ["Show more options", "Talk to agent"],
    "greeting": ["Track my order", "I have a complaint", "Recommend a product"],
    "unknown": ["Track my order", "Raise a ticket", "Talk to agent"],
}


def _log_chat(session_id, user_message, bot_reply, intent, sentiment_label, escalated):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """INSERT INTO chats (session_id, user_message, bot_reply, intent, sentiment, escalated)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (session_id, user_message, bot_reply, intent, sentiment_label, int(escalated))
    )
    conn.commit()
    conn.close()


def handle_message(session_id, message):
    tamil_detected = nlu.is_tamil(message)
    sentiment_label = sentiment.analyze_sentiment(message)
    intent = nlu.detect_intent(message)
    escalate = escalation.should_escalate(intent, sentiment_label)

    reply = ""
    extra = {}

    if intent == "greeting":
        reply = "Vanakkam! Naa un customer support assistant. Order status, ticket, product recommend - edhaachum kelunga."

    elif intent == "escalate":
        reply = escalation.get_escalation_message()
        integrations.post_to_slack("support-escalations", f"Session {session_id} requested human agent.")

    elif intent == "order_status":
        order_id = orders.extract_order_id(message)
        if order_id:
            order = orders.get_order_status(order_id)
            if order:
                reply = (f"Order {order_id} ({order['item']}): status is '{order['status']}'. "
                          f"ETA: {order['eta']}.")
                extra["order"] = order
            else:
                reply = f"Sorry, I couldn't find any order with ID {order_id}. Please check the Order ID."
        else:
            reply = "Sure! Please share your Order ID (e.g. ORD1001) so I can check the status."

    elif intent == "create_ticket":
        priority = sentiment.get_priority_from_sentiment(sentiment_label)
        ticket_id = tickets.create_ticket(session_id, message, priority)
        reply = (f"I've raised a support ticket for you. Ticket ID: #{ticket_id} "
                 f"(Priority: {priority}). Our team will get back to you soon.")
        extra["ticket_id"] = ticket_id
        integrations.send_email("support-team@company.com", f"New Ticket #{ticket_id}", message)

    elif intent == "ticket_status":
        import re
        match = re.search(r"#?(\d+)", message)
        if match:
            ticket = tickets.get_ticket(int(match.group(1)))
            if ticket:
                reply = f"Ticket #{ticket['id']} status: {ticket['status']} (Priority: {ticket['priority']})."
            else:
                reply = "I couldn't find that ticket. Please double check the Ticket ID."
        else:
            reply = "Please share your Ticket ID (e.g. #12) so I can check its status."

    elif intent == "recommend":
        products = recommend.recommend_products(message)
        if products:
            names = ", ".join(p["name"] + f" (Rs.{p['price']})" for p in products)
            reply = f"Based on what you're looking for, I recommend: {names}"
            extra["products"] = products
        else:
            reply = "Tell me a bit more - what category are you looking for? (audio, wearable, accessories, bags...)"

    elif intent == "faq":
        answer = faq.search_faq(message)
        if answer:
            reply = answer
        else:
            kb_results = faq.search_knowledge_base(message)
            if kb_results:
                reply = kb_results[0]["content"]
            else:
                reply = "I don't have an exact answer for that. Let me raise a ticket so our team can help you better."

    else:
        kb_results = faq.search_knowledge_base(message)
        if kb_results:
            reply = kb_results[0]["content"]
        else:
            reply = "Sorry, I didn't quite get that. You can ask about orders, tickets, returns, or say 'talk to agent'."

    if escalate and intent != "escalate":
        reply += " " + escalation.get_escalation_message()

    if tamil_detected:
        reply = "(தமிழ் கண்டறியப்பட்டது) " + reply

    _log_chat(session_id, message, reply, intent, sentiment_label, escalate)

    return {
        "reply": reply,
        "intent": intent,
        "sentiment": sentiment_label,
        "escalated": escalate,
        "suggestions": AUTO_REPLY_SUGGESTIONS.get(intent, AUTO_REPLY_SUGGESTIONS["unknown"]),
        "tamil_detected": tamil_detected,
        **extra
    }


def get_conversation_history(session_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT user_message, bot_reply FROM chats WHERE session_id = ? ORDER BY created_at",
        (session_id,)
    )
    rows = c.fetchall()
    conn.close()
    return [(r["user_message"], r["bot_reply"]) for r in rows]
