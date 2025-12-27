"""
API Routes Package

Main router combining all API endpoints with proper organization and versioning.
"""

from fastapi import APIRouter
from .games import router as games_router
from .auth import router as auth_router
from .users import router as users_router
from .websocket import router as ws_router

# Main API router
main_router = APIRouter()

# Include all route modules
main_router.include_router(
    games_router,
    prefix="/games",
    tags=["games"]
)

main_router.include_router(
    auth_router,
    prefix="/auth",
    tags=["authentication"]
)

main_router.include_router(
    users_router,
    prefix="/users",
    tags=["users"]
)

main_router.include_router(
    ws_router,
    prefix="/ws",
    tags=["websockets"]
)

__all__ = ["main_router"]