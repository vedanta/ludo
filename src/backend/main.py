"""
Ludo Game Backend - FastAPI Application Entry Point

Premium digital Ludo game backend with RESTful API architecture.
Designed for local multiplayer with future WebSocket integration.
"""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from config import settings
from api.routes import main_router
from middleware.auth import AuthenticationMiddleware
from middleware.performance import PerformanceMiddleware
from middleware.rate_limit import RateLimitMiddleware
from utils.logger import setup_logging

# Setup structured logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup/shutdown events."""
    # Startup
    logger.info("🎲 Starting Ludo Game Backend", extra={
        "event": "application_startup",
        "environment": settings.ENVIRONMENT,
        "version": "1.0.0"
    })

    # Initialize game engine
    from services.game_engine import GameEngineService
    game_service = GameEngineService()
    await game_service.initialize()

    # Initialize caching
    from services.cache import CacheService
    cache_service = CacheService()
    await cache_service.initialize()

    logger.info("✅ Backend services initialized successfully")

    yield

    # Shutdown
    logger.info("🛑 Shutting down Ludo Game Backend")
    await cache_service.cleanup()
    await game_service.cleanup()


# Create FastAPI application
app = FastAPI(
    title="Ludo Game API",
    description="Premium digital Ludo game backend with elegant design focus",
    version="1.0.0",
    docs_url="/api/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/api/redoc" if settings.ENVIRONMENT != "production" else None,
    openapi_url="/api/openapi.json" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan
)

# Add middleware (order matters!)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(PerformanceMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthenticationMiddleware)

# CORS configuration for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=[
        "Accept",
        "Accept-Language",
        "Content-Language",
        "Content-Type",
        "Authorization",
        "X-Request-ID",
        "X-Game-Session-ID",
    ],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors."""
    logger.error(
        "Unhandled exception occurred",
        extra={
            "event": "unhandled_exception",
            "error": str(exc),
            "path": request.url.path,
            "method": request.method,
            "client_ip": request.client.host if request.client else None,
        },
        exc_info=True
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred" if settings.ENVIRONMENT == "production" else str(exc),
            "timestamp": time.time()
        }
    )


# Health check endpoint
@app.get("/health", include_in_schema=False)
async def health_check():
    """Health check endpoint for load balancers and monitoring."""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT
    }


# Readiness check endpoint
@app.get("/ready", include_in_schema=False)
async def readiness_check():
    """Readiness check for Kubernetes readiness probes."""
    from services.game_engine import GameEngineService
    from services.cache import CacheService

    try:
        # Check if services are ready
        game_service = GameEngineService()
        cache_service = CacheService()

        if not await game_service.is_ready():
            return JSONResponse(status_code=503, content={"status": "not_ready", "service": "game_engine"})

        if not await cache_service.is_ready():
            return JSONResponse(status_code=503, content={"status": "not_ready", "service": "cache"})

        return {"status": "ready", "timestamp": time.time()}

    except Exception as e:
        logger.error("Readiness check failed", exc_info=True)
        return JSONResponse(status_code=503, content={"status": "not_ready", "error": str(e)})


# Include API routes
app.include_router(main_router, prefix="/api/v1")


# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Ludo Game API",
        "version": "1.0.0",
        "description": "Premium digital Ludo game backend",
        "documentation": "/api/docs" if settings.ENVIRONMENT != "production" else None,
        "status": "online",
        "timestamp": time.time()
    }


# API versioning endpoint
@app.get("/api", include_in_schema=False)
async def api_info():
    """API version information."""
    return {
        "api_version": "v1",
        "endpoints": {
            "games": "/api/v1/games",
            "auth": "/api/v1/auth",
            "health": "/health",
            "ready": "/ready"
        },
        "features": {
            "local_multiplayer": True,
            "game_persistence": True,
            "realtime_ready": True,
            "authentication": True,
            "rate_limiting": True
        }
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
        log_config=None,  # Use our custom logging
        access_log=False  # Handled by our middleware
    )