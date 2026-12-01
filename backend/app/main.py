import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.claims import router as claims_router
from app.api.dashboard import router as dashboard_router
from app.api.locations import router as locations_router
from app.api.matches import router as matches_router
from app.api.messages import router as messages_router
from app.api.notifications import router as notifications_router
from app.api.preferences import router as preferences_router
from app.api.profile import router as profile_router
from app.api.reports import router as reports_router
from app.api.search import router as search_router
from app.core.database import get_database

app = FastAPI(
    title="ReFind API",
    description=("ML-Powered Campus Lost and Found System"),
    version="0.2.0",
)


allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

production_origins = os.getenv("FRONTEND_URL", "")

for origin in production_origins.split(","):
    origin = origin.strip().rstrip("/")

    if origin:
        allowed_origins.append(origin)


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")
app.include_router(locations_router, prefix="/api/v1")
app.include_router(matches_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")
app.include_router(claims_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(messages_router, prefix="/api/v1")
app.include_router(preferences_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(profile_router, prefix="/api/v1")


@app.get("/")
def root():

    return {"project": "ReFind", "status": "running", "version": "0.2.0"}


@app.get("/health")
def health_check():

    return {"status": "healthy"}


@app.get("/health/database")
def database_health():

    try:
        database = get_database()

        (database.table("campus_locations").select("id").limit(1).execute())

        return {"database": "connected", "status": "healthy"}

    except Exception:
        raise HTTPException(status_code=503, detail="Database connection unavailable")
