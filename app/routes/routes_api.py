"""Routes endpoints (maritime routes, not API routes)."""
from fastapi import APIRouter, HTTPException
from typing import List
from app.database import get_db
from app.models import RouteOut, RouteTripOut

router = APIRouter()


@router.get("/routes", response_model=List[RouteOut])
def list_routes():
    """All active maritime routes with aggregated metrics."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT
                        r.id,
                        r.route_name,
                        r.origin_port,
                        r.destination_port,
                        r.distance_km,
                        COALESCE(COUNT(DISTINCT c.id), 0) AS active_containers,
                        COALESCE(COUNT(t.id), 0) AS total_trips,
                        COALESCE(SUM(t.savings_trip), 0) AS total_savings,
                        CASE WHEN COUNT(t.id) > 0
                             THEN SUM(t.savings_trip) / COUNT(t.id)
                             ELSE 0 END AS avg_savings_per_trip,
                        COALESCE(SUM(t.co2_trip), 0) AS co2_saved
                   FROM routes r
                   LEFT JOIN trips t ON t.route_id = r.id AND t.status = 'completed'
                   LEFT JOIN zbox_containers c ON c.id = t.container_id
                        AND c.status IN ('deployed_loaded', 'deployed_empty')
                   WHERE r.is_active = TRUE
                   GROUP BY r.id
                   ORDER BY total_savings DESC"""
            )
            rows = cur.fetchall()
        return [
            RouteOut(
                id=r["id"],
                route_name=r["route_name"],
                origin=r["origin_port"],
                destination=r["destination_port"],
                distance_km=r["distance_km"] or 0,
                active_containers=r["active_containers"],
                total_trips=r["total_trips"],
                total_savings=round(float(r["total_savings"]), 2),
                avg_savings_per_trip=round(float(r["avg_savings_per_trip"]), 2),
                co2_saved=round(float(r["co2_saved"]), 2),
            )
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/routes/{route_id}/trips", response_model=List[RouteTripOut])
def route_trips(route_id: int):
    """Trips for a specific route."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT t.id, c.container_code, t.client_name,
                          t.departure_date, t.arrival_date, t.status,
                          t.savings_trip
                   FROM trips t
                   JOIN zbox_containers c ON c.id = t.container_id
                   WHERE t.route_id = %s
                   ORDER BY t.departure_date DESC
                   LIMIT 100""",
                (route_id,),
            )
            rows = cur.fetchall()
        return [
            RouteTripOut(
                id=r["id"],
                container_code=r["container_code"],
                client=r["client_name"],
                departure_date=r["departure_date"],
                arrival_date=r["arrival_date"],
                status=r["status"],
                savings=float(r["savings_trip"]),
            )
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
