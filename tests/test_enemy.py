# tests/test_enemy.py
import math
import pytest
from game.enemy import Enemy
from game.constants import ENEMY_SPEED, ENEMY_HP, ENEMY_RADIUS


class TestEnemyInit:
    def test_enemy_has_position(self):
        enemy = Enemy(5.0, 3.0)
        assert enemy.x == 5.0
        assert enemy.y == 3.0

    def test_enemy_has_hp(self):
        enemy = Enemy(5.0, 3.0)
        assert enemy.hp == ENEMY_HP

    def test_enemy_has_color(self):
        enemy = Enemy(5.0, 3.0)
        assert enemy.color is not None


class TestEnemyAI:
    def test_chases_player(self):
        enemy = Enemy(5.0, 3.0)
        player_x, player_y = 8.0, 3.0
        enemy.update(player_x, player_y, 1.0, [])
        assert math.hypot(enemy.x - player_x, enemy.y - player_y) < 5.0

    def test_does_not_overlap_player(self):
        enemy = Enemy(5.0, 3.0)
        enemy.update(8.0, 3.0, 1.0, [])
        assert math.hypot(enemy.x - 8.0, enemy.y - 3.0) > ENEMY_RADIUS


class TestEnemyDamage:
    def test_take_damage(self):
        enemy = Enemy(5.0, 3.0)
        enemy.take_damage(1)
        assert enemy.hp == ENEMY_HP - 1

    def test_dies_at_zero_hp(self):
        enemy = Enemy(5.0, 3.0)
        enemy.take_damage(ENEMY_HP)
        assert enemy.is_dead()

    def test_does_not_shoot_when_far(self):
        enemy = Enemy(1.0, 1.0)
        enemy.update(10.0, 10.0, 1.0, [])
        bullet = enemy.try_shoot(10.0, 10.0)
        assert bullet is None

    def test_shoots_when_close(self):
        enemy = Enemy(5.0, 3.0)
        enemy.update(6.0, 3.0, 1.0, [])
        enemy.shoot_timer = 0
        bullet = enemy.try_shoot(6.0, 3.0)
        assert bullet is not None
