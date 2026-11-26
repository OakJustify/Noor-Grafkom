"""PressurePlatePuzzle: weight on plate activates mechanism (Limbo-style)."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class PressurePlatePuzzle(Puzzle):
    """A plate that requires weight (player or block) to activate.

    Visual language:
      - Plate: dark floor tile with bone rim.
      - When pressed: plate sinks, glows accent color.
      - Cooldown after release so player must keep weight on it.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        required_weight: int = 1,
        *,
        hold_time: float = 0.0,
        cooldown: float = 1.0,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.PRESSURE_PLATE,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.required_weight = required_weight
        self.hold_time = hold_time
        self.cooldown = cooldown
        self._current_weight = 0
        self._hold_timer = 0.0
        self._cooldown_timer = 0.0
        self._pressed = False

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        if self._cooldown_timer > 0.0:
            self._cooldown_timer -= dt
            if self._cooldown_timer <= 0.0:
                self._pressed = False
                self._current_weight = 0
                self._hold_timer = 0.0
            return

        # Check player standing on plate.
        on_plate = False
        if player_rect is not None and self.rect is not None:
            overlap = self.rect.clip(player_rect)
            on_plate = overlap.height > 4.0  # Player feet on plate

        if on_plate and not self._pressed:
            self._pressed = True
            self._current_weight += 1
            self._hold_timer = 0.0
            self.activate()
        elif self._pressed and not on_plate:
            # Player left plate - start cooldown.
            self._cooldown_timer = self.cooldown
            self._pressed = False
            self._current_weight = 0

        if self._pressed:
            self._hold_timer += dt
            if (
                self._current_weight >= self.required_weight
                and self._hold_timer >= self.hold_time
            ):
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
        # Plate body.
        if self._pressed:
            body = (211, 177, 112)  # accent gold when pressed
            rim = (246, 208, 138)
        else:
            body = (20, 24, 22)
            rim = (98, 108, 94)
        pygame.draw.rect(surface, body, r, border_radius=2)
        pygame.draw.rect(surface, rim, r, 1, border_radius=2)
        # Pressed indicator (sinks into floor).
        if self._pressed:
            sink = pygame.Rect(r.left, r.top + 4, r.width, r.height - 4)
            pygame.draw.rect(surface, (6, 7, 9), sink, border_radius=2)
            # Hold progress arc.
            if self.hold_time > 0:
                t = min(1.0, self._hold_timer / self.hold_time)
                end_angle = 6.28 * t
                pygame.draw.arc(
                    surface, (246, 208, 138),
                    (r.left + 4, r.top + 4, r.width - 8, r.height - 8),
                    0.0, end_angle, 2,
                )
