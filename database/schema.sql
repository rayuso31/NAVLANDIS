-- Navlandis Zbox Fleet Command - Database Schema
-- PostgreSQL

-- Contenedores Zbox individuales
CREATE TABLE IF NOT EXISTS zbox_containers (
    id SERIAL PRIMARY KEY,
    container_code VARCHAR(20) UNIQUE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'folded'
        CHECK (status IN ('deployed_loaded', 'deployed_empty', 'folded', 'in_pack')),
    current_location_lat DECIMAL(10, 8),
    current_location_lng DECIMAL(11, 8),
    current_port VARCHAR(100),
    client_name VARCHAR(100),
    last_updated TIMESTAMP DEFAULT NOW()
);

-- Rutas marítimas
CREATE TABLE IF NOT EXISTS routes (
    id SERIAL PRIMARY KEY,
    route_name VARCHAR(100) NOT NULL,
    origin_port VARCHAR(100) NOT NULL,
    destination_port VARCHAR(100) NOT NULL,
    origin_lat DECIMAL(10, 8),
    origin_lng DECIMAL(11, 8),
    destination_lat DECIMAL(10, 8),
    destination_lng DECIMAL(11, 8),
    distance_km INTEGER,
    standard_container_cost DECIMAL(10, 2),
    zbox_cost DECIMAL(10, 2),
    savings DECIMAL(10, 2),
    co2_saved DECIMAL(10, 2),
    is_active BOOLEAN DEFAULT TRUE
);

-- Histórico de viajes
CREATE TABLE IF NOT EXISTS trips (
    id SERIAL PRIMARY KEY,
    container_id INTEGER REFERENCES zbox_containers(id),
    route_id INTEGER REFERENCES routes(id),
    client_name VARCHAR(100),
    departure_date DATE,
    arrival_date DATE,
    status VARCHAR(20) DEFAULT 'scheduled'
        CHECK (status IN ('completed', 'in_transit', 'scheduled')),
    cargo_weight INTEGER,
    savings_trip DECIMAL(10, 2),
    co2_trip DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Facturación mensual
CREATE TABLE IF NOT EXISTS billing (
    id SERIAL PRIMARY KEY,
    client_name VARCHAR(100),
    billing_month DATE,
    total_trips INTEGER,
    total_savings DECIMAL(10, 2),
    navlandis_revenue DECIMAL(10, 2),
    status VARCHAR(20) DEFAULT 'pending'
        CHECK (status IN ('pending', 'approved', 'paid')),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Índices para performance
CREATE INDEX IF NOT EXISTS idx_trips_container ON trips(container_id);
CREATE INDEX IF NOT EXISTS idx_trips_route ON trips(route_id);
CREATE INDEX IF NOT EXISTS idx_trips_client ON trips(client_name);
CREATE INDEX IF NOT EXISTS idx_trips_status ON trips(status);
CREATE INDEX IF NOT EXISTS idx_trips_departure ON trips(departure_date);
CREATE INDEX IF NOT EXISTS idx_billing_client ON billing(client_name);
CREATE INDEX IF NOT EXISTS idx_billing_month ON billing(billing_month);
CREATE INDEX IF NOT EXISTS idx_containers_status ON zbox_containers(status);
