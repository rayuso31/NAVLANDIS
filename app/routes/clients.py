"""Clients endpoints."""
from fastapi import APIRouter, HTTPException
from typing import List
from app.database import get_db
from app.models import ClientOut, ClientDetailOut, ClientRouteDetail, MonthlyEvolution

router = APIRouter()


@router.get("/clients", response_model=List[ClientOut])
def list_clients():
    """All clients (shipping lines) with aggregated metrics."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT
                        t.client_name AS name,
                        COUNT(DISTINCT t.container_id) AS total_containers_used,
                        COUNT(t.id) AS total_trips,
                        COALESCE(SUM(t.savings_trip), 0) AS total_savings,
                        COALESCE(SUM(t.co2_trip), 0) AS co2_saved
                   FROM trips t
                   WHERE t.status = 'completed'
                   GROUP BY t.client_name
                   ORDER BY total_savings DESC"""
            )
            rows = cur.fetchall()

        results = []
        for r in rows:
            total_savings = float(r["total_savings"])
            # MRR = 30% of average monthly savings
            # (total savings / 6 months * 0.30)
            mrr = round(total_savings / 6 * 0.30, 2)
            results.append(
                ClientOut(
                    name=r["name"],
                    total_containers_used=r["total_containers_used"],
                    total_trips=r["total_trips"],
                    total_savings=round(total_savings, 2),
                    co2_saved=round(float(r["co2_saved"]), 2),
                    mrr=mrr,
                )
            )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/clients/{client_name}/stats", response_model=ClientDetailOut)
def client_detail(client_name: str):
    """Detailed stats for a specific client."""
    try:
        with get_db() as cur:
            # Totals
            cur.execute(
                """SELECT
                        COALESCE(SUM(savings_trip), 0) AS total_savings,
                        COALESCE(SUM(co2_trip), 0) AS co2_saved,
                        COUNT(*) AS total_trips
                   FROM trips
                   WHERE client_name = %s AND status = 'completed'""",
                (client_name,),
            )
            totals = cur.fetchone()

            if totals["total_trips"] == 0:
                raise HTTPException(status_code=404, detail=f"Client '{client_name}' not found")

            # Routes breakdown
            cur.execute(
                """SELECT r.route_name,
                          COUNT(t.id) AS trips,
                          COALESCE(SUM(t.savings_trip), 0) AS savings
                   FROM trips t
                   JOIN routes r ON r.id = t.route_id
                   WHERE t.client_name = %s AND t.status = 'completed'
                   GROUP BY r.route_name
                   ORDER BY savings DESC""",
                (client_name,),
            )
            route_rows = cur.fetchall()

            # Monthly evolution
            cur.execute(
                """SELECT TO_CHAR(departure_date, 'YYYY-MM') AS month,
                          COALESCE(SUM(savings_trip), 0) AS savings,
                          COUNT(*) AS trips
                   FROM trips
                   WHERE client_name = %s AND status = 'completed'
                   GROUP BY month
                   ORDER BY month""",
                (client_name,),
            )
            monthly_rows = cur.fetchall()

        return ClientDetailOut(
            client_name=client_name,
            total_savings=round(float(totals["total_savings"]), 2),
            co2_saved=round(float(totals["co2_saved"]), 2),
            total_trips=totals["total_trips"],
            active_routes=[
                ClientRouteDetail(
                    route_name=r["route_name"],
                    trips=r["trips"],
                    savings=round(float(r["savings"]), 2),
                )
                for r in route_rows
            ],
            monthly_evolution=[
                MonthlyEvolution(
                    month=r["month"],
                    savings=round(float(r["savings"]), 2),
                    trips=r["trips"],
                )
                for r in monthly_rows
            ],
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
