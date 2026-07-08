# Customer Support Agent (Demo)

A full-stack, rule-based Customer Support AI Agent built with Flask.
No external API keys required — everything (FAQ search, sentiment analysis,
summarization) runs locally so you can run and demo it immediately.

## Features included

- FAQ Assistant (keyword-matched answers)
- Knowledge Base search (RAG-lite, token-overlap retrieval — swap in a real
  vector DB + embeddings later, see `modules/faq.py`)
- Order status lookup (mock order data)
- Ticket creation + ticket status check (stored in SQLite)
- Product recommendation
- Sentiment analysis (positive / negative / urgent / neutral)
- Auto priority assignment based on sentiment
- Escalation to "human agent" when sentiment is negative/urgent
- Conversation memory (per session, stored in SQLite)
- Conversation summarization (extractive, no LLM call needed)
- Mock OTP login/authentication flow
- Mock tool integrations: CRM lookup, Email, WhatsApp, Slack, Payment status
  (see `modules/integrations.py` — swap in real API calls when ready)
- Analytics dashboard: total chats, tickets, resolved, escalated, CSAT,
  most asked questions
- Simple Tamil detection (basic multi-language signal)

## How to run in VS Code

1. Unzip this folder and open it in VS Code.
2. Open a terminal in VS Code (`Ctrl + ~`).
3. Create a virtual environment (recommended):
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Mac/Linux
   ```
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Run the app:
   ```
   python app.py
   ```
6. Open your browser at: `http://127.0.0.1:5000/`

## Demo flow

1. You'll land on the **Login** page. Enter any mobile number and click
   "Send OTP" — since there's no real SMS gateway connected, the OTP is
   shown on screen automatically (demo mode).
2. After verifying, you reach the **Chat** page. Try messages like:
   - `hi`
   - `track my order ORD1001`
   - `I want to raise a complaint, my earbuds are not working, urgent`
   - `what is your return policy`
   - `recommend a gaming accessory`
   - `talk to agent`
   - `ticket status #1`
3. Click "Summarize conversation" to see the extractive summary feature.
4. Rate the chat using the star rating (feeds the CSAT metric).
5. Go to **Analytics Dashboard** (top link) to see live stats update.

## Project structure

```
customer_support_agent/
├── app.py                  # Flask routes / entry point
├── config.py                # paths, secret key, demo mode flag
├── requirements.txt
├── database/
│   └── db.py                # SQLite schema + connection helper
├── modules/
│   ├── agent.py              # main orchestrator: NLU -> handlers -> reply
│   ├── nlu.py                 # intent detection (rule-based)
│   ├── sentiment.py            # lexicon-based sentiment analysis
│   ├── escalation.py           # escalation decision logic
│   ├── faq.py                   # FAQ + knowledge base (RAG-lite) search
│   ├── orders.py                 # order status lookup
│   ├── tickets.py                 # ticket create/read/update (SQLite)
│   ├── recommend.py                # product recommendation
│   ├── summarizer.py                # extractive summarization
│   ├── auth.py                       # mock OTP generation/verification
│   ├── integrations.py                # mock CRM/Email/WhatsApp/Slack/Payment
│   └── analytics.py                    # dashboard metrics queries
├── data/                     # mock JSON data (faq, orders, products, kb)
├── templates/                # login.html, index.html, dashboard.html
└── static/                    # style.css
```

## Going from demo to production

- Replace `modules/faq.py` keyword search with real embeddings + a vector
  DB (Chroma, Pinecone, Weaviate) for true RAG over your actual docs.
- Replace `modules/sentiment.py` lexicon scoring with a proper ML/LLM-based
  classifier (e.g. call the Claude API) for more nuanced sentiment.
- Replace `modules/summarizer.py` with an LLM call for higher quality
  abstractive summaries.
- Wire real credentials into `modules/integrations.py` (Twilio/MSG91 for
  OTP+WhatsApp, SendGrid for email, Slack Web API, Razorpay/Stripe for
  payments, Salesforce/Zoho for CRM).
- Move `SECRET_KEY` and any future API keys into environment variables
  (`.env` + `python-dotenv`), never hardcode them.
- Swap SQLite for Postgres/MySQL for multi-user production use.
