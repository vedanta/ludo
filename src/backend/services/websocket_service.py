"""
WebSocket Service Stub

WebSocket connection management for real-time game features.
Foundation for future multiplayer functionality.
"""

import json
import logging
import time
from typing import Dict, Set, Optional, Any, List
from uuid import UUID, uuid4

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class WebSocketService:
    """
    WebSocket service for real-time communication.

    This is a foundation implementation for future multiplayer features.
    Currently provides connection management and message broadcasting.
    """

    def __init__(self):
        # Active WebSocket connections
        self.connections: Dict[str, WebSocket] = {}

        # Game-specific connection mappings
        self.game_connections: Dict[UUID, Set[str]] = {}

        # Connection metadata
        self.connection_metadata: Dict[str, Dict[str, Any]] = {}

    async def connect_to_game(
        self,
        websocket: WebSocket,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> str:
        """
        Register a WebSocket connection for a game.

        Args:
            websocket: WebSocket connection
            game_id: Game identifier
            user_id: Optional user identifier

        Returns:
            str: Connection ID
        """
        connection_id = str(uuid4())

        # Store connection
        self.connections[connection_id] = websocket

        # Add to game connections
        if game_id not in self.game_connections:
            self.game_connections[game_id] = set()
        self.game_connections[game_id].add(connection_id)

        # Store metadata
        self.connection_metadata[connection_id] = {
            "game_id": game_id,
            "user_id": user_id,
            "connected_at": time.time(),
            "last_activity": time.time(),
            "status": "active"
        }

        logger.info(
            f"WebSocket connected to game {game_id}",
            extra={
                "connection_id": connection_id,
                "game_id": str(game_id),
                "user_id": str(user_id) if user_id else None
            }
        )

        return connection_id

    async def disconnect_from_game(
        self,
        game_id: UUID,
        connection_id: str
    ):
        """
        Unregister a WebSocket connection from a game.

        Args:
            game_id: Game identifier
            connection_id: Connection identifier
        """
        # Remove from connections
        if connection_id in self.connections:
            del self.connections[connection_id]

        # Remove from game connections
        if game_id in self.game_connections:
            self.game_connections[game_id].discard(connection_id)

            # Clean up empty game connection sets
            if not self.game_connections[game_id]:
                del self.game_connections[game_id]

        # Remove metadata
        if connection_id in self.connection_metadata:
            del self.connection_metadata[connection_id]

        logger.info(
            f"WebSocket disconnected from game {game_id}",
            extra={
                "connection_id": connection_id,
                "game_id": str(game_id)
            }
        )

    async def send_to_connection(
        self,
        connection_id: str,
        message: Dict[str, Any]
    ) -> bool:
        """
        Send message to a specific connection.

        Args:
            connection_id: Target connection ID
            message: Message to send

        Returns:
            bool: True if sent successfully
        """
        try:
            websocket = self.connections.get(connection_id)
            if not websocket:
                return False

            await websocket.send_text(json.dumps(message))

            # Update last activity
            if connection_id in self.connection_metadata:
                self.connection_metadata[connection_id]["last_activity"] = time.time()

            return True

        except Exception as e:
            logger.error(
                f"Failed to send message to connection {connection_id}: {e}",
                exc_info=True
            )
            return False

    async def broadcast_to_game(
        self,
        game_id: UUID,
        message: Dict[str, Any],
        exclude_connection: Optional[str] = None
    ) -> int:
        """
        Broadcast message to all connections in a game.

        Args:
            game_id: Game identifier
            message: Message to broadcast
            exclude_connection: Optional connection to exclude

        Returns:
            int: Number of successful sends
        """
        if game_id not in self.game_connections:
            return 0

        sent_count = 0
        failed_connections = []

        for connection_id in self.game_connections[game_id]:
            if exclude_connection and connection_id == exclude_connection:
                continue

            success = await self.send_to_connection(connection_id, message)
            if success:
                sent_count += 1
            else:
                failed_connections.append(connection_id)

        # Clean up failed connections
        for failed_connection in failed_connections:
            await self.disconnect_from_game(game_id, failed_connection)

        logger.debug(
            f"Broadcasted message to {sent_count} connections in game {game_id}"
        )

        return sent_count

    async def send_game_state(
        self,
        game_id: UUID,
        connection_id: str
    ) -> bool:
        """
        Send current game state to a connection.

        Args:
            game_id: Game identifier
            connection_id: Target connection ID

        Returns:
            bool: True if sent successfully
        """
        # Stub implementation - in production would fetch actual game state
        game_state_message = {
            "type": "game_state",
            "data": {
                "game_id": str(game_id),
                "status": "playing",
                "current_player_index": 0,
                "players": [],
                "timestamp": time.time()
            }
        }

        return await self.send_to_connection(connection_id, game_state_message)

    async def broadcast_game_state(self, game_id: UUID) -> int:
        """
        Broadcast current game state to all connections in a game.

        Args:
            game_id: Game identifier

        Returns:
            int: Number of successful sends
        """
        game_state_message = {
            "type": "game_state_update",
            "data": {
                "game_id": str(game_id),
                "status": "playing",
                "current_player_index": 0,
                "timestamp": time.time()
            }
        }

        return await self.broadcast_to_game(game_id, game_state_message)

    async def update_presence(
        self,
        game_id: UUID,
        connection_id: str,
        status: str
    ):
        """
        Update connection presence status.

        Args:
            game_id: Game identifier
            connection_id: Connection identifier
            status: Presence status (active, away, offline)
        """
        if connection_id in self.connection_metadata:
            self.connection_metadata[connection_id]["status"] = status
            self.connection_metadata[connection_id]["last_activity"] = time.time()

        logger.debug(f"Presence updated for {connection_id}: {status}")

    async def update_last_activity(self, connection_id: str):
        """
        Update last activity timestamp for a connection.

        Args:
            connection_id: Connection identifier
        """
        if connection_id in self.connection_metadata:
            self.connection_metadata[connection_id]["last_activity"] = time.time()

    async def get_game_connections(self, game_id: UUID) -> List[Dict[str, Any]]:
        """
        Get information about active connections in a game.

        Args:
            game_id: Game identifier

        Returns:
            List of connection information
        """
        if game_id not in self.game_connections:
            return []

        connections_info = []
        for connection_id in self.game_connections[game_id]:
            metadata = self.connection_metadata.get(connection_id, {})
            connections_info.append({
                "connection_id": connection_id,
                "user_id": str(metadata.get("user_id")) if metadata.get("user_id") else None,
                "connected_at": metadata.get("connected_at"),
                "last_activity": metadata.get("last_activity"),
                "status": metadata.get("status", "unknown")
            })

        return connections_info

    async def force_disconnect(
        self,
        game_id: UUID,
        connection_id: str
    ) -> bool:
        """
        Forcefully disconnect a connection.

        Args:
            game_id: Game identifier
            connection_id: Connection identifier

        Returns:
            bool: True if disconnected successfully
        """
        try:
            websocket = self.connections.get(connection_id)
            if websocket:
                await websocket.close(code=4000, reason="Disconnected by admin")

            await self.disconnect_from_game(game_id, connection_id)

            logger.info(f"Force disconnected connection {connection_id}")
            return True

        except Exception as e:
            logger.error(
                f"Failed to force disconnect {connection_id}: {e}",
                exc_info=True
            )
            return False

    async def cleanup_stale_connections(self, max_idle_seconds: int = 300):
        """
        Clean up stale connections that haven't been active.

        Args:
            max_idle_seconds: Maximum idle time before cleanup
        """
        current_time = time.time()
        stale_connections = []

        for connection_id, metadata in self.connection_metadata.items():
            last_activity = metadata.get("last_activity", 0)
            if current_time - last_activity > max_idle_seconds:
                stale_connections.append((connection_id, metadata.get("game_id")))

        for connection_id, game_id in stale_connections:
            if game_id:
                await self.disconnect_from_game(game_id, connection_id)

        if stale_connections:
            logger.info(f"Cleaned up {len(stale_connections)} stale connections")

    async def get_connection_count(self, game_id: Optional[UUID] = None) -> int:
        """
        Get number of active connections.

        Args:
            game_id: Optional game ID to filter by

        Returns:
            int: Number of active connections
        """
        if game_id:
            return len(self.game_connections.get(game_id, set()))
        else:
            return len(self.connections)

    async def is_ready(self) -> bool:
        """Check if WebSocket service is ready."""
        return True