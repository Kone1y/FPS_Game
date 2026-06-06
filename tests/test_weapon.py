# tests/test_weapon.py
import math
import pytest
from game.weapon import Weapon
from game.constants import SHOOT_RANGE, SHOOT_COOLDOWN, MAX_AMMO, SHOOT_DAMAGE


class TestWeaponInit:
    def test_full_ammo(self):
        weapon = Weapon()
        assert weapon.ammo == MAX_AMMO

    def test_ready_to_shoot(self):
        weapon = Weapon()
        assert weapon.can_shoot() is True


class TestWeaponShoot:
    def test_shoot_decreases_ammo(self):
        weapon = Weapon()
        weapon.shoot()
        assert weapon.ammo == MAX_AMMO - 1

    def test_no_ammo_blocks_shoot(self):
        weapon = Weapon()
        weapon.ammo = 0
        result = weapon.shoot()
        assert result is None

    def test_cooldown_after_shoot(self):
        weapon = Weapon()
        weapon.shoot()
        assert weapon.can_shoot() is False


class TestWeaponCooldown:
    def test_cooldown_decreases(self):
        weapon = Weapon()
        weapon.shoot()
        weapon.update(0.1)
        assert weapon.can_shoot() is False
        weapon.update(SHOOT_COOLDOWN)
        assert weapon.can_shoot() is True


class TestWeaponHitDetection:
    def test_hit_enemy_in_range(self):
        weapon = Weapon()
        from game.enemy import Enemy
        e = Enemy(3.0, 1.5)
        enemies = [e]
        hit = weapon.check_hit(2.0, 1.5, 0.0, enemies)
        assert hit is e

    def test_miss_enemy_out_of_range(self):
        weapon = Weapon()
        from game.enemy import Enemy
        enemies = [Enemy(10.0, 10.0)]
        hit = weapon.check_hit(1.0, 1.0, 0.0, enemies)
        assert hit is None

    def test_miss_enemy_off_angle(self):
        weapon = Weapon()
        from game.enemy import Enemy
        enemies = [Enemy(2.0, 3.0)]
        hit = weapon.check_hit(2.0, 1.5, 0.0, enemies)
        assert hit is None
