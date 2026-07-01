"""Agent and Chat API endpoints."""

from fastapi import APIRouter
from database import get_db
from engine.agent import run_agent_analysis, chat_with_agent
from models.schemas import ChatRequest, AgentRunRequest

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.get("/analyze/{customer_id}")
def analyze_customer(customer_id: int):
    """Run full agent analysis for a customer."""
    result = run_agent_analysis(customer_id)
    return result


@router.post("/run")
def run_agent(request: AgentRunRequest):
    """Run the full FinLife Agent pipeline for a customer.

    Accepts: {"customer_id": int}
    Returns: detected event, confidence, recommended product, proactive message,
             4-step reasoning trace.
    """
    result = run_agent_analysis(request.customer_id)
    return result


@router.get("/trace/{customer_id}")
def get_agent_trace(customer_id: int):
    """Get agent reasoning traces for a customer."""
    with get_db() as conn:
        customer = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
        rows = conn.execute(
            "SELECT * FROM agent_traces WHERE customer_id = ? ORDER BY step_number",
            (customer_id,),
        ).fetchall()

    if not rows:
        # Run analysis first if no traces exist
        result = run_agent_analysis(customer_id)
        return {
            "customer_id": customer_id,
            "customer_name": result["customer"]["name"] if result.get("customer") else "Unknown",
            "steps": result.get("traces", []),
            "total_duration_ms": result.get("total_duration_ms", 0),
        }

    traces = [dict(row) for row in rows]
    total_duration = sum(t.get("duration_ms", 0) for t in traces)

    return {
        "customer_id": customer_id,
        "customer_name": dict(customer)["name"] if customer else "Unknown",
        "steps": traces,
        "total_duration_ms": total_duration,
    }


@router.post("/chat")
def chat(request: ChatRequest):
    """Chat with the AI agent about a customer."""
    result = chat_with_agent(request.customer_id, request.message)
    return result


@router.get("/dashboard/kpis")
def get_dashboard_kpis():
    """Get aggregated KPI data for the dashboard."""
    with get_db() as conn:
        total_customers = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        events_detected = conn.execute("SELECT COUNT(*) FROM detected_events").fetchone()[0]
        recommendations_sent = conn.execute("SELECT COUNT(*) FROM recommendations").fetchone()[0]
        total_txns = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]

    engagement_rate = round((recommendations_sent / max(total_customers, 1)) * 100, 1)

    return {
        "total_customers": total_customers,
        "events_detected": events_detected,
        "recommendations_sent": recommendations_sent,
        "engagement_rate": min(engagement_rate, 100),
        "total_transactions": total_txns,
    }
