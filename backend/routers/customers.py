"""Customer API endpoints."""

from fastapi import APIRouter, HTTPException
from database import get_db
from models.schemas import CustomerResponse, CustomerSummary
import json

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.get("")
def list_customers():
    """List all customers with summary stats."""
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM customers ORDER BY id").fetchall()

    customers = []
    for row in rows:
        c = dict(row)
        with get_db() as conn:
            # Get transaction stats
            stats = conn.execute("""
                SELECT
                    COUNT(*) as total_transactions,
                    COALESCE(SUM(CASE WHEN type='credit' THEN amount ELSE 0 END), 0) as total_credits,
                    COALESCE(SUM(CASE WHEN type='debit' THEN amount ELSE 0 END), 0) as total_debits
                FROM transactions WHERE customer_id = ?
            """, (c["id"],)).fetchone()

            # Get balance
            balance_row = conn.execute(
                "SELECT balance_after FROM transactions WHERE customer_id = ? ORDER BY date DESC, id DESC LIMIT 1",
                (c["id"],),
            ).fetchone()

            # Get events count
            events_count = conn.execute(
                "SELECT COUNT(*) FROM detected_events WHERE customer_id = ?",
                (c["id"],),
            ).fetchone()[0]

            # Get recommendations count
            recs_count = conn.execute(
                "SELECT COUNT(*) FROM recommendations WHERE customer_id = ?",
                (c["id"],),
            ).fetchone()[0]

        c["total_transactions"] = stats["total_transactions"]
        c["total_credits"] = round(stats["total_credits"], 2)
        c["total_debits"] = round(stats["total_debits"], 2)
        c["current_balance"] = round(balance_row["balance_after"], 2) if balance_row else 0
        c["events_detected"] = events_count
        c["recommendations_count"] = recs_count
        customers.append(c)

    return customers


@router.get("/{customer_id}")
def get_customer(customer_id: int):
    """Get detailed customer profile."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Customer not found")

    c = dict(row)

    with get_db() as conn:
        stats = conn.execute("""
            SELECT
                COUNT(*) as total_transactions,
                COALESCE(SUM(CASE WHEN type='credit' THEN amount ELSE 0 END), 0) as total_credits,
                COALESCE(SUM(CASE WHEN type='debit' THEN amount ELSE 0 END), 0) as total_debits
            FROM transactions WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        balance_row = conn.execute(
            "SELECT balance_after FROM transactions WHERE customer_id = ? ORDER BY date DESC, id DESC LIMIT 1",
            (customer_id,),
        ).fetchone()

        events_count = conn.execute(
            "SELECT COUNT(*) FROM detected_events WHERE customer_id = ?",
            (customer_id,),
        ).fetchone()[0]

        recs_count = conn.execute(
            "SELECT COUNT(*) FROM recommendations WHERE customer_id = ?",
            (customer_id,),
        ).fetchone()[0]

    c["total_transactions"] = stats["total_transactions"]
    c["total_credits"] = round(stats["total_credits"], 2)
    c["total_debits"] = round(stats["total_debits"], 2)
    c["current_balance"] = round(balance_row["balance_after"], 2) if balance_row else 0
    c["events_detected"] = events_count
    c["recommendations_count"] = recs_count

    return c
