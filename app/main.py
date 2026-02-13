"""
Navlandis Zbox Fleet Command — FastAPI Application
Main entry point: mounts all routers and configures CORS.
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import stats, containers, routes_api, clients, trips, billing

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Navlandis Zbox Fleet Command API",
    description="Backend API for Zbox container fleet tracking, ROI analytics, and billing.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# CORS — allow the React frontend (Vite) and any Railway-deployed frontend
# ---------------------------------------------------------------------------
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        FRONTEND_URL,
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:4173",
        # Allow any Railway subdomain
        "https://*.up.railway.app",
    ],
    allow_origin_regex=r"https://.*\.up\.railway\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(stats.router, prefix="/api", tags=["Stats"])
app.include_router(containers.router, prefix="/api", tags=["Containers"])
app.include_router(routes_api.router, prefix="/api", tags=["Routes"])
app.include_router(clients.router, prefix="/api", tags=["Clients"])
app.include_router(trips.router, prefix="/api", tags=["Trips"])
app.include_router(billing.router, prefix="/api", tags=["Billing"])


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "online",
        "service": "Navlandis Zbox Fleet Command API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
