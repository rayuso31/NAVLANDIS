"""
Navlandis Zbox Fleet Command - Seed Data Generator
Generates realistic fake data for the demo.
Idempotent: safe to run multiple times.
"""
import os
import sys
import random
from datetime import datetime, timedelta, date
import psycopg2
from psycopg2.extras import execute_values

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/navlandis_demo"
)

random.seed(42)  # Reproducible

# ---------------------------------------------------------------------------
# REFERENCE DATA
# ---------------------------------------------------------------------------
PORTS = [
    {"name": "Valencia", "country": "Spain", "lat": 39.4699, "lng": -0.3763},
    {"name": "Barcelona", "country": "Spain", "lat": 41.3851, "lng": 2.1734},
    {"name": "Tanger Med", "country": "Morocco", "lat": 35.8789, "lng": -5.8034},
    {"name": "Genova", "country": "Italy", "lat": 44.4056, "lng": 8.9463},
    {"name": "Marsella", "country": "France", "lat": 43.2965, "lng": 5.3698},
    {"name": "Bata", "country": "Eq. Guinea", "lat": 1.8547, "lng": 9.7677},
    {"name": "Algeciras", "country": "Spain", "lat": 36.1408, "lng": -5.4553},
    {"name": "Rotterdam", "country": "Netherlands", "lat": 51.9225, "lng": 4.4792},
    {"name": "Hamburg", "country": "Germany", "lat": 53.5511, "lng": 9.9937},
    {"name": "Piraeus", "country": "Greece", "lat": 37.9483, "lng": 23.6408},
]

PORT_MAP = {p["name"]: p for p in PORTS}

ROUTES_DEF = [
    ("Valencia", "Tanger Med", 850, 4200, 2800, 1400, 2.8),
    ("Barcelona", "Genova", 550, 3200, 2100, 1100, 1.5),
    ("Valencia", "Bata", 4800, 18500, 12200, 6300, 14.5),
    ("Rotterdam", "Hamburg", 480, 2800, 1900, 900, 0.9),
    ("Algeciras", "Tanger Med", 30, 1200, 600, 600, 0.5),
    ("Barcelona", "Marsella", 520, 3000, 2000, 1000, 1.2),
    ("Valencia", "Piraeus", 2200, 9800, 6500, 3300, 6.2),
    ("Hamburg", "Rotterdam", 480, 2800, 1900, 900, 0.9),
    ("Genova", "Barcelona", 550, 3200, 2100, 1100, 1.5),
    ("Marsella", "Tanger Med", 1100, 5200, 3400, 1800, 3.5),
]

CLIENTS = [
    ("Maersk", 0.30),
    ("MSC", 0.25),
    ("CMA CGM", 0.20),
    ("Hapag-Lloyd", 0.15),
    ("ONE", 0.10),
]

STATUS_WEIGHTS = {
    "deployed_loaded": 0.45,
    "deployed_empty": 0.20,
    "folded": 0.25,
    "in_pack": 0.10,
}

NUM_CONTAINERS = 100
NUM_TRIPS = 500
MONTHS_BACK = 6   # 6 months of history


def get_port(name):
    return PORT_MAP[name]


def random_offset(lat, lng, km=50):
    """Add small random offset (up to km) to coordinates."""
    deg = km / 111.0
    return (
        lat + random.uniform(-deg, deg),
        lng + random.uniform(-deg, deg),
    )


def pick_client():
    r = random.random()
    cumul = 0
    for name, weight in CLIENTS:
        cumul += weight
        if r <= cumul:
            return name
    return CLIENTS[-1][0]


def pick_status():
    r = random.random()
    cumul = 0
    for status, weight in STATUS_WEIGHTS.items():
        cumul += weight
        if r <= cumul:
            return status
    return "folded"


# ---------------------------------------------------------------------------
# GENERATORS
# ---------------------------------------------------------------------------
def generate_containers():
    containers = []
    for i in range(1, NUM_CONTAINERS + 1):
        code = f"ZBXU-{i:06d}"
        status = pick_status()
        client = pick_client()
        port = random.choice(PORTS)
        lat, lng = random_offset(port["lat"], port["lng"])
        containers.append((code, status, lat, lng, port["name"], client))
    return containers


def generate_routes():
    routes = []
    for origin, dest, dist, std_cost, zbox_cost, savings, co2 in ROUTES_DEF:
        o = get_port(origin)
        d = get_port(dest)
        routes.append((
            f"{origin} - {dest}",
            origin, dest,
            o["lat"], o["lng"],
            d["lat"], d["lng"],
            dist, std_cost, zbox_cost, savings, co2,
            True,
        ))
    return routes


def generate_trips(container_ids, route_data):
    """Generate NUM_TRIPS trips over the last MONTHS_BACK months."""
    today = date(2026, 2, 11)
    start_date = today - timedelta(days=MONTHS_BACK * 30)
    trips = []

    for _ in range(NUM_TRIPS):
        container_id = random.choice(container_ids)
        route = random.choice(route_data)
        route_id, distance, savings_base, co2_base = (
            route["id"], route["distance_km"], route["savings"], route["co2_saved"]
        )

        # Random departure within range
        days_offset = random.randint(0, MONTHS_BACK * 30 - 1)
        dep = start_date + timedelta(days=days_offset)

        # Duration based on distance (rough: 20 km/h average maritime)
        duration_days = max(1, int(distance / (20 * 24)) + random.randint(0, 2))
        arr = dep + timedelta(days=duration_days)

        # Status
        if arr < today:
            status = "completed"
        elif dep <= today <= arr:
            status = "in_transit"
        else:
            status = "scheduled"

        client = pick_client()
        cargo = random.randint(15000, 24000)

        # Add ±20% variance to savings & co2
        variance = random.uniform(0.8, 1.2)
        trip_savings = round(savings_base * variance, 2)
        trip_co2 = round(co2_base * variance, 2)

        trips.append((
            container_id, route_id, client,
            dep, arr, status, cargo, trip_savings, trip_co2,
        ))

    return trips


def generate_billing(trips_data):
    """Aggregate trips into monthly billing per client."""
    # Group completed trips by (client, month)
    buckets = {}
    for t in trips_data:
        client = t[2]
        dep = t[3]
        status = t[5]
        savings = t[7]
        if status != "completed":
            continue
        month_key = date(dep.year, dep.month, 1)
        key = (client, month_key)
        if key not in buckets:
            buckets[key] = {"trips": 0, "savings": 0.0}
        buckets[key]["trips"] += 1
        buckets[key]["savings"] += savings

    billing = []
    for (client, month), data in sorted(buckets.items()):
        revenue = round(data["savings"] * 0.30, 2)  # 30% del ahorro
        # Older months: paid, recent: pending/approved
        today = date(2026, 2, 11)
        if month < date(today.year, today.month, 1) - timedelta(days=60):
            b_status = "paid"
        elif month < date(today.year, today.month, 1):
            b_status = "approved"
        else:
            b_status = "pending"
        billing.append((
            client, month, data["trips"],
            round(data["savings"], 2), revenue, b_status,
        ))

    return billing


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    print("🚀 Navlandis Seed Data Generator")
    print(f"   Database: {DATABASE_URL[:50]}...")

    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = True
    cur = conn.cursor()

    # Run schema
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    if os.path.exists(schema_path):
        print("📋 Running schema.sql...")
        with open(schema_path, "r") as f:
            cur.execute(f.read())

    # Check if data is complete (containers + trips)
    cur.execute("SELECT COUNT(*) FROM zbox_containers")
    container_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM trips")
    trip_count = cur.fetchone()[0]

    if container_count > 0 and trip_count > 0:
        print(f"⚡ Database already has {container_count} containers and {trip_count} trips. Skipping seed.")
        cur.close()
        conn.close()
        return

    # Clear incomplete data for clean re-seed
    if container_count > 0 and trip_count == 0:
        print("⚠️  Incomplete seed detected. Clearing and re-seeding...")
        cur.execute("DELETE FROM billing")
        cur.execute("DELETE FROM trips")
        cur.execute("DELETE FROM routes")
        cur.execute("DELETE FROM zbox_containers")

    # 1. Containers
    print(f"📦 Generating {NUM_CONTAINERS} containers...")
    containers = generate_containers()
    execute_values(
        cur,
        """INSERT INTO zbox_containers
           (container_code, status, current_location_lat, current_location_lng,
            current_port, client_name)
           VALUES %s""",
        containers,
    )

    # 2. Routes
    print(f"🗺️  Generating {len(ROUTES_DEF)} routes...")
    routes = generate_routes()
    execute_values(
        cur,
        """INSERT INTO routes
           (route_name, origin_port, destination_port,
            origin_lat, origin_lng, destination_lat, destination_lng,
            distance_km, standard_container_cost, zbox_cost, savings, co2_saved,
            is_active)
           VALUES %s""",
        routes,
    )

    # Get inserted route ids + data for trip generation
    cur.execute("SELECT id, distance_km, savings, co2_saved FROM routes")
    route_data = [
        {"id": r[0], "distance_km": int(r[1]), "savings": float(r[2]), "co2_saved": float(r[3])}
        for r in cur.fetchall()
    ]

    # Get container ids
    cur.execute("SELECT id FROM zbox_containers")
    container_ids = [r[0] for r in cur.fetchall()]

    # 3. Trips
    print(f"🚢 Generating {NUM_TRIPS} trips...")
    trips = generate_trips(container_ids, route_data)
    execute_values(
        cur,
        """INSERT INTO trips
           (container_id, route_id, client_name,
            departure_date, arrival_date, status, cargo_weight,
            savings_trip, co2_trip)
           VALUES %s""",
        trips,
    )

    # 4. Billing
    print("💰 Generating billing records...")
    billing = generate_billing(trips)
    execute_values(
        cur,
        """INSERT INTO billing
           (client_name, billing_month, total_trips,
            total_savings, navlandis_revenue, status)
           VALUES %s""",
        billing,
    )

    print(f"✅ Seed complete!")
    print(f"   📦 Containers: {NUM_CONTAINERS}")
    print(f"   🗺️  Routes: {len(ROUTES_DEF)}")
    print(f"   🚢 Trips: {NUM_TRIPS}")
    print(f"   💰 Billing: {len(billing)} records")

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
