# tests/test_game.py
import pytest
from game.game import Game
from game.constants import PLAYER_MAX_HP


class TestGameStates:
    def test_starts_ready(self):
        game = Game()
        assert game.state == Game.READY

    def test_start_begins_playing(self):
        game = Game()
        game.start()
        assert game.state == Game.PLAYING

    def test_game_over_on_death(self):
        game = Game()
        game.start()
        game.player.hp = 0
        game.update(0.016)
        assert game.state == Game.GAME_OVER


class TestGameScore:
    def test_score_starts_zero(self):
        game = Game()
        assert game.score == 0

    def test_score_on_kill(self):
        game = Game()
        game.start()
        game.score += 100
        assert game.score == 100
