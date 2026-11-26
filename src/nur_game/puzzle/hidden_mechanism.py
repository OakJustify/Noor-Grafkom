"""HiddenMechanismPuzzle: find and activate hidden mechanism in ornamen (Exploration style)."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class HiddenMechanismPuzzle(Puzzle):
    """A hidden mechanism disguised as background ornamen.

    Visual language:
      - Inactive: looks like decorative vine/rune on wall (camouflaged).
      - Player approaches: subtle glow hint appears.
      - Player interacts (proximity + key): mechanism activates, puzzle solves.
      - After solve: mechanism stays active (revealed).
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        hint_text: str = "",
        *,
        reveal_radius: float = 120.0,
        interaction_radius: float = 50.0,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.HIDDEN_MECHANISM,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.hint_text = hint_text
        self.reveal_radius = reveal_radius
        self.interaction_radius = interaction_radius
        self._revealed = False

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        if player_rect is None or self.rect is None:
            return
        dx = player_rect.centerx - self.rect.centerx
        dy = player_rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        # Reveal hint when player is near.
        if dist < self.reveal_radius:
            self._revealed = True
        # Solve when player interacts closely.
        if dist < self.interaction_radius:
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
        if self.state == PuzzleState.SOLVED:
            # Revealed mechanism: bright ornamen.
            pygame.draw.rect(surface, (211, 177, 112), r, 2, border_radius=3)
            pygame.draw.rect(surface, (246, 208, 138), r.inflate(-6, -6), 1, border_radius=1)
            # Central diamond.
            cx, cy = r.center
            size = 6
            pygame.draw.polygon(
                surface, (235, 229, 211),
                [(cx, cy - size), (cx + size, cy), (cx, cy + size), (cx - size, cy)],
            )
            return
        # Hidden: subtle vine-like outline, only visible when revealed.
        if self._revealed:
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.003)
            alpha = int(100 * pulse)
            layer = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            pygame.draw.rect(layer, (98, 108, 94, alpha), layer.get_rect(), 1, border_radius=3)
            # Leaf-like pointed corners.
            for cx, cy in ((4, 4), (r.width - 4, 4), (4, r.height - 4), (r.width - 4, r.height - 4)):
                points = [(cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)]
                pygame.draw.polygon(layer, (116, 136, 100, alpha), points)
            surface.blit(layer, r.topleft)
        # When solved or fully hidden, draw nothing extra.
