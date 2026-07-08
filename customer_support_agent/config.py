import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(BASE_DIR, "database", "support_agent.db")

SECRET_KEY = "change-this-secret-key-in-production"

# Demo mode flag -> when True, OTP is returned in API response itself
# (since no real SMS/Email gateway is connected). Set False and plug
# a real gateway (Twilio / MSG91 / SendGrid) in modules/integrations.py
DEMO_MODE = True
