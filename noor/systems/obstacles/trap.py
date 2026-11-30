"""TrapObstacle: damages/kills on contact, with cooldown. Limbo-style telegraphing."""

from __future__ import annotations

import math

import pygame

from ..config import VIRTUAL_SIZE
from .base import Obstacle, ObstacleKind, ObstacleState


class TrapObstacle(Obstacle):
    """A trap that activates, deals damage, then cooldowns.

    Visual language:
      - Dim while IDLE (player can learn it is dormant).
      - Bright pulse while ACTIVE (telegraph that it is dangerous now).
      - Dark again during COOLDOWN (player knows it is safe to cross briefly).
    """

    def __init__(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        damage: int = 1,
        active_duration: float = 1.0,
        cooldown: float = 2.0,
        start_active: bool = False,
        pulse_colour: tuple[int, int, int] = (196, 94, 80),
    ) -> None:
        super().__init__(
            kind=ObstacleKind.TRAP,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
            damage=damage,
            cooldown=cooldown,
        )
        self.active_duration = active_duration
        self.pulse_colour = pulse_colour
        if start_active:
            self.activate()
            self.active_timer = active_duration
        else:
            self.state = ObstacleState.IDLE
            self.active_timer = 0.0

    # ------------------------------------------------------------------
    # State machine
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        super().update(dt)  # base class handles COOLDOWN decay
        if self.state == ObstacleState.IDLE and self.active_timer > 0.0:
            # Staggered auto-activation for dormant traps.
            self.active_timer -= dt
            if self.active_timer <= 0.0:
                self.activate()
                self.active_timer = self.active_duration
        elif self.state == ObstacleState.ACTIVE:
            self.active_timer -= dt
            if self.active_timer <= 0.0:
                self.enter_cooldown(self.cooldown)

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0,
             camera_y: float = 0.0) -> None:
        r = self.screen_rect(camera_x, camera_y)
        if r.right < -40 or r.left > VIRTUAL_SIZE[0] + 40:
            return
        # Colour by state.
        if self.state == ObstacleState.ACTIVE:
            base = self.pulse_colour
            # Pulse alpha so it "breathes" while dangerous.
            pulse = 0.6 + 0.4 * math.sin(pygame.time.get_ticks() * 0.008)
            alpha = int(200 * pulse)
            layer = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            pygame.draw.rect(layer, (*base, alpha), layer.get_rect())
            surface.blit(layer, r.topleft)
            pygame.draw.rect(surface, (255, 255, 255), r, 2)
        elif self.state == ObstacleState.COOLDOWN:
            pygame.draw.rect(surface, (60, 60, 60), r)
            pygame.draw.rect(surface, (120, 120, 120), r, 1)
        else:  # IDLE
            pygame.draw.rect(surface, (30, 30, 30), r)
            pygame.draw.rect(surface, (70, 70, 70), r, 1)
        # Danger icon — exclamation mark when active.
        if self.state == ObstacleState.ACTIVE:
            cx, cy = r.center
            pygame.draw.line(surface, (255, 255, 255), (cx, cy - 6), (cx, cy + 6), 2)
            pygame.draw.circle(surface, (255, 255, 255), (cx, cy + 8), 2)
