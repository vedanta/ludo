"""
Game API Endpoint Tests

Comprehensive tests for all game-related API endpoints including
CRUD operations, move execution, and error handling.
"""

import pytest
import json
from uuid import uuid4

from httpx import AsyncClient
from fastapi import status


class TestGameAPI:
    """Test suite for Game API endpoints."""

    @pytest.mark.asyncio
    async def test_create_game_success(self, async_client: AsyncClient, sample_game_create):
        """Test successful game creation."""
        response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()

        assert "id" in data
        assert data["status"] == "waiting"
        assert data["player_count"] == 4
        assert len(data["players"]) == 4
        assert data["current_player_index"] == 0
        assert data["consecutive_sixes"] == 0

        # Verify players
        expected_names = ["Alice", "Bob", "Charlie", "Diana"]
        expected_colors = ["red", "blue", "green", "yellow"]

        for i, player in enumerate(data["players"]):
            assert player["name"] == expected_names[i]
            assert player["color"] == expected_colors[i]
            assert player["pieces_finished"] == 0
            assert player["is_winner"] is False

    @pytest.mark.asyncio
    async def test_create_game_two_players(self, async_client: AsyncClient, sample_two_player_game):
        """Test creating a two-player game."""
        response = await async_client.post(
            "/api/v1/games/",
            json=sample_two_player_game.model_dump()
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["player_count"] == 2
        assert len(data["players"]) == 2

    @pytest.mark.asyncio
    async def test_create_game_invalid_player_count(self, async_client: AsyncClient):
        """Test game creation with invalid player count."""
        # Too few players
        game_data = {
            "players": [
                {"name": "Alice", "color": "red"}
            ]
        }

        response = await async_client.post("/api/v1/games/", json=game_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # Too many players
        game_data = {
            "players": [
                {"name": f"Player{i}", "color": ["red", "blue", "green", "yellow", "red"][i]}
                for i in range(5)
            ]
        }

        response = await async_client.post("/api/v1/games/", json=game_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.asyncio
    async def test_create_game_duplicate_names(self, async_client: AsyncClient):
        """Test game creation with duplicate player names."""
        game_data = {
            "players": [
                {"name": "Alice", "color": "red"},
                {"name": "Alice", "color": "blue"}
            ]
        }

        response = await async_client.post("/api/v1/games/", json=game_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_create_game_duplicate_colors(self, async_client: AsyncClient):
        """Test game creation with duplicate player colors."""
        game_data = {
            "players": [
                {"name": "Alice", "color": "red"},
                {"name": "Bob", "color": "red"}
            ]
        }

        response = await async_client.post("/api/v1/games/", json=game_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_get_game_success(self, async_client: AsyncClient, sample_game_create):
        """Test successful game retrieval."""
        # First create a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Then retrieve it
        response = await async_client.get(f"/api/v1/games/{game_id}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == game_id
        assert data["status"] == "waiting"

    @pytest.mark.asyncio
    async def test_get_game_not_found(self, async_client: AsyncClient):
        """Test game retrieval with non-existent ID."""
        fake_id = str(uuid4())
        response = await async_client.get(f"/api/v1/games/{fake_id}")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_list_games_empty(self, async_client: AsyncClient):
        """Test listing games when none exist."""
        response = await async_client.get("/api/v1/games/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "games" in data
        assert "total_count" in data
        assert isinstance(data["games"], list)

    @pytest.mark.asyncio
    async def test_list_games_with_pagination(self, async_client: AsyncClient, sample_game_create):
        """Test listing games with pagination parameters."""
        # Create a few games first
        for i in range(3):
            await async_client.post(
                "/api/v1/games/",
                json=sample_game_create.model_dump()
            )

        # Test pagination
        response = await async_client.get("/api/v1/games/?skip=0&limit=2")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["games"]) <= 2
        assert data["skip"] == 0
        assert data["limit"] == 2

    @pytest.mark.asyncio
    async def test_update_game_settings(self, async_client: AsyncClient, sample_game_create):
        """Test updating game settings."""
        # Create a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Update settings
        update_data = {
            "settings": {
                "animation_speed": "fast",
                "sound_enabled": False
            }
        }

        response = await async_client.put(
            f"/api/v1/games/{game_id}",
            json=update_data
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["settings"]["animation_speed"] == "fast"
        assert data["settings"]["sound_enabled"] is False

    @pytest.mark.asyncio
    async def test_delete_game_success(self, async_client: AsyncClient, sample_game_create):
        """Test successful game deletion."""
        # Create a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Delete the game
        response = await async_client.delete(f"/api/v1/games/{game_id}")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify it's gone
        get_response = await async_client.get(f"/api/v1/games/{game_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_delete_game_not_found(self, async_client: AsyncClient):
        """Test deleting a non-existent game."""
        fake_id = str(uuid4())
        response = await async_client.delete(f"/api/v1/games/{fake_id}")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_start_game_success(self, async_client: AsyncClient, sample_game_create):
        """Test starting a game."""
        # Create a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Start the game
        response = await async_client.post(f"/api/v1/games/{game_id}/start")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "playing"
        assert "started_at" in data

    @pytest.mark.asyncio
    async def test_start_game_not_found(self, async_client: AsyncClient):
        """Test starting a non-existent game."""
        fake_id = str(uuid4())
        response = await async_client.post(f"/api/v1/games/{fake_id}/start")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_finish_game_success(self, async_client: AsyncClient, sample_game_create):
        """Test manually finishing a game."""
        # Create and start a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        await async_client.post(f"/api/v1/games/{game_id}/start")

        # Finish the game
        response = await async_client.post(f"/api/v1/games/{game_id}/finish")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "finished"
        assert "finished_at" in data

    @pytest.mark.asyncio
    async def test_get_game_state(self, async_client: AsyncClient, sample_game_create):
        """Test getting current game state."""
        # Create and start a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        await async_client.post(f"/api/v1/games/{game_id}/start")

        # Get game state
        response = await async_client.get(f"/api/v1/games/{game_id}/state")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["game_id"] == game_id
        assert data["status"] == "playing"
        assert "current_player_index" in data
        assert "players" in data
        assert "last_updated" in data

    @pytest.mark.asyncio
    async def test_get_moves_empty(self, async_client: AsyncClient, sample_game_create):
        """Test getting move history for a new game."""
        # Create a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Get moves (should be empty)
        response = await async_client.get(f"/api/v1/games/{game_id}/moves")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    @pytest.mark.asyncio
    async def test_add_player_success(self, async_client: AsyncClient, sample_two_player_game):
        """Test adding a player to an existing game."""
        # Create a two-player game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_two_player_game.model_dump()
        )
        game_id = create_response.json()["id"]

        # Add a third player
        player_data = {
            "name": "Charlie",
            "color": "green"
        }

        response = await async_client.post(
            f"/api/v1/games/{game_id}/players",
            json=player_data
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Charlie"
        assert data["color"] == "green"

    @pytest.mark.asyncio
    async def test_remove_player_success(self, async_client: AsyncClient, sample_game_create):
        """Test removing a player from a game."""
        # Create a game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Remove the last player (index 3)
        response = await async_client.delete(f"/api/v1/games/{game_id}/players/3")

        assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.asyncio
class TestGameAPIWithAuth:
    """Test game API endpoints with authentication."""

    async def test_create_game_with_auth(self, async_client: AsyncClient, sample_game_create, auth_headers):
        """Test creating a game with authentication."""
        response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump(),
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_201_CREATED

    async def test_create_game_with_invalid_auth(self, async_client: AsyncClient, sample_game_create, invalid_auth_headers):
        """Test creating a game with invalid authentication."""
        response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump(),
            headers=invalid_auth_headers
        )

        # Should still work as auth is optional for game creation
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.performance
class TestGameAPIPerformance:
    """Performance tests for Game API endpoints."""

    @pytest.mark.asyncio
    async def test_create_game_performance(self, async_client: AsyncClient, sample_game_create, performance_monitor):
        """Test game creation performance."""
        import time

        for _ in range(10):
            start_time = time.time()

            response = await async_client.post(
                "/api/v1/games/",
                json=sample_game_create.model_dump()
            )

            end_time = time.time()

            assert response.status_code == status.HTTP_201_CREATED
            performance_monitor.record_metric("game_creation", end_time - start_time)

        avg_time = performance_monitor.get_average("game_creation")
        assert avg_time < 0.1  # Should be under 100ms

    @pytest.mark.asyncio
    async def test_get_game_performance(self, async_client: AsyncClient, sample_game_create, performance_monitor):
        """Test game retrieval performance."""
        import time

        # Create a game first
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        game_id = create_response.json()["id"]

        # Test retrieval performance
        for _ in range(20):
            start_time = time.time()

            response = await async_client.get(f"/api/v1/games/{game_id}")

            end_time = time.time()

            assert response.status_code == status.HTTP_200_OK
            performance_monitor.record_metric("game_retrieval", end_time - start_time)

        avg_time = performance_monitor.get_average("game_retrieval")
        assert avg_time < 0.05  # Should be under 50ms


@pytest.mark.integration
class TestGameAPIIntegration:
    """Integration tests for complete game workflows."""

    @pytest.mark.asyncio
    async def test_complete_game_lifecycle(self, async_client: AsyncClient, sample_game_create):
        """Test a complete game lifecycle from creation to completion."""
        # 1. Create game
        create_response = await async_client.post(
            "/api/v1/games/",
            json=sample_game_create.model_dump()
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        game_id = create_response.json()["id"]

        # 2. Verify game is in waiting state
        get_response = await async_client.get(f"/api/v1/games/{game_id}")
        assert get_response.json()["status"] == "waiting"

        # 3. Start the game
        start_response = await async_client.post(f"/api/v1/games/{game_id}/start")
        assert start_response.status_code == status.HTTP_200_OK
        assert start_response.json()["status"] == "playing"

        # 4. Get game state
        state_response = await async_client.get(f"/api/v1/games/{game_id}/state")
        assert state_response.status_code == status.HTTP_200_OK
        assert state_response.json()["status"] == "playing"

        # 5. Finish the game
        finish_response = await async_client.post(f"/api/v1/games/{game_id}/finish")
        assert finish_response.status_code == status.HTTP_200_OK
        assert finish_response.json()["status"] == "finished"

        # 6. Verify final state
        final_response = await async_client.get(f"/api/v1/games/{game_id}")
        final_data = final_response.json()
        assert final_data["status"] == "finished"
        assert final_data["finished_at"] is not None