from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.shared.database import init_database, close_database
from app.shared.scheduler import urgency_scheduler
from app.tickets.router import router as tickets_router
from app.bot.router import router as bot_router
from app.teams.router import router as teams_router
from app.ai.ai_init import get_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("🚀 Starting Ticket System")

    # Initialize database
    await init_database()
    print("📊 Database connection established")

    # Initialize AI client early to catch errors
    try:
        get_client()
        print("🤖 AI client initialized successfully")
    except Exception as e:
        print(f"❌ AI client initialization failed: {e}")
        raise e

    # Initialize and start scheduler
    await urgency_scheduler.init_services()
    urgency_scheduler.start()

    yield

    # Shutdown
    print("🛑 Shutting down Ticket System")
    urgency_scheduler.shutdown()
    await close_database()


app = FastAPI(
    title="Ticket System",
    description="Simple ticket management system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tickets_router)
app.include_router(bot_router)
app.include_router(teams_router)


@app.get("/")
async def root():
    """Root endpoint with system status."""
    scheduler_status = urgency_scheduler.get_job_status()

    return {
        "message": "Ticket System API",
        "status": "running",
        "version": "1.0.0",
        "scheduler": {
            "running": scheduler_status["scheduler_running"],
            "jobs": scheduler_status["job_count"]
        },
        "endpoints": {
            "board": "/tickets/board/view",
            "tickets": "/tickets/",
            "analytics": "/tickets/analytics/summary",
            "bot": "/bot/",
            "teams": "/teams/",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z"  # Will be replaced with actual timestamp in production
    }


@app.get("/scheduler/status")
async def scheduler_status():
    """Get scheduler status and job information."""
    return urgency_scheduler.get_job_status()