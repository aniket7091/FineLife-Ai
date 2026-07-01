"""Transaction API endpoints."""

from fastapi import APIRouter, Query
from database import get_db

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


@router.get("/{customer_id}")
def get_transactions(customer_id: int, limit: int = Query(100, ge=1, le=500)):
    """Get transactions for a customer."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE customer_id = ? ORDER BY date DESC, id DESC LIMIT ?",
            (customer_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]


@router.get("/{customer_id}/monthly")
def get_monthly_spending(customer_id: int):
    """Get monthly spending summary."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT
                strftime('%Y-%m', date) as month,
                SUM(CASE WHEN type='credit' THEN amount ELSE 0 END) as income,
                SUM(CASE WHEN type='debit' THEN amount ELSE 0 END) as expense
            FROM transactions
            WHERE customer_id = ?
            GROUP BY month
            ORDER BY month
        """, (customer_id,)).fetchall()

    return [dict(row) for row in rows]


@router.get("/{customer_id}/categories")
def get_category_spending(customer_id: int):
    """Get category-wise spending breakdown."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT
                category,
                SUM(amount) as total,
                COUNT(*) as count
            FROM transactions
            WHERE customer_id = ? AND type = 'debit'
            GROUP BY category
            ORDER BY total DESC
        """, (customer_id,)).fetchall()

    results = [dict(row) for row in rows]
    grand_total = sum(r["total"] for r in results) or 1

    for r in results:
        r["percentage"] = round(r["total"] / grand_total * 100, 1)

    return results
