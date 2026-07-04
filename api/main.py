"""
main.py — FastAPI service for the AI-Powered Lead Qualification system.

Endpoints:
  GET  /health           -> health check
  POST /classify          -> classify a lead message + return suggested auto-reply

This service is called by the n8n workflow (HTTP Request node) right after
a new lead comes in (via Webhook / Google Form / Gmail trigger).
"""

import os
import joblib
from fastapi import FastAPI
from pydantic import BaseModel

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "model", "lead_classifier.joblib")

app = FastAPI(title="Lead Qualification API", version="1.0.0")

model = joblib.load(MODEL_PATH)

AUTO_REPLIES = {
    "hot": (
        "Hi! Thanks so much for reaching out — this looks like a great fit. "
        "One of our team members will contact you within a few hours to schedule "
        "a quick call and discuss next steps."
    ),
    "cold": (
        "Thank you for your message! We've noted your interest and will keep you "
        "updated with relevant information. Feel free to reach out anytime you're ready."
    ),
    "spam": (
        "Thanks for contacting us. If this was sent by mistake, please disregard this message."
    ),
}


class LeadRequest(BaseModel):
    name: str | None = None
    email: str | None = None
    message: str


class LeadResponse(BaseModel):
    label: str
    confidence: float
    auto_reply: str
    is_hot: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/classify", response_model=LeadResponse)
def classify_lead(lead: LeadRequest):
    proba = model.predict_proba([lead.message])[0]
    classes = model.classes_
    best_idx = proba.argmax()
    label = classes[best_idx]
    confidence = round(float(proba[best_idx]), 4)

    return LeadResponse(
        label=label,
        confidence=confidence,
        auto_reply=AUTO_REPLIES.get(label, "Thank you for your message."),
        is_hot=(label == "hot"),
    )
