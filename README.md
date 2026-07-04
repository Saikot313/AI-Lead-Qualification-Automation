# AI-Powered Lead Qualification & Auto-Response System

An end-to-end automation project that combines **Machine Learning** + **n8n workflow automation**
to automatically classify incoming leads (Hot / Cold / Spam) and trigger the right action
(auto-reply email, Google Sheets logging, Slack alert for hot leads).

This project directly demonstrates the skills required for **AI/Automation Engineer** roles:
Python, ML model deployment (FastAPI), API integration, and n8n workflow automation.

---

## Architecture

```
[Lead submits form / sends message]
              |
              v
     n8n Webhook ("new-lead")
              |
              v
   HTTP Request -> FastAPI /classify   <-- Python ML model (TF-IDF + Logistic Regression)
              |
   ---------------------------------------------
   |                    |                      |
   v                    v                      v
Log to Google      Send Auto-Reply       IF label == "hot"
Sheets (all        Email (Gmail)                |
leads)                                           v
                                          Notify Slack channel
```

---

## Part 1 — The ML Model (already built & tested)

Located in `model/` and `data/`.

- `data/leads_dataset.csv` — 43 sample lead messages labeled `hot` / `cold` / `spam`
- `model/train_model.py` — trains a **TF-IDF + Logistic Regression** pipeline
- `model/lead_classifier.joblib` — the trained, saved model

To retrain (or after you add more real data):
```bash
pip install -r requirements.txt
python model/train_model.py
```

Test-set evaluation (on this sample data):
```
              precision    recall  f1-score
        cold       1.00      0.67      0.80
         hot       0.60      1.00      0.75
        spam       1.00      0.67      0.80
```
> Note: this is a small demo dataset (43 rows) meant to prove the pipeline works end-to-end.
> For your CV/portfolio, replace it with real lead data (even 200-300 scraped/collected examples)
> to get more robust numbers — mention in your writeup that you validated the approach and can
> scale it with more data.

---

## Part 2 — The API (already built & tested)

Located in `api/main.py`. This FastAPI service loads the trained model and exposes:

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | health check |
| `/classify` | POST | takes `{name, email, message}` → returns `{label, confidence, auto_reply, is_hot}` |

### Run it locally:
```bash
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```

### Test it:
```bash
curl -X POST http://localhost:8000/classify \
  -H "Content-Type: application/json" \
  -d '{"name":"Rahim","email":"rahim@test.com","message":"We want to automate our invoicing, please send pricing"}'
```
Expected response:
```json
{
  "label": "hot",
  "confidence": 0.50,
  "auto_reply": "Hi! Thanks so much for reaching out...",
  "is_hot": true
}
```
✅ Already verified working in this build — all 3 test cases (hot/cold/spam) classified correctly.

---

## Part 3 — The n8n Workflow (import & configure)

File: `n8n/lead_automation_workflow.json`

### How to set it up:
1. **Install n8n** (if you haven't): `npx n8n` or use [n8n.cloud](https://n8n.io/cloud/) free tier
2. Open n8n → **Workflows → Import from File** → select `lead_automation_workflow.json`
3. **Deploy the FastAPI app** somewhere n8n can reach it:
   - If n8n is local + API is local → `http://localhost:8000/classify` works as-is
   - If using n8n.cloud → deploy the API on Render/Railway/PythonAnywhere (free tiers exist) and
     update the URL in the "Classify Lead (FastAPI)" node
4. **Connect credentials** for each node (click the node → Credentials → Create New):
   - **Google Sheets node**: connect your Google account, replace `REPLACE_WITH_YOUR_GOOGLE_SHEET_ID`
     with your actual Sheet ID, create a sheet named `Leads` with headers: Name, Email, Message, Label, Confidence, Timestamp
   - **Gmail node**: connect your Gmail account (OAuth2)
   - **Slack node**: connect your Slack workspace, replace `REPLACE_WITH_SLACK_CHANNEL_ID` with your channel ID
5. **Activate the workflow** (toggle "Active" in top-right)
6. Copy the **Webhook URL** (click the Webhook node → "Test URL" / "Production URL")
7. Test end-to-end: send a POST request to that webhook URL with a sample lead:
   ```bash
   curl -X POST <YOUR_WEBHOOK_URL> \
     -H "Content-Type: application/json" \
     -d '{"name":"Karim","email":"karim@test.com","message":"Please send pricing, we want to start this month"}'
   ```
   → Check: row appears in Google Sheet, auto-reply email sent, Slack notification received (since it's a hot lead)

### To connect a real lead source instead of a raw webhook (optional upgrade):
- Replace the Webhook node's trigger with a **Google Forms** response trigger, or
- Use a **Gmail Trigger** node to catch incoming inquiry emails directly

---

## What to say in your CV / portfolio

> **AI-Powered Lead Qualification & Auto-Response System | n8n + FastAPI + scikit-learn**
> - Built an automated workflow using n8n to capture, classify, and respond to incoming leads
>   using a custom ML classification model (TF-IDF + Logistic Regression) deployed via FastAPI
> - Integrated Gmail, Google Sheets, and Slack APIs into the n8n pipeline for end-to-end lead
>   processing, logging, and real-time team notification
> - Automated lead triage (Hot/Cold/Spam classification) and personalized auto-reply generation,
>   reducing manual response time

This gives you a genuine, demoable project covering **exactly** the AI/Automations Engineer JD
requirements: Python, ML, API integration, and n8n workflow automation.

---

## Folder structure
```
lead-automation/
├── data/
│   └── leads_dataset.csv
├── model/
│   ├── train_model.py
│   └── lead_classifier.joblib
├── api/
│   └── main.py
├── n8n/
│   └── lead_automation_workflow.json
├── requirements.txt
└── README.md
```

