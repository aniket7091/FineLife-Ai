"""Synthetic data generator for FinLife AI demo.

Generates 12 realistic SBI customers with transaction histories
that contain embedded life event patterns for detection.
"""

import random
import json
from datetime import datetime, timedelta
from database import get_db, init_db, reset_db

random.seed(42)

# ── Customer Data ──────────────────────────────────────────────────

CUSTOMERS = [
    {
        "name": "Rahul Sharma",
        "email": "rahul.sharma@email.com",
        "phone": "+91 98765 43210",
        "account_number": "SBI20240001",
        "account_type": "Savings",
        "branch": "Connaught Place",
        "city": "New Delhi",
        "age": 28,
        "occupation": "Software Engineer",
        "monthly_income": 90000,
        "avatar_color": "#3B82F6",
        "life_event": "salary_hike",
    },
    {
        "name": "Priya Patel",
        "email": "priya.patel@email.com",
        "phone": "+91 98765 43211",
        "account_number": "SBI20240002",
        "account_type": "Savings",
        "branch": "Bandra West",
        "city": "Mumbai",
        "age": 26,
        "occupation": "Marketing Manager",
        "monthly_income": 75000,
        "avatar_color": "#EC4899",
        "life_event": "marriage",
    },
    {
        "name": "Aman Verma",
        "email": "aman.verma@email.com",
        "phone": "+91 98765 43212",
        "account_number": "SBI20240003",
        "account_type": "Savings",
        "branch": "Koramangala",
        "city": "Bangalore",
        "age": 30,
        "occupation": "Product Manager",
        "monthly_income": 120000,
        "avatar_color": "#10B981",
        "life_event": "travel",
    },
    {
        "name": "Sneha Reddy",
        "email": "sneha.reddy@email.com",
        "phone": "+91 98765 43213",
        "account_number": "SBI20240004",
        "account_type": "Savings",
        "branch": "Jubilee Hills",
        "city": "Hyderabad",
        "age": 32,
        "occupation": "Doctor",
        "monthly_income": 150000,
        "avatar_color": "#8B5CF6",
        "life_event": "new_baby",
    },
    {
        "name": "Vikram Singh",
        "email": "vikram.singh@email.com",
        "phone": "+91 98765 43214",
        "account_number": "SBI20240005",
        "account_type": "Savings",
        "branch": "Sector 17",
        "city": "Chandigarh",
        "age": 35,
        "occupation": "Business Owner",
        "monthly_income": 200000,
        "avatar_color": "#F59E0B",
        "life_event": "home_purchase",
    },
    {
        "name": "Meera Iyer",
        "email": "meera.iyer@email.com",
        "phone": "+91 98765 43215",
        "account_number": "SBI20240006",
        "account_type": "Savings",
        "branch": "T Nagar",
        "city": "Chennai",
        "age": 58,
        "occupation": "Senior Professor",
        "monthly_income": 130000,
        "avatar_color": "#EF4444",
        "life_event": "retirement",
    },
    {
        "name": "Arjun Nair",
        "email": "arjun.nair@email.com",
        "phone": "+91 98765 43216",
        "account_number": "SBI20240007",
        "account_type": "Savings",
        "branch": "MG Road",
        "city": "Kochi",
        "age": 27,
        "occupation": "Data Scientist",
        "monthly_income": 95000,
        "avatar_color": "#06B6D4",
        "life_event": "salary_hike",
    },
    {
        "name": "Kavita Joshi",
        "email": "kavita.joshi@email.com",
        "phone": "+91 98765 43217",
        "account_number": "SBI20240008",
        "account_type": "Savings",
        "branch": "Aundh",
        "city": "Pune",
        "age": 29,
        "occupation": "UX Designer",
        "monthly_income": 80000,
        "avatar_color": "#D946EF",
        "life_event": "marriage",
    },
    {
        "name": "Ravi Kumar",
        "email": "ravi.kumar@email.com",
        "phone": "+91 98765 43218",
        "account_number": "SBI20240009",
        "account_type": "Savings",
        "branch": "Gomti Nagar",
        "city": "Lucknow",
        "age": 34,
        "occupation": "Civil Engineer",
        "monthly_income": 85000,
        "avatar_color": "#14B8A6",
        "life_event": "home_purchase",
    },
    {
        "name": "Ananya Das",
        "email": "ananya.das@email.com",
        "phone": "+91 98765 43219",
        "account_number": "SBI20240010",
        "account_type": "Savings",
        "branch": "Salt Lake",
        "city": "Kolkata",
        "age": 31,
        "occupation": "Financial Analyst",
        "monthly_income": 100000,
        "avatar_color": "#F97316",
        "life_event": "new_baby",
    },
    {
        "name": "Deepak Gupta",
        "email": "deepak.gupta@email.com",
        "phone": "+91 98765 43220",
        "account_number": "SBI20240011",
        "account_type": "Savings",
        "branch": "Vaishali Nagar",
        "city": "Jaipur",
        "age": 55,
        "occupation": "Retired Army Officer",
        "monthly_income": 110000,
        "avatar_color": "#78716C",
        "life_event": "retirement",
    },
    {
        "name": "Neha Kapoor",
        "email": "neha.kapoor@email.com",
        "phone": "+91 98765 43221",
        "account_number": "SBI20240012",
        "account_type": "Savings",
        "branch": "Rajouri Garden",
        "city": "New Delhi",
        "age": 25,
        "occupation": "Content Creator",
        "monthly_income": 70000,
        "avatar_color": "#A855F7",
        "life_event": "travel",
    },
    {
        "name": "Karan Mehta",
        "email": "karan.mehta@email.com",
        "phone": "+91 98765 43222",
        "account_number": "SBI20240013",
        "account_type": "Savings",
        "branch": "Karol Bagh",
        "city": "New Delhi",
        "age": 31,
        "occupation": "Software Developer",
        "monthly_income": 95000,
        "avatar_color": "#0EA5E9",
        "life_event": "new_emi",
    },
    {
        "name": "Divya Krishnan",
        "email": "divya.krishnan@email.com",
        "phone": "+91 98765 43223",
        "account_number": "SBI20240014",
        "account_type": "Savings",
        "branch": "Electronic City",
        "city": "Bangalore",
        "age": 28,
        "occupation": "HR Manager",
        "monthly_income": 72000,
        "avatar_color": "#F43F5E",
        "life_event": "new_emi",
    },
]


# ── Transaction Categories ─────────────────────────────────────────

REGULAR_CATEGORIES = {
    "Groceries": {"merchants": ["BigBasket", "DMart", "Reliance Fresh", "More Supermarket", "Nature's Basket"], "range": (800, 5000)},
    "Dining": {"merchants": ["Zomato", "Swiggy", "Dominos", "Pizza Hut", "Local Restaurant"], "range": (200, 3000)},
    "Transport": {"merchants": ["Uber", "Ola", "Metro Card", "Petrol Pump", "Rapido"], "range": (100, 3000)},
    "Utilities": {"merchants": ["Electricity Board", "Water Board", "Gas Agency", "Broadband", "Mobile Recharge"], "range": (500, 5000)},
    "Shopping": {"merchants": ["Amazon", "Flipkart", "Myntra", "Ajio", "Local Market"], "range": (500, 8000)},
    "Entertainment": {"merchants": ["Netflix", "BookMyShow", "Spotify", "Amazon Prime", "Hotstar"], "range": (199, 2000)},
    "Healthcare": {"merchants": ["Apollo Pharmacy", "Practo", "1mg", "Hospital", "Diagnostic Lab"], "range": (200, 5000)},
    "Education": {"merchants": ["Coursera", "Udemy", "Book Store", "Coaching Center"], "range": (500, 15000)},
}


# ── Life Event Transaction Generators ──────────────────────────────

def gen_salary_hike_transactions(customer, start_date, months=8):
    """Generate transactions showing salary hike pattern.
    Months 1-4: salary at base, Months 5-8: salary jumps 30%+."""
    txns = []
    base_salary = customer["monthly_income"]
    new_salary = base_salary * 1.33  # 90k → 120k for Rahul

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)
        salary = base_salary if m < 4 else new_salary

        # Salary credit
        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": f"Salary Credit - {'TechCorp India' if customer['name'] == 'Rahul Sharma' else 'Employer'}",
            "category": "Salary",
            "amount": salary,
            "type": "credit",
            "merchant": "Employer",
        })

        # After salary hike, increased discretionary spending
        if m >= 5:
            txns.append({
                "date": (month_date + timedelta(days=random.randint(5, 15))).strftime("%Y-%m-%d"),
                "description": "Premium Restaurant Dinner",
                "category": "Dining",
                "amount": random.uniform(3000, 6000),
                "type": "debit",
                "merchant": "Fine Dining Restaurant",
            })
            txns.append({
                "date": (month_date + timedelta(days=random.randint(10, 20))).strftime("%Y-%m-%d"),
                "description": "Electronics / Gadget Purchase",
                "category": "Shopping",
                "amount": random.uniform(5000, 25000),
                "type": "debit",
                "merchant": random.choice(["Croma", "Amazon", "Flipkart"]),
            })

    return txns


def gen_marriage_transactions(customer, start_date, months=8):
    """Generate transactions showing marriage planning pattern."""
    txns = []
    base_salary = customer["monthly_income"]

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)

        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": "Salary Credit",
            "category": "Salary",
            "amount": base_salary,
            "type": "credit",
            "merchant": "Employer",
        })

    # Wedding-related transactions clustered in months 5-7
    wedding_items = [
        {"desc": "Wedding Venue Booking - Grand Hyatt", "cat": "Wedding Venue", "amt": (200000, 500000), "merchant": "Grand Hyatt"},
        {"desc": "Bridal Jewelry - Tanishq", "cat": "Jewelry", "amt": (150000, 400000), "merchant": "Tanishq"},
        {"desc": "Wedding Photography Package", "cat": "Wedding Photography", "amt": (50000, 150000), "merchant": "WedMeGood Studio"},
        {"desc": "Catering Service Advance", "cat": "Wedding Catering", "amt": (100000, 300000), "merchant": "Royal Caterers"},
        {"desc": "Wedding Invitation Cards", "cat": "Wedding Stationery", "amt": (15000, 40000), "merchant": "Vistaprint"},
        {"desc": "Bridal Lehenga - Sabyasachi", "cat": "Wedding Clothing", "amt": (80000, 200000), "merchant": "Sabyasachi Store"},
        {"desc": "Wedding Decoration Advance", "cat": "Wedding Decoration", "amt": (50000, 120000), "merchant": "FNP Weddings"},
        {"desc": "Mehendi Artist Booking", "cat": "Wedding Services", "amt": (10000, 30000), "merchant": "Mehendi Arts"},
    ]

    for i, item in enumerate(wedding_items):
        day_offset = 30 * 5 + random.randint(0, 60)  # Spread across months 5-7
        txns.append({
            "date": (start_date + timedelta(days=day_offset + i * 3)).strftime("%Y-%m-%d"),
            "description": item["desc"],
            "category": item["cat"],
            "amount": random.uniform(*item["amt"]),
            "type": "debit",
            "merchant": item["merchant"],
        })

    return txns


def gen_travel_transactions(customer, start_date, months=8):
    """Generate transactions showing international travel pattern."""
    txns = []
    base_salary = customer["monthly_income"]

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)

        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": "Salary Credit",
            "category": "Salary",
            "amount": base_salary,
            "type": "credit",
            "merchant": "Employer",
        })

    # Travel transactions clustered in months 6-7
    travel_items = [
        {"desc": "International Flight - Delhi to London", "cat": "International Flight", "amt": (45000, 85000), "merchant": "MakeMyTrip"},
        {"desc": "Hotel Booking - London Marriott", "cat": "International Hotel", "amt": (60000, 120000), "merchant": "Booking.com"},
        {"desc": "Forex Purchase - GBP", "cat": "Forex", "amt": (50000, 150000), "merchant": "BookMyForex"},
        {"desc": "Travel Insurance Premium", "cat": "Travel Insurance", "amt": (5000, 15000), "merchant": "ICICI Lombard"},
        {"desc": "Visa Application Fee - UK", "cat": "Visa Fee", "amt": (10000, 20000), "merchant": "VFS Global"},
        {"desc": "Travel Gear - Luggage & Accessories", "cat": "Travel Shopping", "amt": (5000, 20000), "merchant": "Amazon"},
        {"desc": "Return Flight - London to Delhi", "cat": "International Flight", "amt": (40000, 75000), "merchant": "Yatra"},
        {"desc": "International Roaming Pack", "cat": "Telecom", "amt": (1500, 4000), "merchant": "Airtel"},
    ]

    for i, item in enumerate(travel_items):
        day_offset = 30 * 6 + random.randint(0, 30)
        txns.append({
            "date": (start_date + timedelta(days=day_offset + i * 2)).strftime("%Y-%m-%d"),
            "description": item["desc"],
            "category": item["cat"],
            "amount": random.uniform(*item["amt"]),
            "type": "debit",
            "merchant": item["merchant"],
        })

    return txns


def gen_new_baby_transactions(customer, start_date, months=8):
    """Generate transactions showing new baby pattern."""
    txns = []
    base_salary = customer["monthly_income"]

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)
        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": "Salary Credit",
            "category": "Salary",
            "amount": base_salary,
            "type": "credit",
            "merchant": "Employer",
        })

    baby_items = [
        {"desc": "Hospital - Maternity Ward", "cat": "Hospital", "amt": (50000, 200000), "merchant": "Apollo Hospital"},
        {"desc": "Baby Products - Diapers & Formula", "cat": "Baby Products", "amt": (3000, 8000), "merchant": "FirstCry"},
        {"desc": "Pediatrician Consultation", "cat": "Healthcare", "amt": (1000, 3000), "merchant": "Dr. Kids Clinic"},
        {"desc": "Baby Crib & Furniture", "cat": "Baby Products", "amt": (15000, 40000), "merchant": "MeeMee Store"},
        {"desc": "Baby Clothing & Essentials", "cat": "Baby Products", "amt": (5000, 15000), "merchant": "Hopscotch"},
        {"desc": "Child Insurance Premium", "cat": "Insurance", "amt": (10000, 30000), "merchant": "LIC of India"},
        {"desc": "Vaccination - Baby", "cat": "Healthcare", "amt": (2000, 5000), "merchant": "Apollo Hospital"},
    ]

    for i, item in enumerate(baby_items):
        day_offset = 30 * 5 + random.randint(0, 45)
        txns.append({
            "date": (start_date + timedelta(days=day_offset + i * 4)).strftime("%Y-%m-%d"),
            "description": item["desc"],
            "category": item["cat"],
            "amount": random.uniform(*item["amt"]),
            "type": "debit",
            "merchant": item["merchant"],
        })

    return txns


def gen_home_purchase_transactions(customer, start_date, months=8):
    """Generate transactions showing home purchase intent."""
    txns = []
    base_salary = customer["monthly_income"]

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)
        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": "Salary Credit",
            "category": "Salary",
            "amount": base_salary,
            "type": "credit",
            "merchant": "Employer",
        })

    home_items = [
        {"desc": "Property Site Visit - Transport", "cat": "Real Estate", "amt": (2000, 5000), "merchant": "Uber"},
        {"desc": "Home Loan Application Fee", "cat": "Real Estate", "amt": (5000, 15000), "merchant": "SBI Home Loans"},
        {"desc": "Property Valuation Report", "cat": "Real Estate", "amt": (3000, 8000), "merchant": "Property Valuer"},
        {"desc": "Legal Consultation - Property", "cat": "Legal Services", "amt": (10000, 30000), "merchant": "Advocate & Co"},
        {"desc": "Home Interior Planning", "cat": "Home Improvement", "amt": (20000, 50000), "merchant": "Livspace"},
        {"desc": "Stamp Duty & Registration Deposit", "cat": "Real Estate", "amt": (100000, 300000), "merchant": "Govt Revenue Dept"},
        {"desc": "Large Fixed Deposit for Down Payment", "cat": "Savings", "amt": (500000, 1500000), "merchant": "SBI FD"},
    ]

    for i, item in enumerate(home_items):
        day_offset = 30 * 4 + random.randint(0, 60)
        txns.append({
            "date": (start_date + timedelta(days=day_offset + i * 5)).strftime("%Y-%m-%d"),
            "description": item["desc"],
            "category": item["cat"],
            "amount": random.uniform(*item["amt"]),
            "type": "debit",
            "merchant": item["merchant"],
        })

    return txns


def gen_retirement_transactions(customer, start_date, months=8):
    """Generate transactions showing retirement planning."""
    txns = []
    base_salary = customer["monthly_income"]

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)
        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": "Salary / Pension Credit",
            "category": "Salary",
            "amount": base_salary,
            "type": "credit",
            "merchant": "Employer / Pension",
        })

    retirement_items = [
        {"desc": "Senior Citizen FD - 5 Year", "cat": "Fixed Deposit", "amt": (200000, 500000), "merchant": "SBI FD"},
        {"desc": "Health Insurance Premium - Senior", "cat": "Insurance", "amt": (25000, 60000), "merchant": "Star Health"},
        {"desc": "Pension Fund Contribution", "cat": "Pension", "amt": (30000, 80000), "merchant": "NPS"},
        {"desc": "Medical Check-up - Annual", "cat": "Healthcare", "amt": (8000, 20000), "merchant": "Medanta Hospital"},
        {"desc": "PPF Account Deposit", "cat": "Savings", "amt": (50000, 150000), "merchant": "SBI PPF"},
        {"desc": "Retirement Planning Consultation", "cat": "Financial Advisory", "amt": (5000, 15000), "merchant": "HDFC Advisory"},
    ]

    for i, item in enumerate(retirement_items):
        day_offset = 30 * 3 + random.randint(0, 90)
        txns.append({
            "date": (start_date + timedelta(days=day_offset + i * 8)).strftime("%Y-%m-%d"),
            "description": item["desc"],
            "category": item["cat"],
            "amount": random.uniform(*item["amt"]),
            "type": "debit",
            "merchant": item["merchant"],
        })

    return txns


def gen_new_emi_transactions(customer, start_date, months=8):
    """Generate transactions showing a new EMI/loan obligation.

    Design:
    - Months 1-3 (early period): No EMI-like debits at all — clean history.
    - Months 4-8 (recent period): Consistent monthly EMI debits >5000 with
      loan keywords so the detector fires with high confidence.
    - Salary credits throughout for income baseline.
    - DTI ratio intentionally set above 30% to trigger the extra signal.
    """
    txns = []
    base_salary = customer["monthly_income"]
    # EMI amount ~35% of monthly income to push DTI above 30%
    emi_amount = round(base_salary * 0.36, 2)

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)

        # Salary credit every month
        txns.append({
            "date": (month_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
            "description": "Salary Credit",
            "category": "Salary",
            "amount": base_salary,
            "type": "credit",
            "merchant": "Employer",
        })

        # EMI debit only in months 4+ (index >= 3) — genuinely new
        if m >= 3:
            emi_merchants = ["HDFC Bank EMI", "Bajaj Finserv", "ICICI EMI", "SBI Home Loan EMI"]
            txns.append({
                "date": (month_date + timedelta(days=random.randint(3, 7))).strftime("%Y-%m-%d"),
                "description": f"Loan EMI - {random.choice(emi_merchants)}",
                "category": "Loan EMI",
                "amount": emi_amount,
                "type": "debit",
                "merchant": random.choice(emi_merchants),
            })

    return txns


EVENT_GENERATORS = {
    "salary_hike": gen_salary_hike_transactions,
    "marriage": gen_marriage_transactions,
    "travel": gen_travel_transactions,
    "new_baby": gen_new_baby_transactions,
    "home_purchase": gen_home_purchase_transactions,
    "retirement": gen_retirement_transactions,
    "new_emi": gen_new_emi_transactions,
}


def generate_regular_transactions(customer, start_date, months=8):
    """Generate regular monthly spending transactions."""
    txns = []

    for m in range(months):
        month_date = start_date + timedelta(days=30 * m)

        # Pick 4-7 regular transaction categories per month
        categories = random.sample(list(REGULAR_CATEGORIES.keys()), random.randint(4, 7))

        for cat in categories:
            cat_info = REGULAR_CATEGORIES[cat]
            # 1-3 transactions per category per month
            for _ in range(random.randint(1, 3)):
                txns.append({
                    "date": (month_date + timedelta(days=random.randint(1, 28))).strftime("%Y-%m-%d"),
                    "description": f"{cat} - {random.choice(cat_info['merchants'])}",
                    "category": cat,
                    "amount": round(random.uniform(*cat_info["range"]), 2),
                    "type": "debit",
                    "merchant": random.choice(cat_info["merchants"]),
                })

    return txns


def seed_database():
    """Seed the database with customers and transactions."""
    reset_db()

    start_date = datetime(2025, 11, 1)

    with get_db() as conn:
        for cust_data in CUSTOMERS:
            life_event = cust_data.pop("life_event")

            # Insert customer
            conn.execute(
                """INSERT INTO customers (name, email, phone, account_number, account_type,
                   branch, city, age, occupation, monthly_income, avatar_color)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    cust_data["name"], cust_data["email"], cust_data["phone"],
                    cust_data["account_number"], cust_data["account_type"],
                    cust_data["branch"], cust_data["city"], cust_data["age"],
                    cust_data["occupation"], cust_data["monthly_income"],
                    cust_data["avatar_color"],
                ),
            )
            customer_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

            # Generate life event transactions
            event_gen = EVENT_GENERATORS[life_event]
            event_txns = event_gen(cust_data, start_date)

            # Generate regular transactions
            regular_txns = generate_regular_transactions(cust_data, start_date)

            # Combine and sort all transactions
            all_txns = event_txns + regular_txns
            all_txns.sort(key=lambda t: t["date"])

            # Calculate running balance
            balance = cust_data["monthly_income"] * 3  # Start with 3 months salary
            for txn in all_txns:
                if txn["type"] == "credit":
                    balance += txn["amount"]
                else:
                    balance -= txn["amount"]
                txn["balance_after"] = round(max(balance, 1000), 2)  # Prevent negative

                # Insert transaction
                conn.execute(
                    """INSERT INTO transactions (customer_id, date, description, category,
                       amount, type, balance_after, merchant)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        customer_id, txn["date"], txn["description"],
                        txn["category"], round(txn["amount"], 2), txn["type"],
                        txn["balance_after"], txn.get("merchant", ""),
                    ),
                )

    print(f"✅ Seeded {len(CUSTOMERS)} customers with transactions")


if __name__ == "__main__":
    seed_database()
