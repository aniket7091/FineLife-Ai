"""Recommendation API endpoints."""

from fastapi import APIRouter
from database import get_db
import json

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.get("")
def list_all_recommendations():
    """List all recommendations across customers."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT r.*, c.name as customer_name,
                   de.event_type, de.confidence
            FROM recommendations r
            JOIN customers c ON r.customer_id = c.id
            LEFT JOIN detected_events de ON r.event_id = de.id
            ORDER BY r.priority DESC, r.created_at DESC
        """).fetchall()

    results = []
    for row in rows:
        d = dict(row)
        if d.get("personalized_params"):
            d["personalized_params"] = json.loads(d["personalized_params"])
        results.append(d)

    return results


@router.get("/customer/{customer_id}")
def get_customer_recommendations(customer_id: int):
    """Get recommendations for a specific customer."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT r.*, c.name as customer_name,
                   de.event_type, de.confidence
            FROM recommendations r
            JOIN customers c ON r.customer_id = c.id
            LEFT JOIN detected_events de ON r.event_id = de.id
            WHERE r.customer_id = ?
            ORDER BY r.priority DESC
        """, (customer_id,)).fetchall()

    results = []
    for row in rows:
        d = dict(row)
        if d.get("personalized_params"):
            d["personalized_params"] = json.loads(d["personalized_params"])
        results.append(d)

    return results
