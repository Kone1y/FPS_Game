# game/player.py
import math
from game.constants import PLAYER_RADIUS, PLAYER_MAX_HP


class Player:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.angle = angle
        self.hp = PLAYER_MAX_HP

    def rotate(self, amount):
        self.angle += amount
        while self.angle > math.pi:
            self.angle -= 2 * math.pi
        while self.angle < -math.pi:
            self.angle += 2 * math.pi

    def move_forward(self, distance):
        dx = math.cos(self.angle) * distance
        dy = math.sin(self.angle) * distance
        self.x += dx
        self.y += dy

    def strafe(self, distance):
        dx = math.cos(self.angle + math.pi / 2) * distance
        dy = math.sin(self.angle + math.pi / 2) * distance
        self.x += dx
        self.y += dy

    def try_move(self, game_map, fwd, strafe):
        dx = math.cos(self.angle) * fwd + math.cos(self.angle + math.pi / 2) * strafe
        dy = math.sin(self.angle) * fwd + math.sin(self.angle + math.pi / 2) * strafe
        new_x = self.x + dx
        new_y = self.y + dy
        if self._collides(game_map, new_x, new_y):
            return False
        self.x = new_x
        self.y = new_y
        return True

    def _collides(self, game_map, x, y):
        r = PLAYER_RADIUS
        for check_x in [x - r, x + r]:
            for check_y in [y - r, y + r]:
                mx, my = int(check_x), int(check_y)
                if my < 0 or my >= len(game_map) or mx < 0 or mx >= len(game_map[0]):
                    return True
                if game_map[my][mx] > 0:
                    return True
        return False

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def is_dead(self):
        return self.hp <= 0
