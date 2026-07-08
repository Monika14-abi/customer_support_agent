def should_escalate(intent, sentiment):
    if intent == "escalate":
        return True
    if sentiment == "urgent":
        return True
    if sentiment == "negative" and intent in ("create_ticket", "faq", "order_status"):
        return True
    return False


def get_escalation_message():
    return (
        "I understand this needs urgent attention. I'm connecting you to a "
        "human support agent right now. They will reach out to you shortly."
    )
