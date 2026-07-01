"""Life Event Detection Engine for FinLife AI.

Analyzes customer transaction patterns to detect major life events
with confidence scoring.
"""

import json
from typing import Optional
from datetime import datetime, timedelta
from collections import defaultdict
from database import get_db


# ── Event Detection Rules ──────────────────────────────────────────

EVENT_TYPES = {
    "salary_hike": {
        "display": "Salary Hike",
        "icon": "💰",
        "description": "Significant increase in monthly salary detected",
    },
    "marriage": {
        "display": "Marriage Planning",
        "icon": "💍",
        "description": "Wedding-related expenditure patterns detected",
    },
    "new_baby": {
        "display": "New Baby",
        "icon": "👶",
        "description": "Baby-related purchases and medical expenses detected",
    },
    "home_purchase": {
        "display": "Home Purchase Intent",
        "icon": "🏠",
        "description": "Real estate and home-related spending patterns detected",
    },
    "retirement": {
        "display": "Retirement Planning",
        "icon": "🏖️",
        "description": "Retirement savings and planning activity detected",
    },
    "travel": {
        "display": "International Travel",
        "icon": "✈️",
        "description": "International travel booking patterns detected",
    },
    "new_emi": {
        "display": "New EMI / Loan Obligation",
        "icon": "📋",
        "description": "New recurring large debit matching EMI/loan pattern detected",
    },
}

# Category keywords for event matching
MARRIAGE_CATEGORIES = {"Wedding Venue", "Jewelry", "Wedding Photography", "Wedding Catering",
                       "Wedding Stationery", "Wedding Clothing", "Wedding Decoration", "Wedding Services"}

BABY_CATEGORIES = {"Hospital", "Baby Products", "Healthcare", "Insurance"}
BABY_KEYWORDS = {"baby", "maternity", "pediatrician", "vaccination", "crib", "diaper", "formula", "child insurance"}

TRAVEL_CATEGORIES = {"International Flight", "International Hotel", "Forex", "Travel Insurance",
                     "Visa Fee", "Travel Shopping"}

HOME_CATEGORIES = {"Real Estate", "Legal Services", "Home Improvement", "Savings"}
HOME_KEYWORDS = {"property", "home loan", "stamp duty", "registration", "valuation", "interior", "down payment"}

RETIREMENT_CATEGORIES = {"Fixed Deposit", "Insurance", "Pension", "Healthcare", "Savings", "Financial Advisory"}
RETIREMENT_KEYWORDS = {"senior", "retirement", "pension", "ppf", "nps", "annual check"}

# EMI / loan detection constants
EMI_CATEGORIES = {"Loan EMI", "Loan", "EMI", "Home Loan EMI", "Car Loan", "Personal Loan", "Education Loan"}
EMI_KEYWORDS = {
    "emi", "loan emi", "home loan", "car loan", "personal loan", "auto loan",
    "education loan", "bike loan", "equated monthly", "loan repayment",
    "mortgage", "hdfc bank emi", "lic emi", "bajaj finserv", "icici emi",
    "emi payment", "installment", "loan debit",
}
EMI_MIN_AMOUNT = 5000  # Minimum debit to count as potential EMI


def get_customer_transactions(customer_id: int) -> list:
    """Fetch all transactions for a customer."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE customer_id = ? ORDER BY date",
            (customer_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def detect_salary_hike(transactions: list) -> Optional[dict]:
    """Detect salary hike from salary credit patterns."""
    salary_txns = [t for t in transactions if t["category"] == "Salary" and t["type"] == "credit"]

    if len(salary_txns) < 4:
        return None

    # Group salary by month
    monthly_salary = {}
    for t in salary_txns:
        month_key = t["date"][:7]  # YYYY-MM
        if month_key not in monthly_salary:
            monthly_salary[month_key] = 0
        monthly_salary[month_key] += t["amount"]

    months = sorted(monthly_salary.keys())
    if len(months) < 4:
        return None

    # Check for significant increase (>20%)
    early_avg = sum(monthly_salary[m] for m in months[:3]) / 3
    late_avg = sum(monthly_salary[m] for m in months[-3:]) / 3

    if early_avg == 0:
        return None

    increase_pct = (late_avg - early_avg) / early_avg

    if increase_pct >= 0.25:  # Spec: ≥25% jump required
        confidence = min(0.95, 0.7 + increase_pct * 0.5)
        return {
            "event_type": "salary_hike",
            "confidence": round(confidence, 2),
            "description": f"Salary increased by {increase_pct*100:.0f}% — from ₹{early_avg:,.0f} to ₹{late_avg:,.0f}/month",
            "evidence": json.dumps({
                "early_salary_avg": round(early_avg, 2),
                "late_salary_avg": round(late_avg, 2),
                "increase_percentage": round(increase_pct * 100, 1),
                "months_analyzed": len(months),
            }),
        }
    return None


def detect_marriage(transactions: list) -> Optional[dict]:
    """Detect marriage planning from wedding-related spending."""
    wedding_txns = [t for t in transactions if t["category"] in MARRIAGE_CATEGORIES]

    if len(wedding_txns) < 3:
        return None

    total_wedding_spend = sum(t["amount"] for t in wedding_txns)
    unique_categories = len(set(t["category"] for t in wedding_txns))

    # Confidence based on number of wedding categories and total spend
    confidence = min(0.95, 0.5 + unique_categories * 0.08 + (total_wedding_spend / 1000000) * 0.1)

    return {
        "event_type": "marriage",
        "confidence": round(confidence, 2),
        "description": f"Wedding planning detected — {unique_categories} wedding categories, ₹{total_wedding_spend:,.0f} total spend",
        "evidence": json.dumps({
            "wedding_transactions": len(wedding_txns),
            "unique_categories": unique_categories,
            "total_spend": round(total_wedding_spend, 2),
            "categories_found": list(set(t["category"] for t in wedding_txns)),
        }),
    }


def detect_new_baby(transactions: list) -> Optional[dict]:
    """Detect new baby from baby and medical spending."""
    baby_txns = []
    for t in transactions:
        if t["category"] in BABY_CATEGORIES:
            desc_lower = t["description"].lower()
            if any(kw in desc_lower for kw in BABY_KEYWORDS):
                baby_txns.append(t)
        if t["category"] == "Baby Products":
            baby_txns.append(t)

    # Deduplicate
    seen_ids = set()
    unique_baby_txns = []
    for t in baby_txns:
        if t["id"] not in seen_ids:
            seen_ids.add(t["id"])
            unique_baby_txns.append(t)

    if len(unique_baby_txns) < 3:
        return None

    total_spend = sum(t["amount"] for t in unique_baby_txns)
    confidence = min(0.95, 0.55 + len(unique_baby_txns) * 0.07)

    return {
        "event_type": "new_baby",
        "confidence": round(confidence, 2),
        "description": f"New baby detected — {len(unique_baby_txns)} baby-related transactions, ₹{total_spend:,.0f} total spend",
        "evidence": json.dumps({
            "baby_transactions": len(unique_baby_txns),
            "total_spend": round(total_spend, 2),
            "items": [t["description"] for t in unique_baby_txns[:5]],
        }),
    }


def detect_home_purchase(transactions: list) -> Optional[dict]:
    """Detect home purchase intent."""
    home_txns = []
    for t in transactions:
        if t["category"] in HOME_CATEGORIES:
            desc_lower = t["description"].lower()
            if any(kw in desc_lower for kw in HOME_KEYWORDS):
                home_txns.append(t)
        if t["category"] == "Real Estate":
            home_txns.append(t)

    seen_ids = set()
    unique_home_txns = []
    for t in home_txns:
        if t["id"] not in seen_ids:
            seen_ids.add(t["id"])
            unique_home_txns.append(t)

    if len(unique_home_txns) < 3:
        return None

    total_spend = sum(t["amount"] for t in unique_home_txns)
    confidence = min(0.95, 0.6 + len(unique_home_txns) * 0.06)

    return {
        "event_type": "home_purchase",
        "confidence": round(confidence, 2),
        "description": f"Home purchase intent detected — {len(unique_home_txns)} real estate transactions, ₹{total_spend:,.0f} total value",
        "evidence": json.dumps({
            "home_transactions": len(unique_home_txns),
            "total_spend": round(total_spend, 2),
            "items": [t["description"] for t in unique_home_txns[:5]],
        }),
    }


def detect_retirement(transactions: list) -> Optional[dict]:
    """Detect retirement planning activity."""
    retirement_txns = []
    for t in transactions:
        desc_lower = t["description"].lower()
        if t["category"] in RETIREMENT_CATEGORIES and any(kw in desc_lower for kw in RETIREMENT_KEYWORDS):
            retirement_txns.append(t)
        if t["category"] in {"Fixed Deposit", "Pension"}:
            retirement_txns.append(t)

    seen_ids = set()
    unique_retirement_txns = []
    for t in retirement_txns:
        if t["id"] not in seen_ids:
            seen_ids.add(t["id"])
            unique_retirement_txns.append(t)

    if len(unique_retirement_txns) < 3:
        return None

    total_spend = sum(t["amount"] for t in unique_retirement_txns)
    confidence = min(0.95, 0.55 + len(unique_retirement_txns) * 0.07)

    return {
        "event_type": "retirement",
        "confidence": round(confidence, 2),
        "description": f"Retirement planning detected — {len(unique_retirement_txns)} pension/savings transactions, ₹{total_spend:,.0f} total",
        "evidence": json.dumps({
            "retirement_transactions": len(unique_retirement_txns),
            "total_spend": round(total_spend, 2),
            "items": [t["description"] for t in unique_retirement_txns[:5]],
        }),
    }


def detect_travel(transactions: list) -> Optional[dict]:
    """Detect international travel patterns."""
    travel_txns = [t for t in transactions if t["category"] in TRAVEL_CATEGORIES]

    if len(travel_txns) < 3:
        return None

    total_spend = sum(t["amount"] for t in travel_txns)
    unique_cats = len(set(t["category"] for t in travel_txns))
    confidence = min(0.95, 0.55 + unique_cats * 0.08 + (total_spend / 500000) * 0.1)

    return {
        "event_type": "travel",
        "confidence": round(confidence, 2),
        "description": f"International travel detected — {len(travel_txns)} travel transactions across {unique_cats} categories, ₹{total_spend:,.0f} total",
        "evidence": json.dumps({
            "travel_transactions": len(travel_txns),
            "unique_categories": unique_cats,
            "total_spend": round(total_spend, 2),
            "categories_found": list(set(t["category"] for t in travel_txns)),
        }),
    }


def detect_new_emi(transactions: list) -> Optional[dict]:
    """Detect new recurring EMI/loan obligation not present in early transaction history.

    Fires when:
    - A large debit (>= EMI_MIN_AMOUNT) matching loan/EMI keywords appears
    - It is NEW — not present in the customer's first 3 months of history
    - Optionally: debt-to-income ratio > 0.30 boosts confidence
    """
    if not transactions:
        return None

    # Sort transactions chronologically
    sorted_txns = sorted(transactions, key=lambda t: t["date"])

    # Compute date boundary: first 3 months = early period, rest = recent period
    early_cutoff = None
    if sorted_txns:
        from datetime import datetime as _dt
        first_date = _dt.strptime(sorted_txns[0]["date"], "%Y-%m-%d")
        early_cutoff = (first_date + timedelta(days=90)).strftime("%Y-%m-%d")

    def _is_emi_txn(t: dict) -> bool:
        """True if transaction looks like an EMI payment."""
        if t["type"] != "debit" or t["amount"] < EMI_MIN_AMOUNT:
            return False
        desc_lower = t["description"].lower()
        cat_match = t["category"] in EMI_CATEGORIES
        kw_match = any(kw in desc_lower for kw in EMI_KEYWORDS)
        return cat_match or kw_match

    # Split into early and recent periods
    early_emis = [t for t in sorted_txns if early_cutoff and t["date"] < early_cutoff and _is_emi_txn(t)]
    recent_emis = [t for t in sorted_txns if (not early_cutoff or t["date"] >= early_cutoff) and _is_emi_txn(t)]

    if not recent_emis:
        return None

    # Require that the EMI pattern is genuinely new (not present early)
    # Allow at most 1 pre-existing EMI (to handle edge cases)
    is_new = len(early_emis) <= 1
    if not is_new:
        return None

    # Compute monthly EMI burden from recent transactions
    months_in_recent = max(
        1,
        round(len([t for t in sorted_txns if not early_cutoff or t["date"] >= early_cutoff]) / 10),
    )
    total_recent_emi = sum(t["amount"] for t in recent_emis)
    avg_monthly_emi = total_recent_emi / months_in_recent

    # Compute average monthly income from salary credits
    salary_txns = [t for t in transactions if t["category"] == "Salary" and t["type"] == "credit"]
    monthly_incomes: dict = {}
    for t in salary_txns:
        mk = t["date"][:7]
        monthly_incomes[mk] = monthly_incomes.get(mk, 0) + t["amount"]
    avg_monthly_income = sum(monthly_incomes.values()) / max(len(monthly_incomes), 1)

    # Debt-to-income ratio
    dti = (avg_monthly_emi / avg_monthly_income) if avg_monthly_income > 0 else 0
    high_dti = dti > 0.30

    # Compute confidence
    base_confidence = 0.60
    # More recent EMI transactions → higher confidence
    base_confidence += min(0.20, len(recent_emis) * 0.05)
    # High DTI is an extra strong signal
    if high_dti:
        base_confidence += 0.10
    confidence = min(0.95, round(base_confidence, 2))

    # Build signals list for traceability
    signals = [f"{len(recent_emis)} new EMI-like debit(s) detected (≥₹{EMI_MIN_AMOUNT:,} each)"]
    if not early_emis:
        signals.append("Pattern is entirely new — zero EMI debits in first 3 months")
    if high_dti:
        signals.append(f"Debt-to-income ratio {dti*100:.1f}% exceeds 30% threshold")

    sample_items = [t["description"] for t in recent_emis[:5]]

    return {
        "event_type": "new_emi",
        "confidence": confidence,
        "description": (
            f"New EMI/loan obligation detected — {len(recent_emis)} recurring large debit(s) "
            f"averaging ₹{avg_monthly_emi:,.0f}/month; "
            f"debt-to-income ratio: {dti*100:.1f}%"
        ),
        "evidence": json.dumps({
            "new_emi_transactions": len(recent_emis),
            "avg_monthly_emi": round(avg_monthly_emi, 2),
            "avg_monthly_income": round(avg_monthly_income, 2),
            "debt_to_income_ratio": round(dti, 4),
            "high_dti_flag": high_dti,
            "signals": signals,
            "sample_items": sample_items,
        }),
    }


# All detection functions
DETECTORS = [
    detect_salary_hike,
    detect_marriage,
    detect_new_baby,
    detect_home_purchase,
    detect_retirement,
    detect_travel,
    detect_new_emi,
]


def detect_events_for_customer(customer_id: int) -> list:
    """Run all event detectors for a customer and return results."""
    transactions = get_customer_transactions(customer_id)

    if not transactions:
        return []

    detected = []
    for detector in DETECTORS:
        result = detector(transactions)
        if result:
            result["customer_id"] = customer_id
            result["detected_at"] = datetime.now().isoformat()
            detected.append(result)

    return detected


def detect_and_store_events(customer_id: int) -> list:
    """Detect events and store in database."""
    events = detect_events_for_customer(customer_id)

    with get_db() as conn:
        # Clear previous events for this customer
        conn.execute("DELETE FROM detected_events WHERE customer_id = ?", (customer_id,))

        for event in events:
            conn.execute(
                """INSERT INTO detected_events (customer_id, event_type, confidence,
                   detected_at, description, evidence)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    event["customer_id"], event["event_type"], event["confidence"],
                    event["detected_at"], event["description"], event["evidence"],
                ),
            )

    return events
