# game/weapon.py
import math
from game.constants import (
    SHOOT_RANGE, SHOOT_COOLDOWN, MAX_AMMO, SHOOT_DAMAGE,
    WEAPON_SPREAD, ENEMY_RADIUS,
)


class Weapon:
    def __init__(self):
        self.ammo = MAX_AMMO
        self.cooldown_timer = 0.0

    def can_shoot(self):
        return self.ammo > 0 and self.cooldown_timer <= 0

    def shoot(self):
        if not self.can_shoot():
            return None
        self.ammo -= 1
        self.cooldown_timer = SHOOT_COOLDOWN
        return True

    def update(self, dt):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= dt

    def check_hit(self, player_x, player_y, player_angle, enemies):
        for enemy in enemies:
            if enemy.is_dead():
                continue
            dx = enemy.x - player_x
            dy = enemy.y - player_y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > SHOOT_RANGE:
                continue
            enemy_angle = math.atan2(dy, dx) - player_angle
            while enemy_angle < -math.pi:
                enemy_angle += 2 * math.pi
            while enemy_angle > math.pi:
                enemy_angle -= 2 * math.pi
            hit_width = math.atan2(ENEMY_RADIUS, dist) + WEAPON_SPREAD
            if abs(enemy_angle) < hit_width:
                return enemy
        return None
