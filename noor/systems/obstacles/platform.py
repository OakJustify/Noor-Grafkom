"""PlatformObstacle: walkable surface, optionally moving. Silksong-style precision."""

from __future__ import annotations

import math

import pygame

from ..config import VIRTUAL_SIZE
from .base import Obstacle, ObstacleKind


class PlatformObstacle(Obstacle):
    """A platform the player can stand on and jump through from below.

    Behaviour:
      - One-way: solid from top, passable from bottom (configurable).
      - Optional horizontal patrol between two points (Silksong precision).
      - Rim light on top so the walkable edge is always readable.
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
        speed: float = 60.0,
        one_way: bool = True,
        damage: int = 0,
    ) -> None:
        super().__init__(
            kind=ObstacleKind.PLATFORM,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
            damage=damage,
        )
        self.one_way = one_way
        self.speed = speed
        self.patrol_start = patrol_start or (x, y)
        self.patrol_end = patrol_end or (x + w, y)
        self._t = 0.0  # Patrol progress 0..1
        self._direction = 1  # 1 = moving start→end, -1 = moving end→start
        # Sub-pixel accumulators so slow movement isn't lost to int truncation.
        self._fx = float(x)
        self._fy = float(y)

    # ------------------------------------------------------------------
    # Movement
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        super().update(dt)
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
        # Smooth easing so movement reads as deliberate, not robotic.
        ease = 0.5 - 0.5 * math.cos(math.pi * self._t)
        nx = sx + (ex - sx) * ease
        ny = sy + (ey - sy) * ease
        self._fx = nx
        self._fy = ny
        self.rect.x = round(self._fx)
        self.rect.y = round(self._fy)

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0,
             camera_y: float = 0.0) -> None:
        r = self.screen_rect(camera_x, camera_y)
        if r.right < -40 or r.left > VIRTUAL_SIZE[0] + 40:
            return
        # Body — slightly lighter than a solid block so it reads as "standable".
        pygame.draw.rect(surface, (20, 24, 22), r)
        # Top rim (bright) — the surface the player walks on.
        pygame.draw.line(surface, (174, 178, 160), r.topleft, r.topright, 2)
        # Underside lip — darker so the edge is clear from below.
        lip = pygame.Rect(r.left, r.bottom - 3, r.width, 3)
        pygame.draw.rect(surface, (10, 12, 11), lip)
        # Direction arrow when patrolling (telegraphs movement to player).
        if self.patrol_start != self.patrol_end:
            cx, cy = r.center
            arrow_len = 10
            dx = self.patrol_end[0] - self.patrol_start[0]
            if dx != 0:
                dir_x = 1 if dx > 0 else -1
                pygame.draw.line(
                    surface, (235, 229, 211),
                    (cx - dir_x * arrow_len, cy),
                    (cx + dir_x * arrow_len, cy), 2,
                )
