# tests/test_raycaster.py
import math
import pytest
from game.raycaster import Raycaster
from game.constants import FOV


class TestRaycastBasic:
    def test_ray_hits_wall_directly(self):
        game_map = [
            [1, 1, 1, 1],
            [1, 0, 0, 1],
            [1, 0, 0, 1],
            [1, 1, 1, 1],
        ]
        rc = Raycaster(game_map)
        dist, side, wall = rc.cast(1.5, 1.5, 0.0)
        # player at x=1.5, wall at map[1][3]=1 (x=3), perpDist = 3.0-1.5 = 1.5
        assert dist == pytest.approx(1.5, abs=0.01)
        assert wall == 1

    def test_ray_hits_wall_at_angle(self):
        game_map = [
            [1, 1, 1, 1],
            [1, 0, 0, 1],
            [1, 0, 0, 1],
            [1, 1, 1, 1],
        ]
        rc = Raycaster(game_map)
        dist, side, wall = rc.cast(1.5, 1.5, math.pi / 4)
        assert dist > 0
        assert dist < 3.0
        assert wall == 1

    def test_ray_no_hit_in_open_area(self):
        game_map = [
            [0, 0, 0],
            [0, 0, 0],
            [0, 0, 0],
        ]
        rc = Raycaster(game_map)
        dist, side, wall = rc.cast(1.5, 1.5, 0.0)
        assert dist == pytest.approx(20.0, abs=0.1)

    def test_side_detection_x_wall(self):
        game_map = [
            [1, 1, 1, 1],
            [1, 0, 0, 1],
            [1, 0, 0, 1],
            [1, 1, 1, 1],
        ]
        rc = Raycaster(game_map)
        dist, side, wall = rc.cast(1.5, 1.5, 0.0)
        assert side == 0  # hit x-side wall face

    def test_side_detection_y_wall(self):
        game_map = [
            [1, 1, 1, 1],
            [1, 0, 0, 1],
            [1, 0, 0, 1],
            [1, 1, 1, 1],
        ]
        rc = Raycaster(game_map)
        dist, side, wall = rc.cast(1.5, 1.5, math.pi / 2)
        assert side == 1  # hit y-side wall face


class TestRaycastMultiType:
    def test_detects_wall_type(self):
        game_map = [
            [0, 0, 0, 0],
            [0, 0, 2, 0],
            [0, 0, 0, 0],
        ]
        rc = Raycaster(game_map)
        dist, side, wall = rc.cast(1.5, 1.5, 0.0)
        assert wall == 2
        assert dist > 0
