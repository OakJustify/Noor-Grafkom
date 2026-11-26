"""OneWayGatePuzzle: conditional passage / timed gate (Silksong precision style)."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class OneWayGatePuzzle(Puzzle):
    """A gate that opens briefly when triggered, then closes with cooldown.

    Visual language:
      - Gate: vertical bars, dark with bone rim.
      - Open: bars retract, gate glows green/teal.
      - Cooldown: bars dim red, cannot pass.
      - Player must time passage through the open window.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        open_duration: float = 3.0,
        cooldown: float = 5.0,
        *,
        auto_open: bool = False,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.ONE_WAY_GATE,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.open_duration = open_duration
        self.cooldown = cooldown
        self.auto_open = auto_open
        self._open_timer = 0.0
        self._cooldown_timer = 0.0
        self._is_open = False

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        # Auto-open if configured.
        if self.auto_open and not self._is_open and self._cooldown_timer <= 0.0:
            self._open()
        # Count down timers.
        if self._is_open:
            self._open_timer -= dt
            if self._open_timer <= 0.0:
                self._close()
        elif self._cooldown_timer > 0.0:
            self._cooldown_timer -= dt
        # Solve when player passes through while open.
        if self._is_open and player_rect is not None and self.rect is not None:
            if self.rect.colliderect(player_rect):
                self.solve()

    def _open(self) -> None:
        self._is_open = True
        self._open_timer = self.open_duration

    def _close(self) -> None:
        self._is_open = False
        self._cooldown_timer = self.cooldown

    def trigger_open(self) -> None:
        """External call to open the gate (e.g. from another puzzle solving)."""
        if self._cooldown_timer <= 0.0 and not self._is_open:
            self._open()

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
        if self.state == PuzzleState.SOLVED:
            # Gate removed / open permanently.
            pygame.draw.line(surface, (211, 177, 112), r.topleft, r.topright, 2)
            pygame.draw.line(surface, (211, 177, 112), r.bottomleft, r.bottomright, 2)
            return
        # Gate bars.
        bar_color = (211, 177, 112) if self._is_open else (98, 108, 94)
        if self._cooldown_timer > 0.0:
            bar_color = (196, 94, 80)  # danger red during cooldown
        # Vertical bars.
        bar_count = max(2, int(r.width / 24))
        for i in range(bar_count):
            bx = r.left + (r.width * i / max(1, bar_count - 1)) if bar_count > 1 else r.centerx
            if not self._is_open:
                pygame.draw.line(
                    surface, bar_color,
                    (int(bx), r.top), (int(bx), r.bottom), 2,
                )
        # Top and bottom frame.
        pygame.draw.line(surface, bar_color, r.topleft, r.topright, 2)
        pygame.draw.line(surface, bar_color, r.bottomleft, r.bottomright, 2)
        # Open glow.
        if self._is_open:
            glow = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            pygame.draw.rect(glow, (92, 116, 142, 60), glow.get_rect(), border_radius=2)
            surface.blit(glow, r.topleft)
