"""EnemyObstacle: active actor that patrols or chases. Hollow Knight / Silksong style."""

from __future__ import annotations

import math

import pygame

from ..config import VIRTUAL_SIZE
from .base import Obstacle, ObstacleKind


class EnemyObstacle(Obstacle):
    """An enemy that moves along a path or chases the player.

    Behaviour:
      - Patrols between two points when idle.
      - Switches to CHASE when player enters detection radius.
      - Deals contact damage; has a forgiving hitbox (slightly smaller than visual).
      - Telegraphs direction with a small "eye" or glow.
    """

    def __init__(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        patrol_start: tuple[float, float] | None = None,
        patrol_end: tuple[float, float] | None = None,
        speed: float = 80.0,
        chase_speed: float = 140.0,
        detection_radius: float = 300.0,
        damage: int = 1,
        colour: tuple[int, int, int] = (196, 94, 80),
    ) -> None:
        super().__init__(
            kind=ObstacleKind.ENEMY,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
            damage=damage,
            knockback=(120.0, -60.0),
        )
        self.patrol_start = patrol_start or (x, y)
        self.patrol_end = patrol_end or (x + w, y)
        self.speed = speed
        self.chase_speed = chase_speed
        self.detection_radius = detection_radius
        self.colour = colour
        self._t = 0.0
        self._direction = 1
        self.facing = 1  # 1 = right, -1 = left
        self.target: tuple[float, float] | None = None
        # Sub-pixel accumulators so slow movement isn't lost to int truncation.
        self._fx = float(x)
        self._fy = float(y)

    # ------------------------------------------------------------------
    # AI
    # ------------------------------------------------------------------
    def update(self, dt: float, player_pos: tuple[float, float] | None = None) -> None:
        super().update(dt)
        cx, cy = self.rect.center

        # Chase if player is within detection radius.
        was_chasing = self.target is not None
        if player_pos is not None:
            dx = player_pos[0] - cx
            dy = player_pos[1] - cy
            dist = math.hypot(dx, dy)
            if dist <= self.detection_radius:
                self.target = player_pos
            else:
                self.target = None
        # When chase ends, don't snap to the patrol line: resume patrol
        # from the nearest point on it so the enemy walks back smoothly.
        if was_chasing and self.target is None:
            sx, sy = self.patrol_start
            ex, ey = self.patrol_end
            seg_x, seg_y = ex - sx, ey - sy
            seg_len2 = seg_x * seg_x + seg_y * seg_y
            if seg_len2 > 0:
                # invert the cosine ease so the patrol position matches the
                # current position as closely as possible (no snap on transition)
                ratio = ((self._fx - sx) * seg_x + (self._fy - sy) * seg_y) / seg_len2
                ratio = max(0.0, min(1.0, ratio))
                # ease = 0.5 - 0.5*cos(pi*t)  =>  t = acos(1 - 2*ease)/pi
                ease = ratio
                self._t = max(0.0, min(1.0, math.acos(max(-1.0, min(1.0, 1.0 - 2.0 * ease))) / math.pi))
                self._direction = 1 if self._t < 0.5 else -1

        if self.target is not None:
            tx, ty = self.target
            dx, dy = tx - self._fx, ty - self._fy
            dist = math.hypot(dx, dy)
            if dist > 0:
                move = self.chase_speed * dt
                step_x = dx / dist * move
                step_y = dy / dist * move
                self._fx += step_x
                self._fy += step_y
                self.rect.x = round(self._fx)
                self.rect.y = round(self._fy)
                self.facing = 1 if dx > 0 else -1
            return

        # Patrol (ping-pong, same as PlatformObstacle).
        if self.patrol_start == self.patrol_end:
            return
        sx, sy = self.patrol_start
        ex, ey = self.patrol_end
        patrol_distance = math.hypot(ex - sx, ey - sy)
        if patrol_distance <= 0:
            return
        # speed is pixels per second; convert to normalized _t per frame.
        step_t = (dt * self.speed) / patrol_distance
        if self._direction > 0:
            self._t += step_t
            if self._t >= 1.0:
                self._t = 1.0
                self._direction = -1
        else:
            self._t -= step_t
            if self._t <= 0.0:
                self._t = 0.0
                self._direction = 1
        ease = 0.5 - 0.5 * math.cos(math.pi * self._t)
        nx = sx + (ex - sx) * ease
        ny = sy + (ey - sy) * ease
        self._fx = nx
        self._fy = ny
        self.rect.x = round(self._fx)
        self.rect.y = round(self._fy)
        self.facing = 1 if ex > sx else -1

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0,
             camera_y: float = 0.0) -> None:
        r = self.screen_rect(camera_x, camera_y)
        if r.right < -40 or r.left > VIRTUAL_SIZE[0] + 40:
            return
        # Body silhouette.
        pygame.draw.rect(surface, self.colour, r, border_radius=4)
        # Rim light so the silhouette reads against dark teal background.
        pygame.draw.rect(surface, (235, 229, 211), r, 1, border_radius=4)
        # Eye / facing indicator — tells player which way the enemy looks.
        eye_x = r.right - 8 if self.facing > 0 else r.left + 8
        eye_y = r.top + r.height // 3
        pygame.draw.circle(surface, (255, 255, 255), (eye_x, eye_y), 3)
        # Chase glow — red halo when targeting the player.
        if self.target is not None:
            glow = pygame.Surface((r.width + 20, r.height + 20), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (196, 94, 80, 60), glow.get_rect())
            surface.blit(glow, (r.left - 10, r.top - 10))
