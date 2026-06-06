# game/enemy.py
import math
import random
from game.constants import (
    ENEMY_RADIUS, ENEMY_SPEED, ENEMY_HP,
    ENEMY_SHOOT_RANGE, ENEMY_SHOOT_COOLDOWN, ENEMY_DAMAGE,
    ENEMY_DETECT_RANGE, ENEMY_SCORE,
)


class Enemy:
    COLORS = [(200, 60, 60), (180, 80, 40), (160, 60, 60)]

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = ENEMY_HP
        self.color = random.choice(self.COLORS)
        self.shoot_timer = random.uniform(0, ENEMY_SHOOT_COOLDOWN)

    def update(self, player_x, player_y, dt, game_map):
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist < ENEMY_DETECT_RANGE and dist > ENEMY_RADIUS:
            speed = ENEMY_SPEED * dt
            self.x += (dx / dist) * speed
            self.y += (dy / dist) * speed

        if self.shoot_timer > 0:
            self.shoot_timer -= dt

    def try_shoot(self, player_x, player_y):
        if self.shoot_timer > 0:
            return None
        dx = player_x - self.x
        dy = player_y - self.y
        if math.sqrt(dx * dx + dy * dy) > ENEMY_SHOOT_RANGE:
            return None
        self.shoot_timer = ENEMY_SHOOT_COOLDOWN
        angle = math.atan2(dy, dx)
        speed = 6.0
        return (self.x, self.y, math.cos(angle) * speed, math.sin(angle) * speed)

    def take_damage(self, amount):
        self.hp -= amount

    def is_dead(self):
        return self.hp <= 0

    def get_score(self):
        return ENEMY_SCORE
