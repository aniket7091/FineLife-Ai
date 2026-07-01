"""AI Agent with Reasoning Traces for FinLife AI.

Orchestrates the full analysis pipeline with step-by-step reasoning,
logging each decision for explainability.
"""

import json
import time
from typing import Optional
from datetime import datetime
from database import get_db
from engine.event_detector import (
    detect_events_for_customer,
    detect_and_store_events,
    get_customer_transactions,
    EVENT_TYPES,
)
from engine.recommendation import generate_recommendation, get_product_info, PRODUCT_CATALOG


def get_customer_info(customer_id: int) -> Optional[dict]:
    """Fetch customer info."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return dict(row) if row else None


def run_agent_analysis(customer_id: int) -> dict:
    """Run the full agentic analysis pipeline with reasoning traces.

    Steps:
    1. Data Collection – gather customer profile & transactions
    2. Pattern Analysis – run all event detectors
    3. Event Classification – classify and score events
    4. Product Matching – select optimal SBI products
    5. Message Generation – create personalized outreach
    6. Trace Logging – store reasoning chain
    """
    traces = []
    start_time = time.time()

    customer = get_customer_info(customer_id)
    if not customer:
        return {"error": "Customer not found", "traces": []}

    # ── Step 1: Data Collection ────────────────────────────────────
    step_start = time.time()
    transactions = get_customer_transactions(customer_id)

    total_credits = sum(t["amount"] for t in transactions if t["type"] == "credit")
    total_debits = sum(t["amount"] for t in transactions if t["type"] == "debit")
    categories = list(set(t["category"] for t in transactions))

    traces.append({
        "step_number": 1,
        "step_name": "Data Collection",
        "step_type": "data_gathering",
        "input_data": json.dumps({"customer_id": customer_id, "customer_name": customer["name"]}),
        "output_data": json.dumps({
            "transactions_found": len(transactions),
            "total_credits": round(total_credits, 2),
            "total_debits": round(total_debits, 2),
            "unique_categories": len(categories),
            "date_range": f"{transactions[0]['date']} to {transactions[-1]['date']}" if transactions else "N/A",
        }),
        "reasoning": (
            f"Collected {len(transactions)} transactions for {customer['name']} "
            f"({customer['occupation']}, {customer['city']}). "
            f"Total income: ₹{total_credits:,.0f}, Total spending: ₹{total_debits:,.0f}. "
            f"Found {len(categories)} unique spending categories to analyze."
        ),
        "duration_ms": int((time.time() - step_start) * 1000),
        "timestamp": datetime.now().isoformat(),
    })

    # ── Step 2: Pattern Analysis ───────────────────────────────────
    step_start = time.time()
    detected_events = detect_events_for_customer(customer_id)

    traces.append({
        "step_number": 2,
        "step_name": "Pattern Analysis",
        "step_type": "analysis",
        "input_data": json.dumps({"categories": categories[:10], "transaction_count": len(transactions)}),
        "output_data": json.dumps({
            "events_detected": len(detected_events),
            "event_types": [e["event_type"] for e in detected_events],
        }),
        "reasoning": (
            f"Ran 7 pattern detection algorithms (salary_hike, marriage, new_baby, "
            f"home_purchase, retirement, travel, new_emi) against {len(transactions)} transactions. "
            f"Detected {len(detected_events)} potential life event(s): "
            f"{', '.join(EVENT_TYPES.get(e['event_type'], {}).get('display', e['event_type'].replace('_', ' ').title()) for e in detected_events) or 'None'}."
        ),
        "duration_ms": int((time.time() - step_start) * 1000),
        "timestamp": datetime.now().isoformat(),
    })

    # ── Step 3: Event Classification ───────────────────────────────
    step_start = time.time()
    classified_events = []

    for event in detected_events:
        evidence = json.loads(event.get("evidence", "{}"))
        event_info = EVENT_TYPES.get(
            event["event_type"],
            {"display": event["event_type"].replace("_", " ").title()},
        )

        classification = {
            "event": event_info["display"],
            "event_type": event["event_type"],
            "confidence": event["confidence"],
            "description": event["description"],
            "evidence_summary": evidence,
        }
        classified_events.append(classification)

    # Sort by confidence
    classified_events.sort(key=lambda x: x["confidence"], reverse=True)

    primary_event = classified_events[0] if classified_events else None

    traces.append({
        "step_number": 3,
        "step_name": "Event Classification",
        "step_type": "classification",
        "input_data": json.dumps({"raw_events": len(detected_events)}),
        "output_data": json.dumps({
            "classified_events": [
                {"event": e["event"], "confidence": e["confidence"]}
                for e in classified_events
            ],
            "primary_event": primary_event["event"] if primary_event else "None",
        }),
        "reasoning": (
            f"Classified {len(classified_events)} events with confidence scoring. "
            + (
                f"Primary event: '{primary_event['event']}' with {primary_event['confidence']*100:.0f}% confidence. "
                f"Evidence: {primary_event['description']}."
                if primary_event
                else "No significant life events detected at this time."
            )
        ),
        "duration_ms": int((time.time() - step_start) * 1000),
        "timestamp": datetime.now().isoformat(),
    })

    # ── Step 4: Product Matching ───────────────────────────────────
    step_start = time.time()
    recommendations = []

    for event in detected_events:
        rec = generate_recommendation(customer_id, customer, event, transactions)
        if rec:
            recommendations.append(rec)

    traces.append({
        "step_number": 4,
        "step_name": "Product Matching",
        "step_type": "recommendation",
        "input_data": json.dumps({"events_to_match": len(classified_events)}),
        "output_data": json.dumps({
            "products_matched": [r["product_name"] for r in recommendations],
            "priorities": [r["priority"] for r in recommendations],
        }),
        "reasoning": (
            f"Matched {len(recommendations)} SBI products to detected events. "
            + " ".join(
                f"'{r['product_name']}' (priority: {r['priority']}) for {r['event_type']}."
                for r in recommendations
            )
            + ("\n\nAgentic AI Reasoning:\n" + "\n".join(f"- {step}" for step in recommendations[0].get("llm_reasoning", [])) if recommendations and recommendations[0].get("llm_reasoning") else "")
            if recommendations
            else "No product matches found."
        ),
        "duration_ms": int((time.time() - step_start) * 1000),
        "timestamp": datetime.now().isoformat(),
    })

    # ── Step 5: Message Generation ─────────────────────────────────
    step_start = time.time()
    messages = [r["message"] for r in recommendations if r.get("message")]

    traces.append({
        "step_number": 5,
        "step_name": "Message Generation",
        "step_type": "generation",
        "input_data": json.dumps({"recommendations_count": len(recommendations)}),
        "output_data": json.dumps({"messages_generated": len(messages)}),
        "reasoning": (
            f"Generated {len(messages)} personalized proactive messages for {customer['name']}. "
            f"Messages are tailored based on transaction patterns, income level (₹{customer['monthly_income']:,}/month), "
            f"and detected life events. Each message includes product-specific details and a clear call-to-action."
        ),
        "duration_ms": int((time.time() - step_start) * 1000),
        "timestamp": datetime.now().isoformat(),
    })

    # ── Step 6: Trace Logging ──────────────────────────────────────
    step_start = time.time()
    total_duration = int((time.time() - start_time) * 1000)

    traces.append({
        "step_number": 6,
        "step_name": "Trace Logging",
        "step_type": "logging",
        "input_data": json.dumps({"total_steps": 6}),
        "output_data": json.dumps({
            "total_duration_ms": total_duration,
            "analysis_complete": True,
        }),
        "reasoning": (
            f"Analysis pipeline completed in {total_duration}ms. "
            f"All reasoning traces logged for explainability. "
            f"Agent produced {len(recommendations)} actionable recommendations with full audit trail."
        ),
        "duration_ms": int((time.time() - step_start) * 1000),
        "timestamp": datetime.now().isoformat(),
    })

    # Store traces and events in DB
    _store_traces(customer_id, traces)
    with get_db() as conn:
        conn.execute("DELETE FROM recommendations WHERE customer_id = ?", (customer_id,))
    detect_and_store_events(customer_id)
    _store_recommendations(customer_id, recommendations)

    # Build agent output
    agent_outputs = []
    for i, event in enumerate(classified_events):
        product = PRODUCT_CATALOG.get(event["event_type"], {})
        agent_outputs.append({
            "event": event["event"],
            "confidence": event["confidence"],
            "product": product.get("product_name", "N/A"),
            "message": recommendations[i]["message"] if i < len(recommendations) else "",
            "reasoning": [t["reasoning"] for t in traces],
        })

    return {
        "customer": customer,
        "events": classified_events,
        "recommendations": recommendations,
        "agent_outputs": agent_outputs,
        "traces": traces,
        "total_duration_ms": total_duration,
    }


def _store_traces(customer_id: int, traces: list):
    """Store agent traces in database."""
    with get_db() as conn:
        conn.execute("DELETE FROM agent_traces WHERE customer_id = ?", (customer_id,))
        for trace in traces:
            conn.execute(
                """INSERT INTO agent_traces (customer_id, step_number, step_name, step_type,
                   input_data, output_data, reasoning, duration_ms, timestamp)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    customer_id, trace["step_number"], trace["step_name"],
                    trace["step_type"], trace["input_data"], trace["output_data"],
                    trace["reasoning"], trace["duration_ms"], trace["timestamp"],
                ),
            )


def _store_recommendations(customer_id: int, recommendations: list):
    """Store recommendations in database."""
    with get_db() as conn:
        conn.execute("DELETE FROM recommendations WHERE customer_id = ?", (customer_id,))
        for rec in recommendations:
            # Get the event_id
            event_row = conn.execute(
                "SELECT id FROM detected_events WHERE customer_id = ? AND event_type = ?",
                (customer_id, rec["event_type"]),
            ).fetchone()
            event_id = event_row[0] if event_row else None

            conn.execute(
                """INSERT INTO recommendations (customer_id, event_id, product_name,
                   product_type, message, personalized_params, priority)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    customer_id, event_id, rec["product_name"], rec["product_type"],
                    rec["message"], rec["personalized_params"], rec["priority"],
                ),
            )

def get_customer_analysis(customer_id: int) -> dict:
    """Read stored analysis results and reconstruct agent_outputs for chat."""
    import json as _json

    with get_db() as conn:
        events = conn.execute(
            "SELECT event_type as event, confidence, description FROM detected_events WHERE customer_id = ?",
            (customer_id,),
        ).fetchall()

        recommendations = conn.execute(
            """SELECT r.product_name, r.product_type, r.priority, r.message,
                      r.personalized_params, de.event_type
               FROM recommendations r
               LEFT JOIN detected_events de ON r.event_id = de.id
               WHERE r.customer_id = ?""",
            (customer_id,),
        ).fetchall()

        traces = conn.execute(
            "SELECT step_number, step_name, reasoning FROM agent_traces WHERE customer_id = ? ORDER BY step_number",
            (customer_id,),
        ).fetchall()

    events_list = [dict(e) for e in events]
    rec_list = [dict(r) for r in recommendations]
    traces_list = [dict(t) for t in traces]

    # Reconstruct agent_outputs from stored recommendations + events
    agent_outputs = []
    for rec in rec_list:
        params = {}
        try:
            params = _json.loads(rec.get("personalized_params") or "{}")
        except Exception:
            pass
        # Match event display name
        event_type = rec.get("event_type") or ""
        event_display = EVENT_TYPES.get(
            event_type, {"display": event_type.replace("_", " ").title()}
        ).get("display", event_type)
        agent_outputs.append({
            "event": event_display,
            "confidence": params.get("confidence", 0),
            "product": rec.get("product_name", "N/A"),
            "message": rec.get("message", ""),
            "reasoning": [t["reasoning"] for t in traces_list],
        })

    return {
        "events": events_list,
        "recommendations": rec_list,
        "traces": traces_list,
        "agent_outputs": agent_outputs,
    }


def chat_with_agent(customer_id: int, user_message: str) -> dict:
    """Handle chat interaction about a customer."""
    import os
    from groq import Groq
    from dotenv import load_dotenv

    customer = get_customer_info(customer_id)
    if not customer:
        return {"response": "Customer not found.", "agent_output": None}

    # Run analysis to get context
    analysis = get_customer_analysis(customer_id)

    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        try:
            client = Groq(api_key=api_key, max_retries=0)
            
            # Construct context for the LLM
            context = f"Customer Profile:\n"
            context += f"Name: {customer['name']}\n"
            context += f"Occupation: {customer['occupation']}\n"
            context += f"City: {customer['city']}\n"
            context += f"Monthly Income: ₹{customer['monthly_income']:,}\n\n"
            
            transactions = get_customer_transactions(customer_id)
            total_credits = sum(t["amount"] for t in transactions if t["type"] == "credit")
            total_debits = sum(t["amount"] for t in transactions if t["type"] == "debit")
            context += f"Financial Summary:\nTotal Income: ₹{total_credits:,.0f}\nTotal Spending: ₹{total_debits:,.0f}\n\n"
            
            if analysis.get('events'):
                context += "Detected Life Events:\n"
                for e in analysis['events']:
                    context += f"- {e['event']} (Confidence: {e['confidence']*100:.0f}%): {e['description']}\n"
                context += "\n"
                
            if analysis.get('recommendations'):
                context += "Product Recommendations:\n"
                for r in analysis['recommendations']:
                    context += f"- {r['product_name']} ({r['product_type']}) [Priority: {r['priority']}]\n"
                context += "\n"
                
            if analysis.get('traces'):
                context += "Agent Reasoning Traces:\n"
                for t in analysis['traces']:
                    context += f"- Step {t['step_number']} ({t['step_name']}): {t['reasoning']}\n"
                context += "\n"
                
            system_prompt = (
                "You are the FinLife AI Agent, an intelligent banking advisor for SBI (State Bank of India). "
                "Your role is to answer questions about the customer's financial profile, detected life events, "
                "spending patterns, and recommended products based ONLY on the provided context.\n\n"
                "Provide accurate, concise, and professional answers. If the user asks for a summary, provide a brief one. "
                "Do not make up facts outside the provided context. Do NOT use markdown headers (like ###) or formatting. Return plain text only."
            )
            
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Context:\n{context}\n\nUser Question: {user_message}"}
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            response = completion.choices[0].message.content
        except Exception as e:
            response = f"Error communicating with AI: {str(e)}"
    else:
        msg_lower = user_message.lower()

        # Generate contextual response based on the question
        if any(kw in msg_lower for kw in ["event", "detect", "what happened", "life event", "pattern"]):
            events = analysis.get("events", [])
            if events:
                event_list = "\n".join(
                    f"• **{e['event']}** (confidence: {e['confidence']*100:.0f}%) — {e['description']}"
                    for e in events
                )
                response = (
                    f"I analyzed {customer['name']}'s transaction history and detected the following life events:\n\n"
                    f"{event_list}\n\n"
                    f"These patterns were identified from spending categories, amounts, and timing of transactions."
                )
            else:
                response = f"No significant life events detected for {customer['name']} at this time."

        elif any(kw in msg_lower for kw in ["recommend", "product", "suggest", "what should", "offer"]):
            recs = analysis.get("recommendations", [])
            if recs:
                rec_list = "\n".join(
                    f"• **{r['product_name']}** ({r['product_type']}) — Priority: {r['priority']}"
                    for r in recs
                )
                response = (
                    f"Based on my analysis of {customer['name']}'s financial patterns, I recommend:\n\n"
                    f"{rec_list}\n\n"
                    f"Each recommendation is personalized based on their detected life events and financial profile."
                )
            else:
                response = f"No specific product recommendations for {customer['name']} at this time."

        elif any(kw in msg_lower for kw in ["spend", "expense", "transaction", "income", "salary"]):
            transactions = get_customer_transactions(customer_id)
            total_credits = sum(t["amount"] for t in transactions if t["type"] == "credit")
            total_debits = sum(t["amount"] for t in transactions if t["type"] == "debit")
            categories = {}
            for t in transactions:
                if t["type"] == "debit":
                    categories[t["category"]] = categories.get(t["category"], 0) + t["amount"]
            top_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5]
            cat_list = "\n".join(f"• {c}: ₹{a:,.0f}" for c, a in top_cats)
            savings_rate = ((total_credits - total_debits) / total_credits * 100) if total_credits > 0 else 0
            response = (
                f"Here's a financial summary for {customer['name']}:\n\n"
                f"💰 **Total Income**: ₹{total_credits:,.0f}\n"
                f"💸 **Total Spending**: ₹{total_debits:,.0f}\n"
                f"📊 **Savings Rate**: {savings_rate:.1f}%\n\n"
                f"**Top spending categories:**\n{cat_list}"
            )

        elif any(kw in msg_lower for kw in ["trace", "reasoning", "explain", "how", "why"]):
            traces = analysis.get("traces", [])
            trace_list = "\n".join(
                f"**Step {t['step_number']}: {t['step_name']}**\n{t['reasoning']}\n"
                for t in traces
            )
            response = (
                f"Here's the full reasoning trace for {customer['name']}'s analysis:\n\n{trace_list}"
            )

        else:
            events = analysis.get("events", [])
            recs = analysis.get("recommendations", [])
            response = (
                f"I'm the FinLife AI Agent analyzing {customer['name']}'s financial profile.\n\n"
                f"📊 **Quick Summary:**\n"
                f"• Occupation: {customer['occupation']}\n"
                f"• Monthly Income: ₹{customer['monthly_income']:,}\n"
                f"• Events Detected: {len(events)}\n"
                f"• Recommendations Ready: {len(recs)}\n\n"
                f"You can ask me about:\n"
                f"• Life events detected in their transactions\n"
                f"• Product recommendations\n"
                f"• Spending analysis\n"
                f"• AI reasoning traces"
            )

    # Build agent output from primary event
    agent_output = None
    if analysis.get("agent_outputs"):
        ao = analysis["agent_outputs"][0]
        agent_output = {
            "event": ao["event"],
            "confidence": ao["confidence"],
            "product": ao["product"],
            "message": ao["message"],
            "reasoning": ao["reasoning"],
        }

    return {"response": response, "agent_output": agent_output}
