"""Billing / revenue endpoints."""
from fastapi import APIRouter, HTTPException
from typing import List
from app.database import get_db
from app.models import MonthlyBillingOut

router = APIRouter()


@router.get("/billing/monthly", response_model=List[MonthlyBillingOut])
def monthly_billing():
    """Monthly billing summary for the last 6 months."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT
                        TO_CHAR(billing_month, 'YYYY-MM') AS month,
                        COALESCE(SUM(total_savings), 0) AS total_savings,
                        COALESCE(SUM(navlandis_revenue), 0) AS navlandis_revenue,
                        COALESCE(SUM(total_trips), 0) AS trips,
                        COUNT(DISTINCT client_name) AS clients_active
                   FROM billing
                   GROUP BY billing_month
                   ORDER BY billing_month DESC
                   LIMIT 6"""
            )
            rows = cur.fetchall()
        return [
            MonthlyBillingOut(
                month=r["month"],
                total_savings=round(float(r["total_savings"]), 2),
                navlandis_revenue=round(float(r["navlandis_revenue"]), 2),
                trips=r["trips"],
                clients_active=r["clients_active"],
            )
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
