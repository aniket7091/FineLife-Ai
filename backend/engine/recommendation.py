"""Product Recommendation Engine for FinLife AI.

Maps detected life events to relevant SBI financial products
with personalized parameters and messages using Groq LLM.
"""

import json
import os
from typing import Optional
from dotenv import load_dotenv

try:
    from groq import Groq
except ImportError:
    Groq = None

# Product Catalog
PRODUCT_CATALOG = {
    "salary_hike": {
        "product_name": "SBI SIP via YONO Invest",
        "product_type": "Investment",
        "icon": "\U0001f4c8",
        "features": [
            "Start with as low as Rs.500/month via YONO app",
            "Diversified mutual fund options",
            "Auto-debit from SBI account",
            "Tax benefits under Section 80C",
            "Flexible tenure and SIP amount",
        ],
        "cta": "Start Your SIP on YONO",
    },
    "marriage": {
        "product_name": "SBI Joint Savings Account",
        "product_type": "Banking",
        "icon": "\U0001f451",
        "features": [
            "Joint account for married couples",
            "Higher combined balance benefits",
            "Shared debit card access for both holders",
            "Combined insurance coverage options",
            "Full digital banking via YONO for both",
        ],
        "cta": "Open Joint Account",
    },
    "new_baby": {
        "product_name": "SBI Life Smart Champ",
        "product_type": "Insurance",
        "icon": "\U0001f392",
        "features": [
            "Child education + life cover in one plan",
            "Guaranteed payouts for education milestones",
            "Premium waiver on parent's death",
            "Flexible premium payment terms",
            "Tax benefits under Section 80C & 10(10D)",
        ],
        "cta": "Secure Your Child's Education",
    },
    "home_purchase": {
        "product_name": "SBI Personal Loan",
        "product_type": "Loan",
        "icon": "\U0001f3e0",
        "features": [
            "Quick disbursal -- funds in 24 hours",
            "No collateral required",
            "Competitive interest rates from 10.90% p.a.",
            "Flexible tenure up to 72 months",
            "Use for down payment, registration, or renovation",
        ],
        "cta": "Check Personal Loan Eligibility",
    },
    "travel": {
        "product_name": "SBI Forex Travel Card",
        "product_type": "Card",
        "icon": "\U0001f30f",
        "features": [
            "Multi-currency preloaded travel card",
            "Accepted at 30M+ merchants worldwide",
            "Zero cross-currency markup",
            "Emergency cash assistance abroad",
            "Complimentary travel insurance cover",
        ],
        "cta": "Get Your Forex Travel Card",
    },
    "retirement": {
        "product_name": "SBI Life Saral Pension",
        "product_type": "Insurance",
        "icon": "\U0001f3d6",
        "features": [
            "Guaranteed lifelong pension income",
            "Single or joint life annuity options",
            "Return of purchase price on death",
            "Immediate annuity -- starts paying right away",
            "Recognised under NPS & pension regulations",
        ],
        "cta": "Start Your Pension Plan",
    },
    "new_emi": {
        "product_name": "SBI Life Smart Shield",
        "product_type": "Insurance",
        "icon": "\U0001f6e1",
        "features": [
            "Term insurance covering outstanding loan balance",
            "EMI protection -- bank pays EMI if customer is disabled",
            "Decreasing cover tracks falling loan principal",
            "Affordable premiums, high sum assured",
            "Critical illness rider available",
        ],
        "cta": "Protect Your EMI Obligations",
    },
}

# Groq LLM Configuration

SBI_PRODUCTS_TEXT = """
AVAILABLE SBI PRODUCTS (use EXACT names from this list only):

- SBI SIP via YONO Invest -> Salary surplus, wealth creation, new income
- SBI Life Smart Champ -> Child education + life cover, for new parents
- SBI Life Saral Pension -> Guaranteed retirement income, annuity
- SBI Life Smart Shield -> Home loan / EMI protection, new debt obligations
- SBI Personal Loan -> Wedding expenses, home down payment, large immediate needs
- SBI Joint Savings Account -> Newly married couples, joint finances
- SBI Forex Travel Card -> International travel, forex needs
- SBI Card PRIME -> High-income earners, luxury rewards, travel perks
"""

SYSTEM_PROMPT = """You are FinLife AI -- an agentic financial advisor embedded inside SBI's banking platform.

Your core behaviour: You PROACTIVELY detect life events and recommend the perfect SBI product at exactly the right moment -- before the customer even thinks to ask.

You receive:
- Customer profile (name, age, city, occupation, income)
- A life event already detected by the rule engine (with confidence + signals)
- Recent transactions

Your job:
1. Validate the detected event using the transaction evidence
2. Select the SINGLE most relevant SBI product for this exact moment
3. Write a warm, personalised proactive message addressing the customer by first name (2-3 sentences, empathetic tone, no sales jargon)
4. Explain your reasoning step-by-step -- show the agentic decision chain

""" + SBI_PRODUCTS_TEXT + """

CRITICAL RULES:
- Never recommend more than one product
- Address customer by first name only
- Reasoning must have exactly 4 steps
- Message must feel like it came from a trusted advisor, not a bank bot
- Urgency = High if action now saves money or protects against imminent risk

RESPOND ONLY WITH VALID JSON -- no preamble, no markdown fences, nothing outside the JSON object:
{
  "product": "<exact product name from list above>",
  "product_category": "<Insurance|Investment|Banking|Loan|Deposit>",
  "urgency": "<Low|Medium|High>",
  "message": "<personalised 2-3 sentence proactive message>",
  "reasoning": [
    "<Step 1: What transaction signal triggered this>",
    "<Step 2: How you confirmed the life event>",
    "<Step 3: Why this specific product is the right fit>",
    "<Step 4: Why acting now matters for this customer>"
  ]
}"""


def build_prompt(customer: dict, event: dict, transactions: list) -> str:
    txn_lines = "\n".join([
        f"  [{t['date']}] {t.get('merchant', 'Unknown')} ({t['category']}) | "
        f"Rs.{abs(t['amount']):,.0f} {'(credit)' if t['type'] == 'credit' else '(debit)'}"
        for t in transactions
    ])

    evidence = json.loads(event.get("evidence", "{}"))
    metrics_str = json.dumps(evidence, indent=2)

    return f"""CUSTOMER PROFILE
Name   : {customer.get("name", "Customer")}
Age    : {customer.get("age", "N/A")}
City   : {customer.get("city", "N/A")}
Income : Rs.{customer.get("monthly_income", 0):,}/month
Occupation: {customer.get("occupation", "N/A")}

RULE ENGINE OUTPUT
Event detected : {event.get("display", event.get("event_type"))}
Confidence     : {event.get("confidence", 0) * 100}%
Description    : {event.get("description", "")}
Raw metrics    : {metrics_str}

RECENT TRANSACTIONS
{txn_lines}

Using the above evidence, generate the FinLife AI recommendation JSON."""


def generate_personalized_message(customer_name: str, event_type: str, event_data: dict, product: dict) -> str:
    """Generate a personalized proactive message for the customer using static rules."""
    first_name = customer_name.split()[0]

    messages = {
        "salary_hike": (
            f"Congratulations {first_name}! We noticed your income has grown by "
            f"{event_data.get('increase_percentage', 30):.0f}%. This is a great time to start building wealth. "
            f"With your new earning power, a {product['product_name']} starting at just "
            f"Rs.{max(5000, int(event_data.get('late_salary_avg', 100000) * 0.1)):,}/month "
            f"could help you accumulate significant wealth over time. Would you like to explore your options?"
        ),
        "marriage": (
            f"Best wishes {first_name}! We see you're planning for a beautiful new chapter. "
            f"A {product['product_name']} can help you and your partner manage finances together seamlessly. "
            f"With shared access and combined benefits, it's the perfect way to start your married life. "
            f"Shall we set one up for you?"
        ),
        "new_baby": (
            f"Congratulations on the new arrival, {first_name}! Your child's future starts today. "
            f"The {product['product_name']} offers government-backed returns at 8.2% p.a. -- "
            f"a small monthly investment now can grow into a substantial education fund. "
            f"Start securing their dreams today!"
        ),
        "home_purchase": (
            f"{first_name}, we noticed you're exploring your dream home! "
            f"With the {product['product_name']}, you can get pre-approved in just 48 hours "
            f"with rates starting at 10.90% p.a. "
            f"Based on your income profile, you may be eligible for a significant loan amount. "
            f"Let us help make your home ownership dream a reality!"
        ),
        "travel": (
            f"Exciting travels ahead, {first_name}! The {product['product_name']} is your perfect companion abroad. "
            f"Load multiple currencies, enjoy zero markup, and get complimentary travel insurance -- "
            f"all in one smart card. Based on your travel spend, "
            f"we recommend loading your card in advance for the best exchange rates!"
        ),
        "retirement": (
            f"{first_name}, planning for a comfortable retirement is one of the smartest decisions. "
            f"The {product['product_name']} provides a guaranteed lifelong pension income starting immediately. "
            f"With flexible annuity options and return of purchase price on death, you can ensure "
            f"a steady income stream post-retirement. Let's discuss the best plan for your needs!"
        ),
        "new_emi": (
            f"{first_name}, we noticed a new recurring loan obligation in your account. "
            f"The {product['product_name']} is designed exactly for this moment -- it protects your "
            f"family if you're ever unable to pay your EMIs. "
            f"Secure your financial commitments with affordable premiums and comprehensive coverage today!"
        ),
    }

    return messages.get(event_type, f"Dear {first_name}, we have a personalized recommendation for you!")


def generate_recommendation(customer_id: int, customer: dict, event: dict, transactions: list = None) -> dict:
    """Generate a product recommendation for a detected event, powered by Groq if available."""
    if transactions is None:
        transactions = []

    event_type = event["event_type"]
    product = PRODUCT_CATALOG.get(event_type)

    if not product:
        return None

    # Work on a local copy so we don't mutate the shared catalog dict
    product = dict(product)

    evidence = json.loads(event.get("evidence", "{}"))
    customer_name = customer.get("name", "Customer")

    # Try Groq LLM first
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")

    llm_reasoning = []
    message = None
    priority = "medium"

    if api_key and Groq:
        try:
            client = Groq(api_key=api_key)
            user_prompt = build_prompt(customer, event, transactions)

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=1000,
                temperature=0.4,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
            )

            raw_text = response.choices[0].message.content.strip()
            raw_text = raw_text.replace("```json", "").replace("```", "").strip()
            data = json.loads(raw_text)

            message = data.get("message")
            llm_reasoning = data.get("reasoning", [])
            urgency = data.get("urgency", "Medium")
            priority = "high" if urgency.lower() == "high" else "medium"

            if data.get("product"):
                product["product_name"] = data["product"]

        except Exception as e:
            print(f"Groq API error during recommendation: {e}")
            message = None

    # Fallback to static rules
    if not message:
        message = generate_personalized_message(customer_name, event_type, evidence, product)
        priority = "high" if event.get("confidence", 0) >= 0.85 else "medium"
        llm_reasoning = [
            f"Detected {event_type} with {event.get('confidence', 0)*100:.0f}% confidence.",
            f"Analyzed {len(transactions)} recent transactions matching rule engine constraints.",
            f"Matched with {product['product_name']} from static catalog.",
            "Generated fallback template message.",
        ]

    return {
        "customer_id": customer_id,
        "event_type": event_type,
        "product_name": product["product_name"],
        "product_type": product["product_type"],
        "message": message,
        "personalized_params": json.dumps({
            "icon": product["icon"],
            "features": product["features"],
            "cta": product["cta"],
            "confidence": event.get("confidence", 0),
            "event_description": event.get("description", ""),
        }),
        "priority": priority,
        "llm_reasoning": llm_reasoning,
    }


def get_product_info(event_type: str) -> dict:
    """Get product catalog info for an event type."""
    return PRODUCT_CATALOG.get(event_type, {})
