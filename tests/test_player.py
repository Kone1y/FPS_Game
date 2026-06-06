# tests/test_player.py
import math
import pytest
from game.player import Player
from game.constants import PLAYER_MOVE_SPEED, PLAYER_RADIUS, PLAYER_MAX_HP


class TestPlayerInit:
    def test_player_starts_at_spawn(self):
        player = Player(1.5, 1.5, 0.0)
        assert player.x == 1.5
        assert player.y == 1.5
        assert player.angle == 0.0

    def test_player_has_max_hp(self):
        player = Player(1.5, 1.5, 0.0)
        assert player.hp == PLAYER_MAX_HP


class TestPlayerMove:
    def test_move_forward(self):
        player = Player(5.5, 5.5, 0.0)
        player.move_forward(0.1)
        assert player.x == pytest.approx(5.6, abs=0.01)
        assert player.y == pytest.approx(5.5, abs=0.01)

    def test_move_strafe_left(self):
        player = Player(5.5, 5.5, 0.0)
        player.strafe(-0.1)
        # angle=0 -> strafe 方向是 (cos(pi/2), sin(pi/2)) = (0, 1), -strafe -> y 减少
        assert player.y == pytest.approx(5.5 - 0.1, abs=0.01)

    def test_rotate_right(self):
        player = Player(5.5, 5.5, 0.0)
        player.rotate(1.0)
        assert player.angle == 1.0

    def test_rotate_wraps_pi(self):
        player = Player(5.5, 5.5, math.pi)
        player.rotate(0.5)
        # rotate wraps to [-pi, pi) range: pi + 0.5 -> -(pi - 0.5)
        assert abs(player.angle) < math.pi
        assert player.angle == pytest.approx(-(math.pi - 0.5), abs=0.01)

    def test_rotate_wraps_negative(self):
        player = Player(5.5, 5.5, -math.pi)
        player.rotate(-0.5)
        # rotate wraps to [-pi, pi) range: -pi - 0.5 -> +(pi - 0.5)
        assert abs(player.angle) < math.pi
        assert player.angle == pytest.approx(math.pi - 0.5, abs=0.01)


class TestPlayerCollision:
    def test_blocks_wall_movement(self):
        player = Player(1.5, 1.5, 0.0)
        game_map = [[1]*16 for _ in range(16)]
        can_move = player.try_move(game_map, 0.5, 0)
        assert can_move is False

    def test_allows_open_movement(self):
        player = Player(5.5, 5.5, 0.0)
        game_map = [[0]*16 for _ in range(16)]
        can_move = player.try_move(game_map, 0.5, 0)
        assert can_move is True


class TestPlayerDamage:
    def test_take_damage(self):
        player = Player(5.5, 5.5, 0.0)
        player.take_damage(20)
        assert player.hp == PLAYER_MAX_HP - 20

    def test_clamp_hp_at_zero(self):
        player = Player(5.5, 5.5, 0.0)
        player.take_damage(200)
        assert player.hp == 0

    def test_is_dead(self):
        player = Player(5.5, 5.5, 0.0)
        assert player.is_dead() is False
        player.take_damage(PLAYER_MAX_HP)
        assert player.is_dead() is True
