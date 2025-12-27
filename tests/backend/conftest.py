"""
Test Configuration and Fixtures

Shared test fixtures and configuration for backend testing.
"""

import pytest
import asyncio
from typing import AsyncGenerator, Generator
from uuid import uuid4

from httpx import AsyncClient
from fastapi.testclient import TestClient

from src.backend.main import app
from src.backend.config import settings
from src.backend.services.game_service import GameService
from src.backend.services.game_engine import GameEngineService
from src.backend.services.cache import CacheService
from src.backend.schemas.game import GameCreate, PlayerCreate
from src.backend.models.player import PlayerColor


# Test configuration
settings.ENVIRONMENT = "testing"
settings.DEBUG = True
settings.DATABASE_URL = None  # Use in-memory for testing
settings.REDIS_URL = "memory://"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Create a test client for the FastAPI application."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client for the FastAPI application."""
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client


@pytest.fixture
async def game_service() -> AsyncGenerator[GameService, None]:
    """Create a game service instance for testing."""
    service = GameService()
    await service.initialize()
    yield service
    await service.cleanup()


@pytest.fixture
async def game_engine() -> AsyncGenerator[GameEngineService, None]:
    """Create a game engine instance for testing."""
    engine = GameEngineService()
    await engine.initialize()
    yield engine
    await engine.cleanup()


@pytest.fixture
async def cache_service() -> AsyncGenerator[CacheService, None]:
    """Create a cache service instance for testing."""
    service = CacheService()
    await service.initialize()
    yield service
    await service.cleanup()


@pytest.fixture
def sample_game_create() -> GameCreate:
    """Create a sample game creation request."""
    return GameCreate(
        players=[
            PlayerCreate(name="Alice", color=PlayerColor.RED),
            PlayerCreate(name="Bob", color=PlayerColor.BLUE),
            PlayerCreate(name="Charlie", color=PlayerColor.GREEN),
            PlayerCreate(name="Diana", color=PlayerColor.YELLOW),
        ],
        settings={
            "animation_speed": "normal",
            "sound_enabled": True,
            "auto_move_single_piece": False
        }
    )


@pytest.fixture
def sample_two_player_game() -> GameCreate:
    """Create a sample two-player game."""
    return GameCreate(
        players=[
            PlayerCreate(name="Player1", color=PlayerColor.RED),
            PlayerCreate(name="Player2", color=PlayerColor.BLUE),
        ]
    )


@pytest.fixture
def auth_headers() -> dict:
    """Create authentication headers for testing."""
    return {
        "Authorization": "Bearer test_token"
    }


@pytest.fixture
def invalid_auth_headers() -> dict:
    """Create invalid authentication headers for testing."""
    return {
        "Authorization": "Bearer invalid_token"
    }


@pytest.fixture
def expired_auth_headers() -> dict:
    """Create expired authentication headers for testing."""
    return {
        "Authorization": "Bearer expired"
    }


# Utility functions for tests
class TestDataFactory:
    """Factory for creating test data."""

    @staticmethod
    def create_game_data(player_count: int = 4) -> GameCreate:
        """Create game data with specified number of players."""
        colors = [PlayerColor.RED, PlayerColor.BLUE, PlayerColor.GREEN, PlayerColor.YELLOW]
        players = [
            PlayerCreate(name=f"Player{i+1}", color=colors[i])
            for i in range(player_count)
        ]
        return GameCreate(players=players)

    @staticmethod
    def create_player_data(name: str = None, color: PlayerColor = None) -> PlayerCreate:
        """Create player data."""
        return PlayerCreate(
            name=name or f"Player_{uuid4().hex[:8]}",
            color=color or PlayerColor.RED
        )


@pytest.fixture
def test_data_factory() -> TestDataFactory:
    """Provide test data factory."""
    return TestDataFactory()


# Mock classes for testing
class MockUser:
    """Mock user for authentication testing."""

    def __init__(self, id=None, username="test_user", email="test@example.com"):
        self.id = id or uuid4()
        self.username = username
        self.email = email


@pytest.fixture
def mock_user() -> MockUser:
    """Create a mock user for testing."""
    return MockUser()


# Database fixtures (for when database integration is added)
@pytest.fixture
async def database_session():
    """Create a database session for testing."""
    # When database is integrated, this would create a test session
    # For now, just return None
    yield None


# WebSocket fixtures
@pytest.fixture
def websocket_client():
    """Create a WebSocket client for testing."""
    # When WebSocket testing is needed
    pass


# Performance testing fixtures
@pytest.fixture
def performance_monitor():
    """Create a performance monitor for testing."""
    class PerformanceMonitor:
        def __init__(self):
            self.metrics = {}

        def record_metric(self, name: str, value: float):
            if name not in self.metrics:
                self.metrics[name] = []
            self.metrics[name].append(value)

        def get_average(self, name: str) -> float:
            if name not in self.metrics:
                return 0.0
            return sum(self.metrics[name]) / len(self.metrics[name])

        def reset(self):
            self.metrics.clear()

    return PerformanceMonitor()


# Test markers
def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "performance: marks tests as performance tests"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow running"
    )
    config.addinivalue_line(
        "markers", "websocket: marks tests as WebSocket tests"
    )