"""
WebSocket API Routes

Real-time communication foundation for future multiplayer functionality.
Prepared for game state synchronization and live updates.
"""

import json
import logging
from typing import Dict, Set
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.responses import JSONResponse

from services.websocket_service import WebSocketService
from services.auth import get_current_user_from_websocket
from models.user import User
from core.exceptions import GameNotFoundError, InvalidTokenError

router = APIRouter()
logger = logging.getLogger(__name__)

# Connection manager instance
websocket_service = WebSocketService()


@router.websocket("/game/{game_id}")
async def game_websocket(
    websocket: WebSocket,
    game_id: UUID
):
    """
    WebSocket endpoint for real-time game communication.

    Features:
    - Real-time game state updates
    - Move synchronization
    - Player presence
    - Chat messages (future)
    - Spectator support (future)
    """
    await websocket.accept()

    user = None
    connection_id = None

    try:
        # Authenticate user (optional for local games)
        try:
            user = await get_current_user_from_websocket(websocket)
        except InvalidTokenError:
            # Allow anonymous connections for local multiplayer
            logger.info("Anonymous WebSocket connection accepted")

        # Register connection
        connection_id = await websocket_service.connect_to_game(
            websocket=websocket,
            game_id=game_id,
            user_id=user.id if user else None
        )

        logger.info(
            "WebSocket connection established",
            extra={
                "event": "websocket_connected",
                "game_id": str(game_id),
                "user_id": str(user.id) if user else None,
                "connection_id": connection_id
            }
        )

        # Send initial game state
        await websocket_service.send_game_state(game_id, connection_id)

        # Listen for messages
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)

                # Route message based on type
                await handle_websocket_message(
                    game_id=game_id,
                    connection_id=connection_id,
                    user_id=user.id if user else None,
                    message=message
                )

            except json.JSONDecodeError as e:
                logger.warning(f"Invalid JSON received: {e}")
                await websocket.send_json({
                    "type": "error",
                    "error": "INVALID_JSON",
                    "message": "Invalid JSON format"
                })

            except Exception as e:
                logger.error(f"Error handling WebSocket message: {e}", exc_info=True)
                await websocket.send_json({
                    "type": "error",
                    "error": "MESSAGE_PROCESSING_ERROR",
                    "message": "Failed to process message"
                })

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected normally")

    except GameNotFoundError:
        logger.warning(f"Attempted to connect to non-existent game: {game_id}")
        await websocket.close(code=4004, reason="Game not found")

    except Exception as e:
        logger.error(f"WebSocket connection error: {e}", exc_info=True)
        await websocket.close(code=4000, reason="Server error")

    finally:
        # Cleanup connection
        if connection_id:
            await websocket_service.disconnect_from_game(
                game_id=game_id,
                connection_id=connection_id
            )

            logger.info(
                "WebSocket connection closed",
                extra={
                    "event": "websocket_disconnected",
                    "game_id": str(game_id),
                    "user_id": str(user.id) if user else None,
                    "connection_id": connection_id
                }
            )


async def handle_websocket_message(
    game_id: UUID,
    connection_id: str,
    user_id: UUID | None,
    message: dict
):
    """
    Handle incoming WebSocket messages.

    Message types:
    - move: Game move execution
    - dice_roll: Dice rolling
    - chat: Chat message (future)
    - presence: Presence update
    - ping: Heartbeat
    """
    message_type = message.get("type")

    if message_type == "move":
        await handle_move_message(game_id, connection_id, user_id, message)

    elif message_type == "dice_roll":
        await handle_dice_roll_message(game_id, connection_id, user_id, message)

    elif message_type == "chat":
        await handle_chat_message(game_id, connection_id, user_id, message)

    elif message_type == "presence":
        await handle_presence_message(game_id, connection_id, user_id, message)

    elif message_type == "ping":
        await handle_ping_message(game_id, connection_id, message)

    else:
        logger.warning(f"Unknown message type: {message_type}")
        await websocket_service.send_to_connection(connection_id, {
            "type": "error",
            "error": "UNKNOWN_MESSAGE_TYPE",
            "message": f"Unknown message type: {message_type}"
        })


async def handle_move_message(
    game_id: UUID,
    connection_id: str,
    user_id: UUID | None,
    message: dict
):
    """Handle move execution messages."""
    try:
        move_data = message.get("data", {})

        # Validate required fields
        required_fields = ["player_index", "piece_id", "dice_value"]
        for field in required_fields:
            if field not in move_data:
                raise ValueError(f"Missing required field: {field}")

        # Execute move through game service
        from services.game_service import GameService
        game_service = GameService()

        # Create move request
        from schemas.game import MoveCreate
        move_request = MoveCreate(**move_data)

        # Execute move
        move_result = await game_service.make_move(
            game_id=game_id,
            move_data=move_request,
            user_id=user_id
        )

        # Broadcast move result to all game connections
        await websocket_service.broadcast_to_game(game_id, {
            "type": "move_result",
            "data": move_result.model_dump(),
            "timestamp": move_result.timestamp
        })

        # Send updated game state
        await websocket_service.broadcast_game_state(game_id)

    except Exception as e:
        logger.error(f"Move execution failed: {e}")
        await websocket_service.send_to_connection(connection_id, {
            "type": "error",
            "error": "MOVE_FAILED",
            "message": str(e)
        })


async def handle_dice_roll_message(
    game_id: UUID,
    connection_id: str,
    user_id: UUID | None,
    message: dict
):
    """Handle dice roll messages."""
    try:
        # Validate player turn
        from services.game_service import GameService
        game_service = GameService()

        game_state = await game_service.get_game_state(game_id, user_id)

        if not game_state:
            raise ValueError("Game not found")

        # Execute dice roll
        dice_result = await game_service.roll_dice(game_id, user_id)

        # Broadcast dice result
        await websocket_service.broadcast_to_game(game_id, {
            "type": "dice_roll",
            "data": {
                "value": dice_result.value,
                "player_index": dice_result.player_index,
                "can_roll_again": dice_result.can_roll_again
            },
            "timestamp": dice_result.timestamp
        })

    except Exception as e:
        logger.error(f"Dice roll failed: {e}")
        await websocket_service.send_to_connection(connection_id, {
            "type": "error",
            "error": "DICE_ROLL_FAILED",
            "message": str(e)
        })


async def handle_chat_message(
    game_id: UUID,
    connection_id: str,
    user_id: UUID | None,
    message: dict
):
    """Handle chat messages (future feature)."""
    try:
        chat_data = message.get("data", {})
        chat_message = chat_data.get("message", "").strip()

        if not chat_message:
            return

        # Basic message validation and sanitization
        if len(chat_message) > 500:
            raise ValueError("Message too long")

        # TODO: Add profanity filter, rate limiting, etc.

        # Broadcast chat message
        await websocket_service.broadcast_to_game(game_id, {
            "type": "chat_message",
            "data": {
                "user_id": str(user_id) if user_id else None,
                "message": chat_message,
                "timestamp": message.get("timestamp")
            }
        })

    except Exception as e:
        logger.error(f"Chat message failed: {e}")
        await websocket_service.send_to_connection(connection_id, {
            "type": "error",
            "error": "CHAT_FAILED",
            "message": str(e)
        })


async def handle_presence_message(
    game_id: UUID,
    connection_id: str,
    user_id: UUID | None,
    message: dict
):
    """Handle presence update messages."""
    try:
        presence_data = message.get("data", {})
        status = presence_data.get("status", "active")  # active, away, offline

        # Update presence
        await websocket_service.update_presence(
            game_id=game_id,
            connection_id=connection_id,
            status=status
        )

        # Broadcast presence update
        await websocket_service.broadcast_to_game(game_id, {
            "type": "presence_update",
            "data": {
                "user_id": str(user_id) if user_id else None,
                "connection_id": connection_id,
                "status": status
            }
        }, exclude_connection=connection_id)

    except Exception as e:
        logger.error(f"Presence update failed: {e}")


async def handle_ping_message(
    game_id: UUID,
    connection_id: str,
    message: dict
):
    """Handle ping/heartbeat messages."""
    try:
        # Send pong response
        await websocket_service.send_to_connection(connection_id, {
            "type": "pong",
            "timestamp": message.get("timestamp")
        })

        # Update last activity
        await websocket_service.update_last_activity(connection_id)

    except Exception as e:
        logger.error(f"Ping handling failed: {e}")


@router.get("/connections/{game_id}")
async def get_game_connections(
    game_id: UUID,
    current_user: User = Depends(get_current_user_from_websocket)
):
    """
    Get active WebSocket connections for a game.

    Features:
    - Connection listing
    - User presence
    - Connection statistics
    - Admin functionality
    """
    try:
        connections = await websocket_service.get_game_connections(game_id)

        return {
            "game_id": str(game_id),
            "connection_count": len(connections),
            "connections": connections
        }

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Failed to get game connections: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve connections"
        )


@router.post("/broadcast/{game_id}")
async def broadcast_message(
    game_id: UUID,
    message: dict,
    current_user: User = Depends(get_current_user_from_websocket)
):
    """
    Broadcast a message to all connections in a game.

    Features:
    - Admin message broadcasting
    - System notifications
    - Game announcements
    - Emergency communications
    """
    try:
        await websocket_service.broadcast_to_game(game_id, {
            "type": "admin_message",
            "data": message,
            "sender": "system"
        })

        logger.info(
            "Admin message broadcast",
            extra={
                "event": "admin_broadcast",
                "game_id": str(game_id),
                "admin_user_id": str(current_user.id),
                "message_type": message.get("type", "unknown")
            }
        )

        return {"status": "success", "message": "Message broadcast successfully"}

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Broadcast failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Broadcast failed"
        )


@router.delete("/connections/{game_id}/{connection_id}")
async def disconnect_user(
    game_id: UUID,
    connection_id: str,
    current_user: User = Depends(get_current_user_from_websocket)
):
    """
    Forcefully disconnect a user from a game.

    Features:
    - Admin disconnect functionality
    - Moderation tools
    - Connection management
    - Security enforcement
    """
    try:
        success = await websocket_service.force_disconnect(
            game_id=game_id,
            connection_id=connection_id
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Connection not found"
            )

        logger.info(
            "User forcefully disconnected",
            extra={
                "event": "force_disconnect",
                "game_id": str(game_id),
                "connection_id": connection_id,
                "admin_user_id": str(current_user.id)
            }
        )

        return {"status": "success", "message": "User disconnected"}

    except Exception as e:
        logger.error(f"Force disconnect failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Disconnect failed"
        )