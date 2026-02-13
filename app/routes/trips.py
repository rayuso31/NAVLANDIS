"""Recent trips endpoint (live feed)."""
from fastapi import APIRouter, HTTPException
from typing import List
from app.database import get_db
from app.models import RecentTripOut

router = APIRouter()


@router.get("/trips/recent", response_model=List[RecentTripOut])
def recent_trips():
    """Last 20 trips for the live activity feed."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT t.id,
                          t.created_at,
                          t.status,
                          c.container_code,
                          r.route_name,
                          r.origin_port,
                          r.destination_port,
                          t.client_name
                   FROM trips t
                   JOIN zbox_containers c ON c.id = t.container_id
                   JOIN routes r ON r.id = t.route_id
                   ORDER BY t.departure_date DESC, t.id DESC
                   LIMIT 20"""
            )
            rows = cur.fetchall()

        results = []
        for r in rows:
            # Map trip status to event type
            if r["status"] == "in_transit":
                event = "departed"
                port = r["origin_port"]
            elif r["status"] == "completed":
                event = "arrived"
                port = r["destination_port"]
            else:
                event = "scheduled"
                port = r["origin_port"]

            results.append(
                RecentTripOut(
                    id=r["id"],
                    timestamp=r["created_at"],
                    event=event,
                    container_code=r["container_code"],
                    route=r["route_name"],
                    port=port,
                    client=r["client_name"],
                )
            )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
