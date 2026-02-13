# 🚀 Navlandis Zbox Fleet Command — Backend API

Backend API para el dashboard de tracking de contenedores Zbox de Navlandis.

## Stack
- **Python 3.10+** + **FastAPI**
- **PostgreSQL** (auto-provisioned by Railway)
- Deployed on **Railway**

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/stats/global` | Dashboard KPIs (savings, CO2, MRR) |
| `GET` | `/api/containers` | All containers for fleet map |
| `GET` | `/api/containers/stats` | Container status distribution |
| `GET` | `/api/routes` | Active maritime routes with metrics |
| `GET` | `/api/routes/{id}/trips` | Trips for a specific route |
| `GET` | `/api/clients` | All clients with aggregated metrics |
| `GET` | `/api/clients/{name}/stats` | Detailed client stats + monthly evolution |
| `GET` | `/api/trips/recent` | Last 20 trips (live feed) |
| `GET` | `/api/billing/monthly` | Monthly billing summary |
| `GET` | `/docs` | Swagger UI (interactive API docs) |
| `GET` | `/health` | Health check |

## Deploy on Railway

1. Push this repo to GitHub
2. Create new project on [Railway](https://railway.app)
3. Add **PostgreSQL** plugin (1 click)
4. Connect GitHub repo → auto-deploy
5. Railway auto-injects `DATABASE_URL`
6. On first deploy, seed data runs automatically

## Environment Variables

| Variable | Description | Auto? |
|----------|-------------|-------|
| `DATABASE_URL` | PostgreSQL connection string | ✅ Railway injects |
| `PORT` | Server port | ✅ Railway injects |
| `FRONTEND_URL` | Frontend URL for CORS | Set manually |

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set database URL
export DATABASE_URL=postgresql://user:pass@localhost:5432/navlandis_demo

# Seed database
python database/seed_data.py

# Run API
uvicorn app.main:app --reload --port 8000
```

## Data Volume
- 📦 100 Zbox containers
- 🗺️ 10 maritime routes
- 🚢 500 trips (6 months history)
- 💰 ~30 billing records
- 🏢 5 clients (Maersk, MSC, CMA CGM, Hapag-Lloyd, ONE)
