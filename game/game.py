# game/game.py
import math
from game.player import Player
from game.raycaster import Raycaster
from game.enemy import Enemy
from game.weapon import Weapon
from game.map import LEVELS, SPAWN_POINTS, ENEMY_SPAWN_POINTS, ENEMIES_PER_WAVE
from game.audio_manager import AudioManager


class Game:
    READY = 0
    PLAYING = 1
    GAME_OVER = 2
    LEVEL_CLEAR = 3

    def __init__(self):
        self.state = Game.READY
        self.player = None
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.raycaster = None
        self.weapon = Weapon()
        self.audio = AudioManager()
        self.score = 0
        self.level = 0
        self.wave = 0
        self.enemies_to_spawn = 0
        self.spawn_timer = 0.0
        self.total_enemies_killed = 0

    def start(self):
        self.state = Game.PLAYING
        self.reset_level()

    def reset_level(self):
        self.level %= len(LEVELS)
        game_map = LEVELS[self.level]
        self.raycaster = Raycaster(game_map)
        sx, sy = SPAWN_POINTS[self.level]
        self.player = Player(sx, sy, 0.0)
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.weapon = Weapon()
        self.wave = 0
        self.enemies_to_spawn = ENEMIES_PER_WAVE[self.level]
        self.spawn_timer = 0.0
        self.total_enemies_killed = 0

    def update(self, dt):
        if self.state != Game.PLAYING:
            return

        self.weapon.update(dt)

        # 生成敌人（波次）
        self.spawn_timer += dt
        spawn_interval = max(1.5, 3.0 - self.level * 0.3)
        if self.spawn_timer >= spawn_interval and self.enemies_to_spawn > 0 and len(self.enemies) < 8:
            self.spawn_timer = 0
            self.enemies_to_spawn -= 1
            sx, sy = ENEMY_SPAWN_POINTS[self.level][
                min(self.wave, len(ENEMY_SPAWN_POINTS[self.level]) - 1)
            ]
            self.enemies.append(Enemy(sx, sy))

        # 更新敌人
        game_map = LEVELS[self.level]
        for enemy in self.enemies:
            enemy.update(self.player.x, self.player.y, dt, game_map)
            bullet = enemy.try_shoot(self.player.x, self.player.y)
            if bullet:
                self.enemy_bullets.append(bullet)

        # 更新敌人子弹
        new_bullets = []
        for bx, by, bvx, bvy in self.enemy_bullets:
            nx = bx + bvx * dt
            ny = by + bvy * dt
            mx, my = int(nx), int(ny)
            if 0 <= my < len(game_map) and 0 <= mx < len(game_map[0]):
                if game_map[my][mx] == 0:
                    new_bullets.append((nx, ny, bvx, bvy))
        self.enemy_bullets = new_bullets

        # 敌人子弹击中玩家
        for bx, by, _, _ in self.enemy_bullets:
            dx = bx - self.player.x
            dy = by - self.player.y
            if math.sqrt(dx * dx + dy * dy) < 0.3:
                self.player.take_damage(10)
                self.audio.play("player_hit")

        # 清理死亡敌人
        new_enemies = []
        for enemy in self.enemies:
            if not enemy.is_dead():
                new_enemies.append(enemy)
            else:
                self.score += enemy.get_score()
                self.total_enemies_killed += 1
                self.audio.play("enemy_death")
        self.enemies = new_enemies

        # 检查关卡完成
        if self.enemies_to_spawn <= 0 and len(self.enemies) == 0:
            if self.level < len(LEVELS) - 1:
                self.level += 1
                self.reset_level()
                self.audio.play("level_clear")
            else:
                self.state = Game.LEVEL_CLEAR

        # 检查玩家死亡
        if self.player.is_dead():
            self.state = Game.GAME_OVER
            self.audio.play("game_over")
