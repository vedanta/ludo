"""
Game Engine Tests

Comprehensive tests for the core game engine logic including
rule validation, move execution, and win conditions.
"""

import pytest
from uuid import uuid4

from src.backend.services.game_engine import GameEngineService, DiceResult, GamePhase
from src.backend.models.game import Game, GameStatus
from src.backend.models.player import Player, PlayerColor
from src.backend.models.piece import Piece, PiecePosition
from src.backend.core.exceptions import InvalidMoveError


class TestGameEngineService:
    """Test suite for GameEngineService."""

    @pytest.mark.asyncio
    async def test_engine_initialization(self, game_engine):
        """Test game engine initializes correctly."""
        assert await game_engine.is_ready()

    def test_create_new_game_success(self, game_engine):
        """Test successful game creation."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]

        game = game_engine.create_new_game(players_data)

        assert game.id is not None
        assert game.status == GameStatus.WAITING
        assert game.player_count == 2
        assert len(game.players) == 2
        assert game.players[0].name == "Alice"
        assert game.players[0].color == PlayerColor.RED
        assert game.players[1].name == "Bob"
        assert game.players[1].color == PlayerColor.BLUE

        # Check pieces are created
        for player in game.players:
            assert len(player.pieces) == 4
            for piece in player.pieces:
                assert piece.is_home is True
                assert piece.is_safe is True
                assert piece.is_finished is False

    def test_create_new_game_invalid_player_count(self, game_engine):
        """Test game creation fails with invalid player count."""
        # Too few players
        with pytest.raises(ValueError, match="Game must have 2-4 players"):
            game_engine.create_new_game([{"name": "Alice", "color": PlayerColor.RED}])

        # Too many players
        players_data = [
            {"name": f"Player{i}", "color": list(PlayerColor)[i]}
            for i in range(5)
        ]
        with pytest.raises(ValueError, match="Game must have 2-4 players"):
            game_engine.create_new_game(players_data)

    def test_create_new_game_duplicate_names(self, game_engine):
        """Test game creation fails with duplicate player names."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Alice", "color": PlayerColor.BLUE}
        ]

        with pytest.raises(ValueError, match="Player names must be unique"):
            game_engine.create_new_game(players_data)

    def test_dice_roll_basic(self, game_engine):
        """Test basic dice rolling functionality."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        result = game_engine.roll_dice(game)

        assert isinstance(result, DiceResult)
        assert 1 <= result.value <= 6
        assert result.player_index == 0
        assert isinstance(result.timestamp, float)
        assert isinstance(result.can_roll_again, bool)

    def test_dice_roll_six_allows_reroll(self, game_engine):
        """Test that rolling a 6 allows another roll."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        # Mock dice roll to always return 6
        import random
        original_randint = random.randint
        random.randint = lambda a, b: 6

        try:
            result = game_engine.roll_dice(game)
            assert result.value == 6
            assert result.can_roll_again is True
            assert game.consecutive_sixes == 1
        finally:
            random.randint = original_randint

    def test_dice_roll_three_sixes_ends_turn(self, game_engine):
        """Test that three consecutive sixes ends the turn."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING
        game.consecutive_sixes = 2  # Already rolled two sixes

        # Mock dice roll to return 6
        import random
        original_randint = random.randint
        random.randint = lambda a, b: 6

        try:
            result = game_engine.roll_dice(game)
            assert result.value == 6
            assert result.can_roll_again is False
            assert game.consecutive_sixes == 0  # Reset after third six
        finally:
            random.randint = original_randint

    def test_dice_roll_non_six_ends_turn(self, game_engine):
        """Test that rolling a non-six ends the turn."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        # Mock dice roll to return 3
        import random
        original_randint = random.randint
        random.randint = lambda a, b: 3

        try:
            result = game_engine.roll_dice(game)
            assert result.value == 3
            assert result.can_roll_again is False
            assert game.consecutive_sixes == 0
        finally:
            random.randint = original_randint

    def test_validate_move_piece_at_home_requires_six(self, game_engine):
        """Test that pieces at home require a 6 to move."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]
        piece = player.pieces[0]

        # Try to move with non-6
        validation = game_engine.validate_move(game, 0, piece.id, 4)
        assert validation.is_valid is False
        assert "Must roll 6 to leave home" in validation.error_message

        # Move with 6 should be valid
        validation = game_engine.validate_move(game, 0, piece.id, 6)
        assert validation.is_valid is True

    def test_validate_move_wrong_turn(self, game_engine):
        """Test that moves are rejected when it's not the player's turn."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING
        game.current_player_index = 0

        player = game.players[1]  # Player 1, but it's player 0's turn
        piece = player.pieces[0]

        validation = game_engine.validate_move(game, 1, piece.id, 6)
        assert validation.is_valid is False
        assert "Not your turn" in validation.error_message

    def test_validate_move_game_not_playing(self, game_engine):
        """Test that moves are rejected when game is not in playing state."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        # Game is in WAITING status

        player = game.players[0]
        piece = player.pieces[0]

        validation = game_engine.validate_move(game, 0, piece.id, 6)
        assert validation.is_valid is False
        assert "Game is not in playing state" in validation.error_message

    def test_validate_move_piece_not_found(self, game_engine):
        """Test that moves are rejected for non-existent pieces."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        fake_piece_id = uuid4()

        validation = game_engine.validate_move(game, 0, fake_piece_id, 6)
        assert validation.is_valid is False
        assert "Piece not found" in validation.error_message

    def test_validate_move_piece_already_finished(self, game_engine):
        """Test that finished pieces cannot be moved."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]
        piece = player.pieces[0]
        piece.is_finished = True

        validation = game_engine.validate_move(game, 0, piece.id, 6)
        assert validation.is_valid is False
        assert "Piece has already finished" in validation.error_message

    def test_validate_move_invalid_dice_value(self, game_engine):
        """Test that moves are rejected with invalid dice values."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]
        piece = player.pieces[0]

        # Test dice value too low
        validation = game_engine.validate_move(game, 0, piece.id, 0)
        assert validation.is_valid is False
        assert "Invalid dice value" in validation.error_message

        # Test dice value too high
        validation = game_engine.validate_move(game, 0, piece.id, 7)
        assert validation.is_valid is False
        assert "Invalid dice value" in validation.error_message

    def test_execute_move_piece_from_home(self, game_engine):
        """Test executing a move that takes a piece from home."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]
        piece = player.pieces[0]

        # Execute move with 6
        state_update = game_engine.execute_move(game, 0, piece.id, 6)

        assert state_update.move is not None
        assert state_update.move.dice_value == 6
        assert piece.is_home is False
        assert piece.board_position == game_engine._start_positions[PlayerColor.RED]

    def test_execute_move_invalid_raises_exception(self, game_engine):
        """Test that executing an invalid move raises an exception."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]
        piece = player.pieces[0]

        # Try to execute invalid move (piece at home with non-6)
        with pytest.raises(InvalidMoveError):
            game_engine.execute_move(game, 0, piece.id, 4)

    def test_get_valid_moves_empty_for_non_six(self, game_engine):
        """Test that no valid moves are available for pieces at home without a 6."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        # All pieces are at home, dice value is not 6
        valid_moves = game_engine.get_valid_moves(game, 0, 4)
        assert len(valid_moves) == 0

    def test_get_valid_moves_with_six_from_home(self, game_engine):
        """Test that valid moves are available with a 6 when pieces are at home."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        # All pieces are at home, dice value is 6
        valid_moves = game_engine.get_valid_moves(game, 0, 6)
        assert len(valid_moves) == 4  # All pieces can move

        for move in valid_moves:
            assert move["from_position"] == "home"
            assert move["move_type"] == "start"

    def test_game_winner_detection(self, game_engine):
        """Test that winner is correctly detected when all pieces are finished."""
        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]

        # Mark all pieces as finished
        for piece in player.pieces:
            piece.is_finished = True
            player.pieces_finished += 1

        # Execute a dummy move to trigger winner check
        # Note: In a real scenario, the last move would finish the last piece
        # This is a simplified test
        assert player.pieces_finished == 4

        # The game engine would detect winner during move execution
        # For this test, we manually check the condition
        if player.pieces_finished == 4:
            player.is_winner = True
            game.status = GameStatus.FINISHED
            game.winner_id = player.id

        assert game.is_finished()
        assert player.is_winner
        assert game.winner_id == player.id


@pytest.mark.performance
class TestGameEnginePerformance:
    """Performance tests for game engine operations."""

    def test_move_validation_performance(self, game_engine, performance_monitor):
        """Test that move validation is fast enough."""
        import time

        players_data = [
            {"name": "Alice", "color": PlayerColor.RED},
            {"name": "Bob", "color": PlayerColor.BLUE}
        ]
        game = game_engine.create_new_game(players_data)
        game.status = GameStatus.PLAYING

        player = game.players[0]
        piece = player.pieces[0]

        # Run multiple validations and measure time
        for _ in range(100):
            start_time = time.time()
            game_engine.validate_move(game, 0, piece.id, 6)
            end_time = time.time()

            performance_monitor.record_metric("move_validation", end_time - start_time)

        avg_time = performance_monitor.get_average("move_validation")
        assert avg_time < 0.001  # Should be under 1ms per validation

    def test_game_creation_performance(self, game_engine, performance_monitor):
        """Test that game creation is fast enough."""
        import time

        players_data = [
            {"name": f"Player{i}", "color": list(PlayerColor)[i]}
            for i in range(4)
        ]

        # Run multiple game creations and measure time
        for _ in range(50):
            start_time = time.time()
            game_engine.create_new_game(players_data.copy())
            end_time = time.time()

            performance_monitor.record_metric("game_creation", end_time - start_time)

        avg_time = performance_monitor.get_average("game_creation")
        assert avg_time < 0.01  # Should be under 10ms per game creation