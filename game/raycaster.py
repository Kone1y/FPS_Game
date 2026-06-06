# game/raycaster.py
import math
from game.constants import FOV


class Raycaster:
    def __init__(self, game_map):
        self.map = game_map
        self.max_distance = 20.0

    def cast(self, ox, oy, angle):
        """发射单条光线，返回 (距离, 面类型0=x/1=y, 墙壁值)"""
        ray_dx = math.cos(angle)
        ray_dy = math.sin(angle)

        map_x = int(ox)
        map_y = int(oy)

        delta_dist_x = abs(1.0 / ray_dx) if ray_dx != 0 else 1e30
        delta_dist_y = abs(1.0 / ray_dy) if ray_dy != 0 else 1e30

        if ray_dx < 0:
            step_x = -1
            side_dist_x = (ox - map_x) * delta_dist_x
        else:
            step_x = 1
            side_dist_x = (map_x + 1.0 - ox) * delta_dist_x

        if ray_dy < 0:
            step_y = -1
            side_dist_y = (oy - map_y) * delta_dist_y
        else:
            step_y = 1
            side_dist_y = (map_y + 1.0 - oy) * delta_dist_y

        hit = False
        side = 0
        perp_dist = self.max_distance
        wall_val = 0

        for _ in range(200):
            if side_dist_x < side_dist_y:
                side_dist_x += delta_dist_x
                map_x += step_x
                side = 0
            else:
                side_dist_y += delta_dist_y
                map_y += step_y
                side = 1

            if not (0 <= map_y < len(self.map) and 0 <= map_x < len(self.map[0])):
                perp_dist = self.max_distance
                break

            if self.map[map_y][map_x] > 0:
                wall_val = self.map[map_y][map_x]
                if side == 0:
                    perp_dist = side_dist_x - delta_dist_x
                else:
                    perp_dist = side_dist_y - delta_dist_y
                break

        return perp_dist, side, wall_val

    def cast_fov(self, ox, oy, angle, num_rays):
        """发射 FOV 内所有光线，返回 [(距离, side, 墙壁值), ...]"""
        half_fov = FOV / 2
        results = []
        for i in range(num_rays):
            camera_x = 2.0 * i / num_rays - 1.0
            ray_angle = angle + camera_x * half_fov
            results.append(self.cast(ox, oy, ray_angle))
        return results
