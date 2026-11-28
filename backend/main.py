import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router
from app.database import init_db
from app.config import settings
from app.data.scenarios import ALL_SCENARIOS

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database
    init_db()
    yield

app = FastAPI(
    title="TriageDesk API - Security Incident Triage Assistant",
    description="Multi-agent automated security incident triage with human-in-the-loop validation.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "simulation_mode": True,
        "badge": "Simulation mode – read-only, no actions executed",
        "gemini_active": bool(settings.gemini_api_key),
        "fault_injection_active": settings.fault_injection_enabled
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
