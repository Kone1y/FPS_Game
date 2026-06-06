# game/renderer.py
import math
import pygame
from game.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FOV,
    CEILING_COLOR, FLOOR_COLOR, BLACK, WHITE,
    WALL_COLORS, WALL_DARK_FACTOR,
    MINIMAP_SCALE, MINIMAP_BORDER,
    MINIMAP_PLAYER_COLOR, MINIMAP_ENEMY_COLOR,
    MINIMAP_PLAYER_DIR_LEN,
    HP_BAR_WIDTH, HP_BAR_HEIGHT, HP_BAR_COLOR, HP_BAR_LOW_COLOR,
    HP_BAR_BG, AMMO_COLOR, SCORE_COLOR, WAVE_COLOR,
    CROSSHAIR_COLOR, CROSSHAIR_SIZE,
)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.half_height = SCREEN_HEIGHT // 2
        self.z_buffer = [float('inf')] * SCREEN_WIDTH
        self.font = pygame.font.SysFont(None, 28)
        self.small_font = pygame.font.SysFont(None, 22)

    def render_scene(self, ray_results, player_angle, enemies):
        z_buffer = self.z_buffer

        # 绘制天花板和地板
        for x in range(SCREEN_WIDTH):
            pygame.draw.line(self.screen, CEILING_COLOR, (x, 0), (x, self.half_height - 1))
            pygame.draw.line(self.screen, FLOOR_COLOR, (x, self.half_height), (x, SCREEN_HEIGHT - 1))

        # 绘制墙壁（逐列）
        for x in range(SCREEN_WIDTH):
            perp_dist, side, wall_type = ray_results[x]
            z_buffer[x] = perp_dist

            if perp_dist > 0.001:
                line_height = int(SCREEN_HEIGHT / perp_dist)
            else:
                line_height = SCREEN_HEIGHT

            draw_start = max(0, self.half_height - line_height // 2)
            draw_end = min(SCREEN_HEIGHT, self.half_height + line_height // 2)

            color = WALL_COLORS.get(wall_type, (128, 128, 128))
            if side == 1:
                color = tuple(int(c * WALL_DARK_FACTOR) for c in color)

            pygame.draw.line(self.screen, color, (x, draw_start), (x, draw_end))

        # 绘制敌人（按距离排序，远到近）
        self._render_enemies(enemies, player_angle, z_buffer)

        # 绘制准星
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        half = CROSSHAIR_SIZE // 2
        pygame.draw.line(self.screen, CROSSHAIR_COLOR, (cx - half, cy), (cx + half, cy), 2)
        pygame.draw.line(self.screen, CROSSHAIR_COLOR, (cx, cy - half), (cx, cy + half), 2)
        pygame.draw.circle(self.screen, CROSSHAIR_COLOR, (cx, cy), 2)

    def _render_enemies(self, enemies, player_angle, z_buffer):
        sprite_list = []
        for enemy in enemies:
            dx = enemy.x - player_angle
            dy = enemy.y - player_angle
            # 注意：这里实际需要 player 的 x, y，不是 angle
            # 将通过 game 对象获取
            pass

        # 按距离从远到近排序后绘制（先绘制远的，近的覆盖远的）
        sprite_list.sort(key=lambda s: s[0], reverse=True)

        for dist, sx, size, enemy in sprite_list:
            top = self.half_height - size // 2
            visible = False
            for check_x in range(max(0, sx - size // 2), min(SCREEN_WIDTH, sx + size // 2)):
                if z_buffer[check_x] > dist:
                    visible = True
                    break

            if visible:
                rect = pygame.Rect(sx - size // 2, top, size, size)
                pygame.draw.rect(self.screen, enemy.color, rect)
                eye_y = top + size // 3
                eye_size = max(2, size // 6)
                pygame.draw.circle(self.screen, WHITE, (sx - size // 4, eye_y), eye_size)
                pygame.draw.circle(self.screen, WHITE, (sx + size // 4, eye_y), eye_size)

    def render_enemies(self, enemies, player_x, player_y, player_angle):
        z_buffer = self.z_buffer
        sprite_list = []

        for enemy in enemies:
            dx = enemy.x - player_x
            dy = enemy.y - player_y
            dist = math.sqrt(dx * dx + dy * dy)

            angle = math.atan2(dy, dx) - player_angle
            while angle < -math.pi:
                angle += 2 * math.pi
            while angle > math.pi:
                angle -= 2 * math.pi

            if abs(angle) > FOV / 2 + 0.3:
                continue

            screen_x = int(SCREEN_WIDTH / 2 + angle / (FOV / 2) * SCREEN_WIDTH / 2)
            sprite_size = int(min(SCREEN_HEIGHT * 0.4, 60 / max(dist, 0.1)))
            sprite_list.append((dist, screen_x, sprite_size, enemy))

        sprite_list.sort(key=lambda s: s[0], reverse=True)

        for dist, sx, size, enemy in sprite_list:
            top = self.half_height - size // 2
            visible = False
            for check_x in range(max(0, sx - size // 2), min(SCREEN_WIDTH, sx + size // 2)):
                if z_buffer[check_x] > dist:
                    visible = True
                    break

            if visible:
                rect = pygame.Rect(sx - size // 2, top, size, size)
                pygame.draw.rect(self.screen, enemy.color, rect)
                eye_y = top + size // 3
                eye_size = max(2, size // 6)
                pygame.draw.circle(self.screen, WHITE, (sx - size // 4, eye_y), eye_size)
                pygame.draw.circle(self.screen, WHITE, (sx + size // 4, eye_y), eye_size)

    def render_hud(self, hp, max_hp, ammo, score, wave):
        bar_x, bar_y = 10, 10
        pygame.draw.rect(self.screen, HP_BAR_BG, (bar_x, bar_y, HP_BAR_WIDTH, HP_BAR_HEIGHT))
        hp_width = int(HP_BAR_WIDTH * hp / max_hp)
        color = HP_BAR_COLOR if hp > 30 else HP_BAR_LOW_COLOR
        pygame.draw.rect(self.screen, color, (bar_x, bar_y, hp_width, HP_BAR_HEIGHT))
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, HP_BAR_WIDTH, HP_BAR_HEIGHT), 1)
        hp_text = self.small_font.render("HP", True, WHITE)
        self.screen.blit(hp_text, (bar_x + 4, bar_y + 1))

        ammo_text = self.font.render(f"Ammo: {ammo}", True, AMMO_COLOR)
        self.screen.blit(ammo_text, (bar_x, bar_y + HP_BAR_HEIGHT + 8))

        score_text = self.font.render(f"Score: {score}", True, SCORE_COLOR)
        self.screen.blit(score_text, (10, SCREEN_HEIGHT - 30))
        wave_text = self.small_font.render(f"Wave: {wave}", True, WAVE_COLOR)
        self.screen.blit(wave_text, (10, SCREEN_HEIGHT - 55))

    def render_minimap(self, game_map, player, enemies, size, offset_x=SCREEN_WIDTH - 130, offset_y=10):
        bg_rect = pygame.Rect(
            offset_x - MINIMAP_BORDER, offset_y - MINIMAP_BORDER,
            size + MINIMAP_BORDER * 2, size + MINIMAP_BORDER * 2,
        )
        overlay = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, bg_rect.topleft)

        for y, row in enumerate(game_map):
            for x, cell in enumerate(row):
                if cell > 0:
                    px = offset_x + x * MINIMAP_SCALE
                    py = offset_y + y * MINIMAP_SCALE
                    color = WALL_COLORS.get(cell, (128, 128, 128))
                    pygame.draw.rect(self.screen, color, (px, py, MINIMAP_SCALE - 1, MINIMAP_SCALE - 1))

        px = offset_x + int(player.x) * MINIMAP_SCALE
        py = offset_y + int(player.y) * MINIMAP_SCALE
        pygame.draw.circle(self.screen, MINIMAP_PLAYER_COLOR, (px, py), 3)
        end_x = px + int(math.cos(player.angle) * MINIMAP_PLAYER_DIR_LEN)
        end_y = py + int(math.sin(player.angle) * MINIMAP_PLAYER_DIR_LEN)
        pygame.draw.line(self.screen, MINIMAP_PLAYER_COLOR, (px, py), (end_x, end_y), 1)

        for enemy in enemies:
            ex = offset_x + int(enemy.x) * MINIMAP_SCALE
            ey = offset_y + int(enemy.y) * MINIMAP_SCALE
            pygame.draw.circle(self.screen, MINIMAP_ENEMY_COLOR, (ex, ey), 2)
