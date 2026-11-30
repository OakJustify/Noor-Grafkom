"""ObstacleManager: owns all obstacles, updates them, handles pygame collision."""

from __future__ import annotations

import pygame

from .base import Obstacle, ObstacleKind, ObstacleState
from .block import BlockObstacle
from .enemy import EnemyObstacle
from .platform import PlatformObstacle
from .trap import TrapObstacle


class ObstacleManager:
    """Central registry. Call update() each frame, draw() after world render."""

    def __init__(self) -> None:
        self.obstacles: list[Obstacle] = []
        self._player_rect: pygame.Rect | None = None

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------
    def add(self, obstacle: Obstacle) -> None:
        self.obstacles.append(obstacle)

    def add_block(self, x: float, y: float, w: float, h: float, **kwargs) -> BlockObstacle:
        obs = BlockObstacle(x, y, w, h, **kwargs)
        self.add(obs)
        return obs

    def add_platform(
        self, x: float, y: float, w: float, h: float, **kwargs
    ) -> PlatformObstacle:
        obs = PlatformObstacle(x, y, w, h, **kwargs)
        self.add(obs)
        return obs

    def add_trap(self, x: float, y: float, w: float, h: float, **kwargs) -> TrapObstacle:
        obs = TrapObstacle(x, y, w, h, **kwargs)
        self.add(obs)
        return obs

    def add_enemy(self, x: float, y: float, w: float, h: float, **kwargs) -> EnemyObstacle:
        obs = EnemyObstacle(x, y, w, h, **kwargs)
        self.add(obs)
        return obs

    def clear(self) -> None:
        self.obstacles.clear()

    # ------------------------------------------------------------------
    # Update / draw
    # ------------------------------------------------------------------
    def update(self, dt: float, player_pos: tuple[float, float] | None = None) -> None:
        self._player_rect = None
        if player_pos is not None:
            self._player_rect = pygame.Rect(
                player_pos[0] - 16, player_pos[1] - 16, 32, 32
            )
        for obs in self.obstacles:
            if obs.state == ObstacleState.DEAD:
                continue
            if isinstance(obs, EnemyObstacle):
                obs.update(dt, player_pos)
            else:
                obs.update(dt)

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0,
             camera_y: float = 0.0) -> None:
        for obs in self.obstacles:
            if obs.state == ObstacleState.DEAD:
                continue
            obs.draw(surface, camera_x, camera_y)

    # ------------------------------------------------------------------
    # Collision queries
    # ------------------------------------------------------------------
    def colliding_with_player(self) -> list[Obstacle]:
        """Return obstacles currently overlapping the player rect."""
        if self._player_rect is None:
            return []
        return [o for o in self.obstacles if o.collides_with(self._player_rect)]

    def blocking_rects(self) -> list[pygame.Rect]:
        """Solid rects in world space for collision (BLOCK + PLATFORM top).

        Caller is responsible for applying camera offset when testing against
        screen-space player rects.
        """
        rects = []
        for obs in self.obstacles:
            if obs.state == ObstacleState.DEAD:
                continue
            if obs.kind in (ObstacleKind.BLOCK, ObstacleKind.PLATFORM):
                rects.append(obs.rect.copy())
        return rects

    def damaging(self) -> list[Obstacle]:
        """Obstacles that deal contact damage right now."""
        return [
            o
            for o in self.obstacles
            if o.state in (ObstacleState.ACTIVE,)
            and o.kind in (ObstacleKind.TRAP, ObstacleKind.ENEMY)
            and o.damage > 0
        ]
