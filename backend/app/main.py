from sqlalchemy import text
from app.database.session import engine
from fastapi import HTTPException


from fastapi import FastAPI

from app.api.auth import router as auth_router

from app.api.resumes import router as resume_router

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



app.include_router(auth_router)

app.include_router(resume_router)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "PostgreSQL"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
    