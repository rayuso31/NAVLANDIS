"""Global stats endpoint."""
from fastapi import APIRouter, HTTPException
from app.database import get_db
from app.models import GlobalStats

router = APIRouter()


@router.get("/stats/global", response_model=GlobalStats)
def get_global_stats():
    """Dashboard top‑level KPIs."""
    try:
        with get_db() as cur:
            # Total savings from completed trips
            cur.execute(
                "SELECT COALESCE(SUM(savings_trip), 0) FROM trips WHERE status = 'completed'"
            )
            total_savings = float(cur.fetchone()["coalesce"])

            # CO2 saved
            cur.execute(
                "SELECT COALESCE(SUM(co2_trip), 0) FROM trips WHERE status = 'completed'"
            )
            co2_saved = float(cur.fetchone()["coalesce"])

            # Active containers (deployed_loaded + deployed_empty)
            cur.execute(
                "SELECT COUNT(*) FROM zbox_containers WHERE status IN ('deployed_loaded', 'deployed_empty')"
            )
            active_containers = cur.fetchone()["count"]

            # Total completed trips
            cur.execute("SELECT COUNT(*) FROM trips WHERE status = 'completed'")
            total_trips = cur.fetchone()["count"]

            # Current MRR (latest month revenue)
            cur.execute(
                """SELECT COALESCE(SUM(navlandis_revenue), 0)
                   FROM billing
                   WHERE billing_month = (SELECT MAX(billing_month) FROM billing)"""
            )
            current_mrr = float(cur.fetchone()["coalesce"])

            # Total containers
            cur.execute("SELECT COUNT(*) FROM zbox_containers")
            total_containers = cur.fetchone()["count"]

        return GlobalStats(
            total_savings=round(total_savings, 2),
            co2_saved=round(co2_saved, 2),
            active_containers=active_containers,
            total_trips=total_trips,
            current_mrr=round(current_mrr, 2),
            total_containers=total_containers,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
