from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.core.database import get_database

app = FastAPI(
    title="ReFind API",
    description=("ML-Powered Campus Lost and Found System"),
    version="0.2.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router, prefix="/api/v1")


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
