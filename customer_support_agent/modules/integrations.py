"""
Mock integration stubs for external tools.

These functions simulate real integrations so the whole agent flow
can be demoed end-to-end without needing real API keys. To go live,
replace the body of each function with the real API call
(examples given in comments) and add credentials to a .env file.
"""

import datetime


def crm_lookup(phone_or_email):
    # Real example: Salesforce / Zoho CRM REST API GET /contacts?search=...
    return {
        "customer_id": "CUST" + str(abs(hash(phone_or_email)) % 10000),
        "tier": "Gold",
        "since": "2023"
    }


def send_email(to, subject, body):
    # Real example: SendGrid / SES send_mail(to, subject, body)
    print(f"[MOCK EMAIL] To: {to} | Subject: {subject} | Body: {body}")
    return {"status": "sent", "channel": "email", "to": to}


def send_whatsapp(phone, message):
    # Real example: WhatsApp Business Cloud API /messages
    print(f"[MOCK WHATSAPP] To: {phone} | Message: {message}")
    return {"status": "sent", "channel": "whatsapp", "to": phone}


def post_to_slack(channel, message):
    # Real example: Slack Web API chat.postMessage
    print(f"[MOCK SLACK] #{channel}: {message}")
    return {"status": "posted", "channel": channel}


def check_payment_status(order_id):
    # Real example: Razorpay / Stripe payment status API
    return {
        "order_id": order_id,
        "payment_status": "Success",
        "paid_on": datetime.date.today().isoformat()
    }
