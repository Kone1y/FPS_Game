# main.py
import sys
import math
import pygame
from game.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, FOV,
    PLAYER_MAX_HP, MINIMAP_SCALE,
)
from game.game import Game
from game.renderer import Renderer


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("FPS Raycaster")
    clock = pygame.time.Clock()

    game = Game()
    renderer = Renderer(screen)

    mouse_captured = False

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if mouse_captured:
                        pygame.mouse.set_visible(True)
                        pygame.event.set_grab(False)
                        mouse_captured = False
                    else:
                        running = False
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if game.state == Game.READY:
                        game.start()
                        pygame.mouse.set_visible(False)
                        pygame.event.set_grab(True)
                        mouse_captured = True
                    elif game.state in (Game.GAME_OVER, Game.LEVEL_CLEAR):
                        game.start()
                    elif game.state == Game.PLAYING:
                        pass
                elif game.state == Game.PLAYING and event.key == pygame.K_r:
                    game.start()

        # 鼠标视角旋转
        if mouse_captured:
            dx, dy = pygame.mouse.get_rel()
            game.player.rotate(-dx * 0.003)

        # WASD 移动
        if game.state == Game.PLAYING:
            game_map = game.raycaster.map
            keys = pygame.key.get_pressed()
            fwd = 0.0
            strafe = 0.0
            move_speed = 3.0 * dt
            if keys[pygame.K_w]:
                fwd = move_speed
            if keys[pygame.K_s]:
                fwd = -move_speed
            if keys[pygame.K_a]:
                strafe = -move_speed
            if keys[pygame.K_d]:
                strafe = move_speed
            if fwd != 0 or strafe != 0:
                game.player.try_move(game_map, fwd, strafe)

            # 鼠标左键射击
            mouse_buttons = pygame.mouse.get_pressed()
            if mouse_buttons[0] and game.weapon.can_shoot():
                result = game.weapon.shoot()
                if result:
                    hit_enemy = game.weapon.check_hit(
                        game.player.x, game.player.y, game.player.angle,
                        game.enemies
                    )
                    if hit_enemy:
                        hit_enemy.take_damage(34)
                        game.audio.play("shoot_hit")
                    else:
                        game.audio.play("shoot_miss")

            game.update(dt)

        # 渲染
        if game.raycaster and game.player:
            renderer.render_scene(
                game.raycaster.cast_fov(
                    game.player.x, game.player.y, game.player.angle, SCREEN_WIDTH
                ),
                game.player.angle,
                game.enemies,
            )

            renderer.render_enemies(
                game.enemies,
                game.player.x, game.player.y, game.player.angle,
            )

            renderer.render_hud(
                game.player.hp, PLAYER_MAX_HP,
                game.weapon.ammo, game.score,
                game.level + 1,
            )

            game_map = game.raycaster.map
            map_size = len(game_map) * MINIMAP_SCALE
            renderer.render_minimap(game_map, game.player, game.enemies, map_size)

        if game.state == Game.READY:
            font = pygame.font.SysFont(None, 48)
            text = font.render("Press ENTER to Start", True, (255, 255, 255))
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            screen.blit(text, rect)
            sub_font = pygame.font.SysFont(None, 28)
            sub = sub_font.render("WASD: Move | Mouse: Look | Click: Shoot | ESC: Menu", True, (200, 200, 200))
            screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)))

        elif game.state == Game.GAME_OVER:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            font = pygame.font.SysFont(None, 64)
            text = font.render("GAME OVER", True, (200, 50, 50))
            screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)))
            sub = pygame.font.SysFont(None, 28)
            sc = sub.render(f"Score: {game.score}", True, (255, 255, 255))
            screen.blit(sc, sc.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)))
            rt = sub.render("Press ENTER to Retry", True, (200, 200, 200))
            screen.blit(rt, rt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)))

        elif game.state == Game.LEVEL_CLEAR:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            font = pygame.font.SysFont(None, 56)
            text = font.render(f"Level {game.level + 1} Clear!", True, (50, 200, 50))
            screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)))
            sub = pygame.font.SysFont(None, 28)
            sc = sub.render(f"Score: {game.score}", True, (255, 255, 255))
            screen.blit(sc, sc.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)))
            rt = sub.render("Press ENTER for next level", True, (200, 200, 200))
            screen.blit(rt, rt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)))

        pygame.display.flip()

    pygame.quit()
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(False)


if __name__ == "__main__":
    main()
