"""
Authentication API Routes

JWT-based authentication system with user registration, login, and token management.
Prepared for future user account features while supporting anonymous gameplay.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse

from schemas.auth import (
    UserCreate,
    UserLogin,
    TokenResponse,
    RefreshTokenRequest,
    UserResponse,
    PasswordResetRequest,
    PasswordChangeRequest
)
from services.auth_service import AuthService
from services.auth import get_current_user
from models.user import User
from utils.rate_limit import rate_limit
from core.exceptions import (
    UserNotFoundError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
    InvalidTokenError
)

router = APIRouter()
logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@rate_limit(requests=5, window=300)  # 5 registrations per 5 minutes
async def register_user(
    user_data: UserCreate,
    auth_service: AuthService = Depends()
) -> UserResponse:
    """
    Register a new user account.

    Features:
    - Email/username validation
    - Password strength requirements
    - Duplicate prevention
    - User profile creation
    - Optional email verification
    """
    try:
        user = await auth_service.register_user(user_data)

        logger.info(
            "User registered successfully",
            extra={
                "event": "user_registered",
                "username": user_data.username,
                "email": user_data.email
            }
        )

        return UserResponse.from_orm(user)

    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"User registration failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@router.post("/login", response_model=TokenResponse)
@rate_limit(requests=10, window=300)  # 10 login attempts per 5 minutes
async def login_user(
    credentials: UserLogin,
    auth_service: AuthService = Depends()
) -> TokenResponse:
    """
    Authenticate user and return JWT tokens.

    Features:
    - Username/email + password authentication
    - JWT token generation
    - Refresh token provision
    - Login tracking
    - Brute force protection
    """
    try:
        tokens = await auth_service.authenticate_user(
            username_or_email=credentials.username_or_email,
            password=credentials.password
        )

        logger.info(
            "User logged in successfully",
            extra={
                "event": "user_login",
                "username_or_email": credentials.username_or_email,
                "ip_address": "unknown"  # Add IP tracking if needed
            }
        )

        return tokens

    except InvalidCredentialsError:
        # Don't reveal whether user exists
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    except UserNotFoundError:
        # Don't reveal whether user exists
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    except Exception as e:
        logger.error(f"Login failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/refresh", response_model=TokenResponse)
@rate_limit(requests=20, window=300)  # 20 refresh attempts per 5 minutes
async def refresh_tokens(
    refresh_request: RefreshTokenRequest,
    auth_service: AuthService = Depends()
) -> TokenResponse:
    """
    Refresh access token using refresh token.

    Features:
    - Refresh token validation
    - New access token generation
    - Token rotation (optional)
    - Security validation
    """
    try:
        tokens = await auth_service.refresh_tokens(refresh_request.refresh_token)

        logger.info(
            "Tokens refreshed successfully",
            extra={
                "event": "token_refresh",
                "refresh_token_id": "hidden"
            }
        )

        return tokens

    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    except Exception as e:
        logger.error(f"Token refresh failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout_user(
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends()
):
    """
    Logout user and invalidate tokens.

    Features:
    - Token blacklisting
    - Session termination
    - Security cleanup
    - Logout tracking
    """
    try:
        await auth_service.logout_user(current_user.id)

        logger.info(
            "User logged out successfully",
            extra={
                "event": "user_logout",
                "user_id": str(current_user.id)
            }
        )

    except Exception as e:
        logger.error(f"Logout failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get current user information.

    Features:
    - User profile data
    - Account statistics
    - Preferences
    - Security information
    """
    return UserResponse.from_orm(current_user)


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: dict,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends()
) -> UserResponse:
    """
    Update current user profile.

    Features:
    - Profile modification
    - Preference updates
    - Validation
    - Change tracking
    """
    try:
        updated_user = await auth_service.update_user_profile(
            user_id=current_user.id,
            update_data=user_update
        )

        logger.info(
            "User profile updated",
            extra={
                "event": "profile_updated",
                "user_id": str(current_user.id),
                "fields": list(user_update.keys())
            }
        )

        return UserResponse.from_orm(updated_user)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Profile update failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Profile update failed"
        )


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=5, window=300)  # 5 password changes per 5 minutes
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends()
):
    """
    Change user password.

    Features:
    - Current password verification
    - New password validation
    - Security requirements
    - Change tracking
    """
    try:
        await auth_service.change_password(
            user_id=current_user.id,
            current_password=password_data.current_password,
            new_password=password_data.new_password
        )

        logger.info(
            "Password changed successfully",
            extra={
                "event": "password_changed",
                "user_id": str(current_user.id)
            }
        )

    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Password change failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password change failed"
        )


@router.post("/forgot-password", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=3, window=300)  # 3 password reset requests per 5 minutes
async def request_password_reset(
    reset_request: PasswordResetRequest,
    auth_service: AuthService = Depends()
):
    """
    Request password reset via email.

    Features:
    - Email validation
    - Reset token generation
    - Email sending
    - Rate limiting
    - Security protection
    """
    try:
        await auth_service.request_password_reset(reset_request.email)

        # Always return success to prevent email enumeration
        logger.info(
            "Password reset requested",
            extra={
                "event": "password_reset_requested",
                "email": reset_request.email
            }
        )

    except Exception as e:
        logger.error(f"Password reset request failed: {e}", exc_info=True)
        # Still return success to prevent information disclosure


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=5, window=300)  # 5 reset attempts per 5 minutes
async def reset_password(
    token: str = Form(...),
    new_password: str = Form(...),
    auth_service: AuthService = Depends()
):
    """
    Reset password using reset token.

    Features:
    - Token validation
    - Password strength validation
    - Token expiration handling
    - Security cleanup
    """
    try:
        await auth_service.reset_password(token, new_password)

        logger.info(
            "Password reset successfully",
            extra={
                "event": "password_reset_completed",
                "token_id": "hidden"
            }
        )

    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Password reset failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset failed"
        )


@router.post("/verify-email", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=5, window=300)  # 5 verification attempts per 5 minutes
async def verify_email(
    token: str = Form(...),
    auth_service: AuthService = Depends()
):
    """
    Verify user email address.

    Features:
    - Email verification token validation
    - Account activation
    - Security validation
    - User notification
    """
    try:
        await auth_service.verify_email(token)

        logger.info(
            "Email verified successfully",
            extra={
                "event": "email_verified",
                "token_id": "hidden"
            }
        )

    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token"
        )

    except Exception as e:
        logger.error(f"Email verification failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email verification failed"
        )


@router.post("/resend-verification", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=3, window=600)  # 3 resends per 10 minutes
async def resend_verification_email(
    email: str = Form(...),
    auth_service: AuthService = Depends()
):
    """
    Resend email verification.

    Features:
    - New verification token generation
    - Email resending
    - Rate limiting
    - Duplicate prevention
    """
    try:
        await auth_service.resend_verification_email(email)

        # Always return success to prevent email enumeration
        logger.info(
            "Verification email resent",
            extra={
                "event": "verification_resent",
                "email": email
            }
        )

    except Exception as e:
        logger.error(f"Verification resend failed: {e}", exc_info=True)
        # Still return success to prevent information disclosure


@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
@rate_limit(requests=2, window=3600)  # 2 account deletions per hour
async def delete_account(
    password: str = Form(...),
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends()
):
    """
    Delete user account.

    Features:
    - Password confirmation
    - Complete data removal
    - Game history preservation option
    - Security cleanup
    """
    try:
        await auth_service.delete_account(
            user_id=current_user.id,
            password_confirmation=password
        )

        logger.info(
            "Account deleted successfully",
            extra={
                "event": "account_deleted",
                "user_id": str(current_user.id)
            }
        )

    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password confirmation failed"
        )

    except Exception as e:
        logger.error(f"Account deletion failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Account deletion failed"
        )


@router.get("/sessions", response_model=dict)
async def get_active_sessions(
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends()
) -> dict:
    """
    Get user's active sessions.

    Features:
    - Session listing
    - Device information
    - Last activity tracking
    - Security monitoring
    """
    try:
        sessions = await auth_service.get_active_sessions(current_user.id)
        return {"sessions": sessions}

    except Exception as e:
        logger.error(f"Failed to get active sessions: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sessions"
        )


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends()
):
    """
    Revoke a specific session.

    Features:
    - Session termination
    - Token invalidation
    - Security cleanup
    - Activity logging
    """
    try:
        await auth_service.revoke_session(current_user.id, session_id)

        logger.info(
            "Session revoked successfully",
            extra={
                "event": "session_revoked",
                "user_id": str(current_user.id),
                "session_id": session_id
            }
        )

    except Exception as e:
        logger.error(f"Session revocation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Session revocation failed"
        )