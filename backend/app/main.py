"""
Main FastAPI application initialization and configuration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import init_db
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered interview simulation platform",
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# ============= CORS Configuration =============
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)


# ============= Event Handlers =============

@app.on_event("startup")
async def startup_event():
    """Initialize database on app startup."""
    logger.info(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    init_db()
    logger.info("✓ Database initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on app shutdown."""
    logger.info("🛑 Shutting down application")


# ============= Root Routes =============

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Interview Insight AI API",
        "version": settings.APP_VERSION,
        "docs": "/api/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": settings.APP_NAME
    }


@app.get("/api/config")
async def get_config():
    """Get API configuration."""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "features": {
            "expression_tracking": settings.ENABLE_EXPRESSION_TRACKING,
            "openai_integration": settings.USE_OPENAI_API and settings.OPENAI_API_KEY is not None,
            "real_time_feedback": True
        },
        "defaults": {
            "question_time_limit": settings.DEFAULT_QUESTION_TIME_LIMIT,
            "min_question_time": settings.MIN_QUESTION_TIME,
            "max_question_time": settings.MAX_QUESTION_TIME
        }
    }


# ============= Include Routers =============

# Import routers (will be created next)
from app.routes import auth, questions, interviews, responses, feedback

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(questions.router, prefix="/api/questions", tags=["Questions"])
app.include_router(interviews.router, prefix="/api/interviews", tags=["Interviews"])
app.include_router(responses.router, prefix="/api/responses", tags=["Responses"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["Feedback & Analytics"])


# ============= Error Handlers =============

@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    """Handle generic exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error_code": "INTERNAL_ERROR"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
