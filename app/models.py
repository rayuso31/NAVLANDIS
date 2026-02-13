"""
Pydantic response models for the Navlandis API.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


# --- Global Stats ---
class GlobalStats(BaseModel):
    total_savings: float
    co2_saved: float
    active_containers: int
    total_trips: int
    current_mrr: float
    total_containers: int


# --- Containers ---
class ContainerOut(BaseModel):
    code: str
    status: str
    lat: float
    lng: float
    port: str
    client: Optional[str] = None
    last_updated: Optional[datetime] = None


class ContainerStats(BaseModel):
    deployed_loaded: int
    deployed_empty: int
    folded: int
    in_pack: int


# --- Routes ---
class RouteOut(BaseModel):
    id: int
    route_name: str
    origin: str
    destination: str
    distance_km: int
    active_containers: int
    total_trips: int
    total_savings: float
    avg_savings_per_trip: float
    co2_saved: float


class RouteTripOut(BaseModel):
    id: int
    container_code: str
    client: str
    departure_date: date
    arrival_date: Optional[date] = None
    status: str
    savings: float


# --- Clients ---
class ClientOut(BaseModel):
    name: str
    total_containers_used: int
    total_trips: int
    total_savings: float
    co2_saved: float
    mrr: float


class ClientRouteDetail(BaseModel):
    route_name: str
    trips: int
    savings: float


class MonthlyEvolution(BaseModel):
    month: str
    savings: float
    trips: int


class ClientDetailOut(BaseModel):
    client_name: str
    total_savings: float
    co2_saved: float
    total_trips: int
    active_routes: List[ClientRouteDetail]
    monthly_evolution: List[MonthlyEvolution]


# --- Trips ---
class RecentTripOut(BaseModel):
    id: int
    timestamp: Optional[datetime] = None
    event: str
    container_code: str
    route: str
    port: str
    client: str


# --- Billing ---
class MonthlyBillingOut(BaseModel):
    month: str
    total_savings: float
    navlandis_revenue: float
    trips: int
    clients_active: int
