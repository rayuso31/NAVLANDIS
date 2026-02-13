"""Containers endpoints."""
from fastapi import APIRouter, HTTPException
from typing import List
from app.database import get_db
from app.models import ContainerOut, ContainerStats

router = APIRouter()


@router.get("/containers", response_model=List[ContainerOut])
def list_containers():
    """All containers for the fleet map."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT container_code, status,
                          current_location_lat, current_location_lng,
                          current_port, client_name, last_updated
                   FROM zbox_containers
                   ORDER BY container_code"""
            )
            rows = cur.fetchall()
        return [
            ContainerOut(
                code=r["container_code"],
                status=r["status"],
                lat=float(r["current_location_lat"]),
                lng=float(r["current_location_lng"]),
                port=r["current_port"],
                client=r["client_name"],
                last_updated=r["last_updated"],
            )
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/containers/stats", response_model=ContainerStats)
def container_stats():
    """Distribution of containers by status."""
    try:
        with get_db() as cur:
            cur.execute(
                """SELECT status, COUNT(*) as cnt
                   FROM zbox_containers
                   GROUP BY status"""
            )
            rows = cur.fetchall()
        counts = {r["status"]: r["cnt"] for r in rows}
        return ContainerStats(
            deployed_loaded=counts.get("deployed_loaded", 0),
            deployed_empty=counts.get("deployed_empty", 0),
            folded=counts.get("folded", 0),
            in_pack=counts.get("in_pack", 0),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
