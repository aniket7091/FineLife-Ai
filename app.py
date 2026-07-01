import streamlit as st
from groq import Groq
import json
import random
from datetime import datetime, timedelta
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), 'backend', '.env'))

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FinLife AI – SBI Agentic Advisor",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Groq client (free tier) ───────────────────────────────────────────────────
client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))

# ══════════════════════════════════════════════════════════════════════════════
# DATA LAYER — synthetic transaction generator
# ══════════════════════════════════════════════════════════════════════════════

CUSTOMERS = {
    "Rahul Sharma":    {"age": 32, "city": "Mumbai",    "income": 85000,  "scenario": "salary_hike"},
    "Priya Mehta":     {"age": 28, "city": "Bengaluru", "income": 62000,  "scenario": "new_baby"},
    "Amit Kulkarni":   {"age": 45, "city": "Pune",      "income": 120000, "scenario": "retirement"},
    "Sneha Iyer":      {"age": 26, "city": "Chennai",   "income": 55000,  "scenario": "wedding"},
    "Vikram Nair":     {"age": 35, "city": "Delhi",     "income": 95000,  "scenario": "new_emi"},
}

SCENARIO_EVENTS = {
    "salary_hike": {
        "label": "Salary increase detected",
        "icon": "📈",
        "color": "#1D9E75",
        "product": "SBI SIP / YONO Invest",
        "transactions": [
            {"merchant": "SBI Payroll", "category": "Income", "amount": 85000, "note": "Regular salary"},
            {"merchant": "SBI Payroll", "category": "Income", "amount": 85000, "note": "Regular salary"},
            {"merchant": "SBI Payroll", "category": "Income", "amount": 114000, "note": "Revised salary (+34%)"},
            {"merchant": "Swiggy",      "category": "Food",   "amount": -450,  "note": ""},
            {"merchant": "Amazon",      "category": "Shopping","amount": -2300, "note": ""},
            {"merchant": "SBI Payroll", "category": "Income", "amount": 114000, "note": "Revised salary"},
        ],
    },
    "new_baby": {
        "label": "New child detected",
        "icon": "👶",
        "color": "#7F77DD",
        "product": "SBI Life Smart Champ",
        "transactions": [
            {"merchant": "Apollo Hospital",   "category": "Healthcare", "amount": -42000, "note": "Delivery charges"},
            {"merchant": "Mothercare",         "category": "Baby",       "amount": -3800,  "note": ""},
            {"merchant": "FirstCry",           "category": "Baby",       "amount": -2100,  "note": ""},
            {"merchant": "Pampers Store",      "category": "Baby",       "amount": -1200,  "note": ""},
            {"merchant": "Chicco India",       "category": "Baby",       "amount": -5400,  "note": "Stroller"},
            {"merchant": "Amazon Baby Store",  "category": "Baby",       "amount": -890,   "note": ""},
        ],
    },
    "retirement": {
        "label": "Retirement approaching",
        "icon": "🧓",
        "color": "#BA7517",
        "product": "SBI Life Saral Pension",
        "transactions": [
            {"merchant": "SBI Payroll",      "category": "Income",   "amount": 120000, "note": ""},
            {"merchant": "EPFO Withdrawal",  "category": "Income",   "amount": 180000, "note": "PF partial withdrawal"},
            {"merchant": "Max Life Insurance","category": "Insurance","amount": -8500,  "note": "Existing policy"},
            {"merchant": "HDFC Mutual Fund", "category": "Investment","amount": -15000, "note": "SIP"},
            {"merchant": "SBI Payroll",      "category": "Income",   "amount": 120000, "note": "Final month likely"},
        ],
    },
    "wedding": {
        "label": "Wedding spend detected",
        "icon": "💍",
        "color": "#D4537E",
        "product": "SBI Personal Loan / Joint Account",
        "transactions": [
            {"merchant": "Kalyan Jewellers", "category": "Wedding", "amount": -85000, "note": ""},
            {"merchant": "Wedding Venue",    "category": "Wedding", "amount": -120000,"note": "Advance booking"},
            {"merchant": "Manyavar",         "category": "Wedding", "amount": -12000, "note": ""},
            {"merchant": "Catering Services","category": "Wedding", "amount": -45000, "note": ""},
            {"merchant": "Photography Studio","category": "Wedding","amount": -35000, "note": ""},
        ],
    },
    "new_emi": {
        "label": "New EMI detected",
        "icon": "🏠",
        "color": "#378ADD",
        "product": "SBI Life Smart Shield",
        "transactions": [
            {"merchant": "SBI Home Loan EMI","category": "EMI",    "amount": -32000, "note": "Home loan"},
            {"merchant": "SBI Payroll",      "category": "Income", "amount": 95000,  "note": ""},
            {"merchant": "HDFC Car Loan",    "category": "EMI",    "amount": -12000, "note": "Car loan"},
            {"merchant": "SBI Home Loan EMI","category": "EMI",    "amount": -32000, "note": "Home loan"},
            {"merchant": "Electricity Bill", "category": "Utility","amount": -1800,  "note": ""},
        ],
    },
}

def generate_transactions(scenario: str, days: int = 60):
    base = SCENARIO_EVENTS[scenario]["transactions"]
    txns = []
    today = datetime.now()
    for i, t in enumerate(base):
        date = today - timedelta(days=(len(base) - i) * (days // len(base)))
        txns.append({
            **t,
            "date": date.strftime("%d %b %Y"),
            "id": f"TXN{random.randint(10000,99999)}",
        })
    return txns

# ══════════════════════════════════════════════════════════════════════════════
# AGENT LAYER — Claude recommendation engine
# ══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """You are FinLife AI, an agentic financial advisor embedded in SBI's banking platform.

Your role is to PROACTIVELY detect life events from transaction patterns and recommend the most relevant SBI product — without the customer ever asking.

Given a customer profile and their recent transaction context, you must:
1. Confirm the detected life event and your confidence level
2. Select the single most relevant SBI product for this moment
3. Write a warm, personalised proactive outreach message (2-3 sentences, address by first name)
4. Provide step-by-step reasoning showing your agentic decision process

SBI Products you can recommend:
- SBI SIP via YONO Invest (wealth creation, salary surplus)
- SBI Life Smart Champ (child education + insurance)
- SBI Life Saral Pension (retirement income)
- SBI Life Smart Shield (home/loan protection insurance)
- SBI Personal Loan (wedding, major expenses)
- SBI Joint Savings Account (marriage, shared finances)
- SBI Forex Travel Card (international travel)
- SBI Flexi Deposit (flexible savings)
- SBI Card PRIME (premium lifestyle credit card)
- SBI Life Smart Platina Plus (long-term wealth + protection)

RESPOND ONLY WITH VALID JSON — no preamble, no markdown, no explanation outside the JSON:
{
  "event_confirmed": "<event type>",
  "confidence": <0.0 to 1.0>,
  "confidence_label": "<Low|Medium|High|Very High>",
  "product": "<exact SBI product name>",
  "product_category": "<Insurance|Investment|Savings|Loan|Card>",
  "urgency": "<Low|Medium|High>",
  "message": "<personalised 2-3 sentence proactive message>",
  "reasoning": [
    "<step 1: what signal triggered detection>",
    "<step 2: how you confirmed the event>",
    "<step 3: why this product fits>",
    "<step 4: why now is the right moment>"
  ],
  "follow_up_questions": [
    "<question the advisor might ask next>",
    "<another optional follow-up>"
  ]
}"""

def build_user_prompt(customer_name: str, profile: dict, transactions: list, scenario_meta: dict) -> str:
    txn_lines = "\n".join([
        f"  [{t['date']}] {t['merchant']} | {t['category']} | ₹{abs(t['amount']):,} {'(credit)' if t['amount'] > 0 else '(debit)'}"
        for t in transactions
    ])
    return f"""Customer: {customer_name}
Age: {profile['age']} | City: {profile['city']} | Monthly income: ₹{profile['income']:,}

Detected signal: {scenario_meta['label']}

Recent transactions (last 60 days):
{txn_lines}

Analyse these transactions and generate a proactive recommendation."""

def run_recommendation_agent(customer_name: str, profile: dict, transactions: list, scenario: str):
    meta = SCENARIO_EVENTS[scenario]
    user_prompt = build_user_prompt(customer_name, profile, transactions, meta)

    with st.spinner("FinLife AI agent analysing transactions..."):
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=1000,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_prompt},
            ],
            response_format={"type": "json_object"},  # Groq guarantees clean JSON
        )

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)

# ══════════════════════════════════════════════════════════════════════════════
# UI HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def color_badge(text: str, color: str) -> str:
    return f'<span style="background:{color}22;color:{color};padding:2px 10px;border-radius:5px;font-size:12px;font-weight:500;">{text}</span>'

def confidence_bar(value: float) -> str:
    pct = int(value * 100)
    color = "#1D9E75" if pct >= 75 else "#BA7517" if pct >= 50 else "#D85A30"
    return f"""
    <div style="margin:6px 0;">
      <div style="display:flex;justify-content:space-between;font-size:12px;color:#888;margin-bottom:3px;">
        <span>Confidence</span><span>{pct}%</span>
      </div>
      <div style="background:#f0f0f0;border-radius:4px;height:6px;">
        <div style="width:{pct}%;background:{color};border-radius:4px;height:6px;transition:width .5s;"></div>
      </div>
    </div>"""

# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INIT
# ══════════════════════════════════════════════════════════════════════════════

if "selected_customer" not in st.session_state:
    st.session_state.selected_customer = "Rahul Sharma"
if "recommendation" not in st.session_state:
    st.session_state.recommendation = None
if "transactions" not in st.session_state:
    st.session_state.transactions = None
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "agent_ran" not in st.session_state:
    st.session_state.agent_ran = False

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 🏦 FinLife AI")
    st.markdown("*SBI Life Event Agentic Advisor*")
    st.divider()

    st.markdown("### Select customer")
    selected = st.selectbox(
        "Customer profile",
        list(CUSTOMERS.keys()),
        index=list(CUSTOMERS.keys()).index(st.session_state.selected_customer),
        label_visibility="collapsed",
    )

    if selected != st.session_state.selected_customer:
        st.session_state.selected_customer = selected
        st.session_state.recommendation = None
        st.session_state.transactions = None
        st.session_state.chat_messages = []
        st.session_state.agent_ran = False

    profile = CUSTOMERS[selected]
    scenario = profile["scenario"]
    meta = SCENARIO_EVENTS[scenario]

    st.markdown("---")
    st.markdown(f"**{selected}**")
    st.markdown(f"Age: {profile['age']} · {profile['city']}")
    st.markdown(f"Income: ₹{profile['income']:,}/mo")
    st.markdown("")
    st.markdown(f"**Detected signal**")
    st.markdown(f"{meta['icon']} {meta['label']}")

    st.divider()

    run_btn = st.button("Run FinLife Agent", type="primary", use_container_width=True)

    if run_btn:
        st.session_state.transactions = generate_transactions(scenario)
        try:
            result = run_recommendation_agent(selected, profile, st.session_state.transactions, scenario)
            st.session_state.recommendation = result
            st.session_state.agent_ran = True
            # Prime chat with the advisor message
            st.session_state.chat_messages = [
                {
                    "role": "assistant",
                    "content": result["message"],
                }
            ]
        except Exception as e:
            st.error(f"Agent error: {e}")

    st.divider()
    st.caption("HackCulture × SBI · Digital Engagement")
    st.caption("Theme: Agentic AI & Emerging Tech")

# ══════════════════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ══════════════════════════════════════════════════════════════════════════════

st.title("FinLife AI — Life Event Agentic Advisor")

if not st.session_state.agent_ran:
    st.info(f"Select a customer in the sidebar and click **Run FinLife Agent** to start. Currently loaded: **{selected}** — signal: {meta['icon']} {meta['label']}")
    st.stop()

rec = st.session_state.recommendation
txns = st.session_state.transactions
meta = SCENARIO_EVENTS[scenario]

tab_dash, tab_chat, tab_trace = st.tabs(["Dashboard", "Advisor chat", "Agent reasoning trace"])

# ── TAB 1: DASHBOARD ──────────────────────────────────────────────────────────
with tab_dash:

    # Top metric row
    c1, c2, c3, c4 = st.columns(4)
    urgency_color = {"High": "#D85A30", "Medium": "#BA7517", "Low": "#1D9E75"}
    with c1:
        st.metric("Customer", selected.split()[0])
    with c2:
        st.metric("Monthly income", f"₹{profile['income']:,}")
    with c3:
        st.metric("Life event", meta["icon"] + " " + meta["label"].split()[0])
    with c4:
        st.metric("Urgency", rec.get("urgency", "—"))

    st.divider()

    col_left, col_right = st.columns([1.4, 1], gap="large")

    with col_left:
        st.markdown("#### Transaction timeline")
        for t in txns:
            is_credit = t["amount"] > 0
            amt_str = f"{'+'if is_credit else ''}₹{abs(t['amount']):,}"
            amt_color = "#1D9E75" if is_credit else "#D85A30"
            cat_color = meta["color"] if t["category"] in ("Baby","Wedding","EMI","Income") else "#888"
            st.markdown(
                f"""<div style="display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:0.5px solid #eee;">
                  <div style="min-width:90px;font-size:12px;color:#888;">{t['date']}</div>
                  <div style="flex:1;">
                    <div style="font-size:13px;font-weight:500;">{t['merchant']}</div>
                    <div style="font-size:11px;color:{cat_color};">{t['category']}</div>
                  </div>
                  <div style="font-size:14px;font-weight:500;color:{amt_color};">{amt_str}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    with col_right:
        st.markdown("#### Recommendation")

        st.markdown(
            f"""<div style="background:{meta['color']}11;border:1.5px solid {meta['color']}44;
                border-radius:12px;padding:16px 18px;margin-bottom:14px;">
              <div style="font-size:22px;margin-bottom:4px;">{meta['icon']}</div>
              <div style="font-size:13px;color:#666;margin-bottom:2px;">Event detected</div>
              <div style="font-size:15px;font-weight:500;">{rec['event_confirmed']}</div>
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown(confidence_bar(rec["confidence"]), unsafe_allow_html=True)

        st.markdown(
            f"""<div style="background:#f8f9ff;border:0.5px solid #dde;border-radius:10px;
                padding:14px 16px;margin:12px 0;">
              <div style="font-size:12px;color:#888;margin-bottom:4px;">Recommended product</div>
              <div style="font-size:16px;font-weight:500;color:#185FA5;">{rec['product']}</div>
              <div style="font-size:12px;color:#888;margin-top:4px;">{rec.get('product_category','')}</div>
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown("**Proactive message**")
        st.info(rec["message"])

        if st.button("Open in Advisor Chat →", use_container_width=True):
            st.rerun()

# ── TAB 2: CHAT ───────────────────────────────────────────────────────────────
with tab_chat:
    st.markdown(f"#### Advisor chat — {selected.split()[0]}'s session")
    st.caption("FinLife AI proactively reached out based on detected life event. Continue the conversation below.")

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"], avatar="🏦" if msg["role"] == "assistant" else "👤"):
            st.write(msg["content"])

    if prompt := st.chat_input("Ask about your recommendation, product details, or next steps..."):
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.write(prompt)

        chat_system = f"""You are FinLife AI, SBI's agentic financial advisor.
You already detected a life event for {selected} ({rec['event_confirmed']}) and recommended {rec['product']}.
Answer the customer's follow-up naturally and helpfully. Keep responses concise (3-5 sentences max).
You can reference SBI product details, eligibility, and how to get started via YONO app."""

        history = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.chat_messages
        ]

        with st.chat_message("assistant", avatar="🏦"):
            with st.spinner("FinLife AI is thinking..."):
                chat_resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    max_tokens=400,
                    messages=[{"role": "system", "content": chat_system}] + history,
                )
            reply = chat_resp.choices[0].message.content
            st.write(reply)
            st.session_state.chat_messages.append({"role": "assistant", "content": reply})

# ── TAB 3: AGENT TRACE ────────────────────────────────────────────────────────
with tab_trace:
    st.markdown("#### Agent reasoning trace")
    st.caption("This shows the step-by-step decision process the FinLife AI agent followed — key differentiator for judges.")

    st.markdown("**Input signals**")
    c1, c2 = st.columns(2)
    with c1:
        st.code(f"Customer : {selected}\nAge      : {profile['age']}\nCity     : {profile['city']}\nIncome   : ₹{profile['income']:,}/mo", language="text")
    with c2:
        st.code(f"Scenario : {scenario}\nSignal   : {meta['label']}\nProduct  : {meta['product']}", language="text")

    st.markdown("**Reasoning steps**")
    for i, step in enumerate(rec.get("reasoning", []), 1):
        st.markdown(
            f"""<div style="display:flex;gap:12px;align-items:flex-start;padding:10px 0;
                border-bottom:0.5px solid #eee;">
              <div style="min-width:28px;height:28px;border-radius:50%;background:#EEEDFE;
                  color:#3C3489;display:flex;align-items:center;justify-content:center;
                  font-size:12px;font-weight:500;flex-shrink:0;">{i}</div>
              <div style="font-size:13px;line-height:1.6;padding-top:4px;">{step}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("**Agent output**")
    st.json({
        "event_confirmed": rec.get("event_confirmed"),
        "confidence": rec.get("confidence"),
        "confidence_label": rec.get("confidence_label"),
        "product": rec.get("product"),
        "product_category": rec.get("product_category"),
        "urgency": rec.get("urgency"),
        "follow_up_questions": rec.get("follow_up_questions", []),
    })

    if rec.get("follow_up_questions"):
        st.markdown("**Suggested follow-up questions**")
        for q in rec["follow_up_questions"]:
            st.markdown(f"- {q}")
