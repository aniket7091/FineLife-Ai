"""Event Detection API endpoints."""

from fastapi import APIRouter
from database import get_db
from engine.event_detector import detect_and_store_events
from engine.agent import run_agent_analysis

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("")
def list_all_events():
    """List all detected events across all customers."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT de.*, c.name as customer_name
            FROM detected_events de
            JOIN customers c ON de.customer_id = c.id
            ORDER BY de.confidence DESC, de.created_at DESC
        """).fetchall()
    return [dict(row) for row in rows]


@router.get("/customer/{customer_id}")
def get_customer_events(customer_id: int):
    """Get detected events for a specific customer."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT de.*, c.name as customer_name
            FROM detected_events de
            JOIN customers c ON de.customer_id = c.id
            WHERE de.customer_id = ?
            ORDER BY de.confidence DESC
        """, (customer_id,)).fetchall()
    return [dict(row) for row in rows]


@router.post("/detect/{customer_id}")
def detect_events(customer_id: int):
    """Run event detection for a customer."""
    events = detect_and_store_events(customer_id)
    return {
        "customer_id": customer_id,
        "events_detected": len(events),
        "events": events,
    }


@router.post("/detect-all")
def detect_all_events():
    """Run event detection and AI analysis for ALL customers."""
    with get_db() as conn:
        customers = conn.execute("SELECT id FROM customers").fetchall()

    all_events = []
    for c in customers:
        try:
            run_agent_analysis(c["id"])
        except Exception as exc:
            print(f"detect-all: error for customer {c['id']}: {exc}")

    with get_db() as conn:
        rows = conn.execute("""
            SELECT de.*, c.name as customer_name
            FROM detected_events de
            JOIN customers c ON de.customer_id = c.id
        """).fetchall()

    all_events = [dict(row) for row in rows]

    return {
        "customers_processed": len(customers),
        "total_events_detected": len(all_events),
        "events": all_events,
    }
