from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from core.database import Base, engine
from core.config import get_settings
from routes import (
    auth,
    users,
    health_goals,
    food_entries,
    exercise_entries,
    habits,
    achievements_and_logs,
    admin
)

# Create database tables
Base.metadata.create_all(bind=engine)

settings = get_settings()

app = FastAPI(
    title="Health Tracker API",
    description="Personal Health Advisor and Tracker Backend API",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json"
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # In production, specify allowed hosts
)


# Health check endpoint
@app.get("/health", tags=["Health Check"])
def health_check():
    return {
        "status": "healthy",
        "environment": settings.environment,
        "version": "1.0.0"
    }


# API Routes
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(health_goals.router)
app.include_router(food_entries.router)
app.include_router(exercise_entries.router)
app.include_router(habits.router)
app.include_router(achievements_and_logs.router)
app.include_router(admin.router)


# Root endpoint
@app.get("/", tags=["Root"])
def read_root():
    return {
        "message": "Welcome to Health Tracker API",
        "docs": "/api/docs",
        "version": "1.0.0"
    }


# API v1 Info
@app.get("/api/v1", tags=["API Info"])
def api_info():
    return {
        "name": "Health Tracker API",
        "version": "1.0.0",
        "endpoints": {
            "authentication": "/auth",
            "users": "/users",
            "health_goals": "/health-goals",
            "food_entries": "/food-entries",
            "exercise_entries": "/exercise-entries",
            "habits": "/habits",
            "achievements": "/achievements",
            "activity_logs": "/activity-logs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
