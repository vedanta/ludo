"""
User Management API Routes

User profile management, statistics, and social features.
Future-ready for expanded user functionality.
"""

import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from schemas.user import (
    UserProfileResponse,
    UserStatsResponse,
    UserPreferencesUpdate,
    UserPreferencesResponse,
    UserGameHistoryResponse,
    UserAchievementResponse
)
from services.user_service import UserService
from services.auth import get_current_user, get_current_user_optional
from models.user import User
from utils.cache import cache_response
from utils.rate_limit import rate_limit
from core.exceptions import UserNotFoundError

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/profile", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
) -> UserProfileResponse:
    """
    Get current user's complete profile.

    Features:
    - Full profile information
    - Statistics integration
    - Preferences included
    - Achievement summary
    """
    try:
        profile = await user_service.get_user_profile(current_user.id)
        return profile

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )

    except Exception as e:
        logger.error(f"Failed to get user profile: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )


@router.get("/stats", response_model=UserStatsResponse)
@cache_response(ttl=300)  # Cache for 5 minutes
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
) -> UserStatsResponse:
    """
    Get user's game statistics.

    Features:
    - Complete game history analytics
    - Win/loss ratios
    - Performance metrics
    - Time-based analysis
    - Comparative statistics
    """
    try:
        stats = await user_service.get_user_stats(current_user.id)
        return stats

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except Exception as e:
        logger.error(f"Failed to get user stats: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )


@router.get("/preferences", response_model=UserPreferencesResponse)
async def get_user_preferences(
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
) -> UserPreferencesResponse:
    """
    Get user's game preferences and settings.

    Features:
    - Game customization settings
    - Audio/visual preferences
    - Notification settings
    - Accessibility options
    """
    try:
        preferences = await user_service.get_user_preferences(current_user.id)
        return preferences

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except Exception as e:
        logger.error(f"Failed to get user preferences: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve preferences"
        )


@router.put("/preferences", response_model=UserPreferencesResponse)
async def update_user_preferences(
    preferences_update: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
) -> UserPreferencesResponse:
    """
    Update user's preferences and settings.

    Features:
    - Preference modification
    - Validation
    - Real-time updates
    - Change tracking
    """
    try:
        updated_preferences = await user_service.update_user_preferences(
            user_id=current_user.id,
            preferences_update=preferences_update
        )

        logger.info(
            "User preferences updated",
            extra={
                "event": "preferences_updated",
                "user_id": str(current_user.id),
                "updated_fields": list(preferences_update.model_dump(exclude_unset=True).keys())
            }
        )

        return updated_preferences

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to update user preferences: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update preferences"
        )


@router.get("/game-history", response_model=List[UserGameHistoryResponse])
@cache_response(ttl=300)  # Cache for 5 minutes
async def get_user_game_history(
    skip: int = Query(0, ge=0, description="Number of games to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of games to return"),
    status_filter: Optional[str] = Query(None, description="Filter by game status"),
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
) -> List[UserGameHistoryResponse]:
    """
    Get user's game history.

    Features:
    - Paginated game history
    - Status filtering
    - Performance metrics per game
    - Detailed game information
    """
    try:
        games = await user_service.get_user_game_history(
            user_id=current_user.id,
            skip=skip,
            limit=limit,
            status_filter=status_filter
        )

        return games

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except Exception as e:
        logger.error(f"Failed to get user game history: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve game history"
        )


@router.get("/achievements", response_model=List[UserAchievementResponse])
@cache_response(ttl=600)  # Cache for 10 minutes
async def get_user_achievements(
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
) -> List[UserAchievementResponse]:
    """
    Get user's achievements and progress.

    Features:
    - Achievement listing
    - Progress tracking
    - Unlock dates
    - Rarity information
    - Next achievement suggestions
    """
    try:
        achievements = await user_service.get_user_achievements(current_user.id)
        return achievements

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except Exception as e:
        logger.error(f"Failed to get user achievements: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve achievements"
        )


@router.get("/{user_id}/public-profile", response_model=dict)
@cache_response(ttl=300)  # Cache for 5 minutes
async def get_public_user_profile(
    user_id: UUID,
    current_user: Optional[User] = Depends(get_current_user_optional),
    user_service: UserService = Depends()
) -> dict:
    """
    Get public profile information for any user.

    Features:
    - Public profile data only
    - Privacy-respecting information
    - Statistics visibility settings
    - Social features ready
    """
    try:
        public_profile = await user_service.get_public_profile(
            user_id=user_id,
            requesting_user_id=current_user.id if current_user else None
        )

        return public_profile

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except Exception as e:
        logger.error(f"Failed to get public profile: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve public profile"
        )


@router.get("/leaderboard", response_model=dict)
@cache_response(ttl=600)  # Cache for 10 minutes
async def get_leaderboard(
    period: str = Query("all-time", description="Time period for leaderboard"),
    limit: int = Query(50, ge=1, le=100, description="Number of users to return"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    user_service: UserService = Depends()
) -> dict:
    """
    Get global leaderboard.

    Features:
    - Multiple time periods (daily, weekly, monthly, all-time)
    - Customizable rankings
    - User position indication
    - Performance metrics
    """
    try:
        leaderboard = await user_service.get_leaderboard(
            period=period,
            limit=limit,
            user_id=current_user.id if current_user else None
        )

        return leaderboard

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to get leaderboard: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve leaderboard"
        )


@router.get("/search", response_model=List[dict])
@rate_limit(requests=20, window=60)  # 20 searches per minute
async def search_users(
    query: str = Query(..., min_length=3, description="Search query"),
    limit: int = Query(10, ge=1, le=20, description="Number of results"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    user_service: UserService = Depends()
) -> List[dict]:
    """
    Search for users by username or display name.

    Features:
    - Fuzzy search capability
    - Privacy-respecting results
    - Rate limiting
    - Relevant ranking
    """
    try:
        users = await user_service.search_users(
            query=query,
            limit=limit,
            requesting_user_id=current_user.id if current_user else None
        )

        return users

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"User search failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Search failed"
        )


@router.post("/report", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=5, window=300)  # 5 reports per 5 minutes
async def report_user(
    reported_user_id: UUID,
    reason: str,
    description: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
):
    """
    Report a user for inappropriate behavior.

    Features:
    - User reporting system
    - Reason categorization
    - Detailed descriptions
    - Moderation queue integration
    """
    try:
        await user_service.report_user(
            reporter_id=current_user.id,
            reported_user_id=reported_user_id,
            reason=reason,
            description=description
        )

        logger.info(
            "User reported",
            extra={
                "event": "user_reported",
                "reporter_id": str(current_user.id),
                "reported_user_id": str(reported_user_id),
                "reason": reason
            }
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"User report failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit report"
        )


@router.post("/block", status_code=status.HTTP_204_NO_CONTENT)
async def block_user(
    blocked_user_id: UUID,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
):
    """
    Block a user.

    Features:
    - User blocking functionality
    - Game filtering
    - Communication blocking
    - Privacy protection
    """
    try:
        await user_service.block_user(
            blocker_id=current_user.id,
            blocked_user_id=blocked_user_id
        )

        logger.info(
            "User blocked",
            extra={
                "event": "user_blocked",
                "blocker_id": str(current_user.id),
                "blocked_user_id": str(blocked_user_id)
            }
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"User blocking failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to block user"
        )


@router.delete("/block/{blocked_user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unblock_user(
    blocked_user_id: UUID,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends()
):
    """
    Unblock a previously blocked user.

    Features:
    - User unblocking
    - Relationship restoration
    - Privacy management
    - Activity logging
    """
    try:
        await user_service.unblock_user(
            blocker_id=current_user.id,
            blocked_user_id=blocked_user_id
        )

        logger.info(
            "User unblocked",
            extra={
                "event": "user_unblocked",
                "blocker_id": str(current_user.id),
                "blocked_user_id": str(blocked_user_id)
            }
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or not blocked"
        )

    except Exception as e:
        logger.error(f"User unblocking failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unblock user"
        )