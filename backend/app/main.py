
from fastapi import FastAPI

app = FastAPI(
    title="ReFind API",
    description="ML-Powered Campus Lost and Found System",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "project": "ReFind",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

