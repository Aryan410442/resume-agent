from fastapi import FastAPI, HTTPException

from app.database.session import check_database_connection

app = FastAPI(
    title="PlacementPilot AI",
    description="AI-powered placement preparation platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to PlacementPilot AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health():

    try:
        check_database_connection()

        return {
            "database": "connected",
            "status": "healthy"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )