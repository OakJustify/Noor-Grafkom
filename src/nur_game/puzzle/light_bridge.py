"""LightBridgePuzzle: light forms temporary bridge (NOOR's core light/dark theme)."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class LightBridgePuzzle(Puzzle):
    """A bridge made of light that appears when player activates a rune.

    Visual language:
      - Inactive: dark gap with runic markers on edges.
      - Activated: bridge of teal light spans the gap for a duration.
      - Player must cross before light fades.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        activate_x: float,
        activate_y: float,
        duration: float = 5.0,
        *,
        fade_time: float = 1.0,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.LIGHT_BRIDGE,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.activate_x = float(activate_x)
        self.activate_y = float(activate_y)
        self.duration = duration
        self.fade_time = fade_time
        self._active_timer = 0.0
        self._is_active = False
        self._activated = False

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        # Check player at activation rune.
        if player_rect is not None:
            dx = player_rect.centerx - self.activate_x
            dy = player_rect.centery - self.activate_y
            if math.hypot(dx, dy) < 40.0:
                if not self._activated:
                    self._activated = True
                    self._is_active = True
                    self._active_timer = self.duration
                    self.activate()
        # Count down active duration.
        if self._is_active:
            self._active_timer -= dt
            if self._active_timer <= 0.0:
                self._is_active = False
        # Solve when player crosses the bridge while active.
        if self._is_active and player_rect is not None and self.rect is not None:
            if self.rect.colliderect(player_rect):
                self.solve()

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0) -> None:
        if self.rect is None:
            return
        r = self.rect.copy()
        r.x -= int(camera_x)
        if r.right < -40 or r.left > VIRTUAL_SIZE[0] + 40:
            return
        # Runic markers on edges (always visible).
        marker_color = (98, 108, 94)
        for mx, my in ((r.left, r.centery), (r.right, r.centery)):
            pygame.draw.circle(surface, marker_color, (int(mx - int(camera_x)), int(my)), 4)
            pygame.draw.circle(surface, (174, 178, 160), (int(mx - int(camera_x)), int(my)), 2)
        # Bridge when active.
        if self._is_active:
            pulse = 0.6 + 0.4 * math.sin(pygame.time.get_ticks() * 0.006)
            alpha = int(150 * pulse)
            layer = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            pygame.draw.rect(layer, (92, 116, 142, alpha), layer.get_rect(), border_radius=2)
            pygame.draw.rect(layer, (176, 202, 216, min(255, alpha + 40)), layer.get_rect(), 1, border_radius=2)
            surface.blit(layer, r.topleft)
            # Fade warning near end.
            if self._active_timer < self.fade_time:
                fade_alpha = int(200 * (self._active_timer / self.fade_time))
                flash = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
                pygame.draw.rect(flash, (246, 208, 138, fade_alpha), flash.get_rect(), border_radius=2)
                surface.blit(flash, r.topleft)
