from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.routers import upload, jobs, career, integrations, interview, learning, auth, notifications, admin, applications
from app.services.database import db_service
from app.services.seed_data import seed_database
import asyncio

app = FastAPI(title="Skill Gap Platform API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://skill-analyzer-kappa.vercel.app", "https://skill-analyzer.vercel.app"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(upload.router, prefix="/api", tags=["Student"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["Jobs & Analytics"])
app.include_router(career.router, prefix="/api", tags=["Career Dashboard"])
app.include_router(integrations.router, prefix="/api", tags=["Integrations"])
app.include_router(interview.router, prefix="/api/interview", tags=["Mock Interview"])
app.include_router(learning.router, prefix="/api", tags=["Learning & Optimization"])
app.include_router(notifications.router, prefix="/api", tags=["Notifications"])
app.include_router(applications.router, prefix="/api", tags=["Applications"])
app.include_router(admin.router, prefix="/api/admin", tags=["Placement Admin"])

async def _init_db_background():
    """Connect to MongoDB without blocking ASGI port binding on startup."""
    try:
        await db_service.connect()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")


@app.on_event("startup")
async def startup_event():
    """Schedule database initialization so Uvicorn binds $PORT immediately."""
    asyncio.create_task(_init_db_background())

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await db_service.disconnect()

@app.get("/")
async def root():
    return {
        "message": "Skill Gap Platform API v2.0 - Enhanced with MongoDB",
        "status": "running",
        "features": [
            "MongoDB Integration",
            "JWT Authentication", 
            "Student Registration/Login",
            "Admin Dashboard",
            "Job Profile Management",
            "Skill Gap Analysis",
            "Advanced Analytics"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        if db_service.async_client is None:
            await db_service.connect()
        await db_service.async_client.admin.command('ping')
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": "disconnected", "error": str(e)},
        )

@app.post("/seed")
async def seed_data():
    """Seed the database with sample data"""
    try:
        await seed_database()
        return {"message": "Database seeded successfully", "status": "success"}
    except Exception as e:
        return {"message": f"Failed to seed database: {str(e)}", "status": "error"}