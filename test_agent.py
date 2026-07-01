import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.database import get_db
from backend.engine.agent import run_agent_analysis

# Get first customer
with get_db() as conn:
    row = conn.execute("SELECT id, name FROM customers LIMIT 1").fetchone()

if row:
    print(f"Running agent analysis for {row['name']} (ID {row['id']})...")
    result = run_agent_analysis(row['id'])
    print("\nRecommendations:")
    for rec in result.get('recommendations', []):
        print(f"Product: {rec['product_name']}")
        print(f"Message: {rec['message']}")
        print("Reasoning:")
        for r in rec.get('llm_reasoning', []):
            print(f"  - {r}")
    print("\nTraces:")
    for trace in result.get('traces', []):
        if trace['step_number'] == 4:
            print(trace['reasoning'])
else:
    print("No customers found.")
