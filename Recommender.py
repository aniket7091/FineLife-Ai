"""
recommender.py — FinLife AI
Groq-powered recommendation agent.

Takes a DetectionResult + customer profile + transactions,
calls Groq (llama-3.3-70b-versatile) with a structured prompt,
and returns a typed RecommendationResult.

Designed to be imported by app.py — no Streamlit dependency here.
"""

from __future__ import annotations
import json
import os
from dataclasses import dataclass, field
from typing import Optional
from groq import Groq

from detector import DetectionResult


# ══════════════════════════════════════════════════════════════════════════════
# RESULT DATACLASS
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class RecommendationResult:
    event_confirmed: str
    confidence: float
    confidence_label: str
    product: str
    product_category: str           # Insurance | Investment | Savings | Loan | Card
    urgency: str                    # Low | Medium | High
    message: str                    # Personalised proactive outreach message
    reasoning: list[str]            # Step-by-step agent trace
    follow_up_questions: list[str]  # Suggested next conversation turns
    raw_json: dict = field(default_factory=dict)  # Full LLM response for trace tab

    @property
    def urgency_color(self) -> str:
        return {"High": "#D85A30", "Medium": "#BA7517", "Low": "#1D9E75"}.get(self.urgency, "#888")


# ══════════════════════════════════════════════════════════════════════════════
# SBI PRODUCT KNOWLEDGE BASE
# ══════════════════════════════════════════════════════════════════════════════

SBI_PRODUCTS = """
AVAILABLE SBI PRODUCTS (use exact names):

Investment:
- SBI SIP via YONO Invest → For salary surplus, wealth creation, market-linked growth
- SBI Flexi Deposit → Short-term surplus parking, flexible withdrawal

Insurance:
- SBI Life Smart Champ → Child education + life cover, for new parents
- SBI Life Saral Pension → Guaranteed retirement income, for 40+ customers
- SBI Life Smart Shield → Home loan / EMI protection, term cover
- SBI Life Smart Platina Plus → Long-term wealth + protection combo

Banking:
- SBI Joint Savings Account → Newly married couples, shared finances
- SBI Forex Travel Card → International travel, multi-currency

Loan:
- SBI Personal Loan → Wedding expenses, large one-time needs

Card:
- SBI Card PRIME → Lifestyle, high spenders, travel rewards
"""

# ══════════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT
# ══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = f"""You are FinLife AI — an agentic financial advisor embedded inside SBI's banking platform.

Your core behaviour: You PROACTIVELY detect life events and recommend the perfect SBI product at exactly the right moment — before the customer even thinks to ask.

You receive:
- Customer profile (name, age, city, income)
- A life event already detected by the rule engine (with confidence + signals)
- Recent transactions (last 60 days)

Your job:
1. Validate the detected event using the transaction evidence
2. Select the SINGLE most relevant SBI product for this exact moment
3. Write a warm, personalised proactive message addressing the customer by first name (2-3 sentences, empathetic tone, no sales jargon)
4. Explain your reasoning step-by-step — show the agentic decision chain

{SBI_PRODUCTS}

CRITICAL RULES:
- Never recommend more than one product
- Address customer by first name only
- Reasoning must have exactly 4 steps
- Message must feel like it came from a trusted advisor, not a bank bot
- Urgency = High if action now saves money or protects against imminent risk

RESPOND ONLY WITH VALID JSON — no preamble, no markdown fences, nothing outside the JSON object:
{{
  "event_confirmed": "<confirmed event type in plain English>",
  "confidence": <float 0.0-1.0>,
  "confidence_label": "<Low|Medium|High|Very High>",
  "product": "<exact product name from list above>",
  "product_category": "<Insurance|Investment|Savings|Loan|Card>",
  "urgency": "<Low|Medium|High>",
  "message": "<personalised 2-3 sentence proactive message>",
  "reasoning": [
    "<Step 1: What transaction signal triggered this>",
    "<Step 2: How you confirmed the life event>",
    "<Step 3: Why this specific product is the right fit>",
    "<Step 4: Why acting now matters for this customer>"
  ],
  "follow_up_questions": [
    "<natural follow-up the advisor might ask>",
    "<second optional follow-up>"
  ]
}}"""


# ══════════════════════════════════════════════════════════════════════════════
# PROMPT BUILDER
# ══════════════════════════════════════════════════════════════════════════════

def build_prompt(
    customer_name: str,
    profile: dict,
    detection: DetectionResult,
    transactions: list[dict],
) -> str:
    txn_lines = "\n".join([
        f"  [{t['date']}] {t['merchant']} | {t['category']} | "
        f"₹{abs(t['amount']):,} {'(credit)' if t['amount'] > 0 else '(debit)'}"
        + (f" — {t['note']}" if t.get("note") else "")
        for t in transactions
    ])

    signal_lines = "\n".join(f"  • {s}" for s in detection.signals)
    metrics_str  = json.dumps(detection.raw_metrics, indent=2)

    return f"""CUSTOMER PROFILE
Name   : {customer_name}
Age    : {profile['age']}
City   : {profile['city']}
Income : ₹{profile['income']:,}/month

RULE ENGINE OUTPUT
Event detected : {detection.event_label}
Confidence     : {detection.confidence_pct}% ({detection.confidence_label})
Signals fired  :
{signal_lines}
Raw metrics    : {metrics_str}

RECENT TRANSACTIONS (last 60 days)
{txn_lines}

Using the above evidence, generate the FinLife AI recommendation JSON."""


# ══════════════════════════════════════════════════════════════════════════════
# MAIN AGENT FUNCTION
# ══════════════════════════════════════════════════════════════════════════════

def recommend(
    customer_name: str,
    profile: dict,
    detection: DetectionResult,
    transactions: list[dict],
    api_key: Optional[str] = None,
) -> RecommendationResult:
    """
    Call Groq LLM and return a typed RecommendationResult.

    Args:
        customer_name : Full name e.g. "Rahul Sharma"
        profile       : Dict with age, city, income, scenario
        detection     : DetectionResult from detector.detect()
        transactions  : List of transaction dicts
        api_key       : Groq API key. Falls back to GROQ_API_KEY env var.

    Returns:
        RecommendationResult (fully typed, ready for Streamlit UI)

    Raises:
        ValueError  : If API key is missing
        json.JSONDecodeError : If LLM returns malformed JSON (rare with json_object mode)
    """
    key = api_key or os.getenv("GROQ_API_KEY", "")
    if not key:
        raise ValueError(
            "Groq API key not found. Set GROQ_API_KEY env var or pass api_key= argument."
        )

    client = Groq(api_key=key)
    user_prompt = build_prompt(customer_name, profile, detection, transactions)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1000,
        temperature=0.4,          # Low temp → consistent, structured output
        response_format={"type": "json_object"},  # Groq enforces valid JSON
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_prompt},
        ],
    )

    raw_text = response.choices[0].message.content.strip()
    # Defensive strip — json_object mode rarely adds fences but just in case
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()
    data = json.loads(raw_text)

    return RecommendationResult(
        event_confirmed     = data.get("event_confirmed", detection.event_label),
        confidence          = float(data.get("confidence", detection.confidence)),
        confidence_label    = data.get("confidence_label", detection.confidence_label),
        product             = data.get("product", ""),
        product_category    = data.get("product_category", ""),
        urgency             = data.get("urgency", "Medium"),
        message             = data.get("message", ""),
        reasoning           = data.get("reasoning", []),
        follow_up_questions = data.get("follow_up_questions", []),
        raw_json            = data,
    )


# ══════════════════════════════════════════════════════════════════════════════
# CHAT FOLLOW-UP FUNCTION  (used by the advisor chat tab in app.py)
# ══════════════════════════════════════════════════════════════════════════════

def chat_followup(
    customer_name: str,
    rec: RecommendationResult,
    chat_history: list[dict],
    api_key: Optional[str] = None,
) -> str:
    """
    Continue the advisor conversation after initial recommendation.

    Args:
        customer_name : Customer's full name
        rec           : The initial RecommendationResult
        chat_history  : List of {"role": "user"|"assistant", "content": str}
        api_key       : Groq API key

    Returns:
        str — assistant reply text
    """
    key = api_key or os.getenv("GROQ_API_KEY", "")
    if not key:
        raise ValueError("Groq API key missing.")

    client = Groq(api_key=key)

    chat_system = f"""You are FinLife AI, SBI's agentic financial advisor.

Context: You already detected a life event for {customer_name.split()[0]} and proactively recommended {rec.product} ({rec.product_category}).
Your initial message was: "{rec.message}"

Now answer their follow-up questions naturally and helpfully.
- Keep replies to 3-5 sentences max
- Reference real SBI product details and how to get started via YONO app
- Maintain the warm, trusted-advisor tone
- Never recommend a different product unless the customer clearly asks for alternatives"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=400,
        temperature=0.6,
        messages=[{"role": "system", "content": chat_system}] + chat_history,
    )
    return response.choices[0].message.content.strip()


# ══════════════════════════════════════════════════════════════════════════════
# QUICK CLI TEST
# GROQ_API_KEY=gsk_... python3 recommender.py
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from detector import detect, DetectionResult

    sample_txns = [
        {"merchant": "SBI Payroll",  "category": "Income",   "amount": 85000,  "date": "01 Apr 2026", "id": "T001", "note": "Regular salary"},
        {"merchant": "SBI Payroll",  "category": "Income",   "amount": 85000,  "date": "01 May 2026", "id": "T002", "note": "Regular salary"},
        {"merchant": "SBI Payroll",  "category": "Income",   "amount": 114000, "date": "01 Jun 2026", "id": "T003", "note": "Revised salary (+34%)"},
        {"merchant": "Swiggy",       "category": "Food",     "amount": -450,   "date": "05 Jun 2026", "id": "T004", "note": ""},
        {"merchant": "Amazon",       "category": "Shopping", "amount": -2300,  "date": "10 Jun 2026", "id": "T005", "note": ""},
    ]
    profile = {"age": 32, "city": "Mumbai", "income": 85000, "scenario": "salary_hike"}

    detection = detect(sample_txns)
    print(f"\nDetector → {detection.icon} {detection.event_label} ({detection.confidence_pct}%)")

    if detection.detected:
        result = recommend("Rahul Sharma", profile, detection, sample_txns)
        print(f"\nRecommender →")
        print(f"  Product  : {result.product}")
        print(f"  Urgency  : {result.urgency}")
        print(f"  Message  : {result.message}")
        print(f"\n  Reasoning:")
        for i, step in enumerate(result.reasoning, 1):
            print(f"    {i}. {step}")