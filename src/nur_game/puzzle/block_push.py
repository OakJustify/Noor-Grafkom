"""BlockPushPuzzle: Sokoban-style block pushing onto target spots."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class BlockPushPuzzle(Puzzle):
    """Push a block onto a target spot.

    Visual language:
      - Block: dark silhouette with bone-white rim (readable against teal).
      - Target: glowing outline on the floor (shows where block must go).
      - When block is on target: both glow, puzzle solves.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        target_x: float,
        target_y: float,
        *,
        pushable: bool = True,
        snap_to_target: bool = True,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.BLOCK_PUSH,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.target_x = float(target_x)
        self.target_y = float(target_y)
        self.pushable = pushable
        self.snap_to_target = snap_to_target
        self._target_rect = pygame.Rect(
            int(target_x), int(target_y), int(w), int(h)
        )
        self._on_target = False

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        # Check if block is on target.
        if self.rect is not None:
            overlap = self.rect.clip(self._target_rect)
            on_target = (
                overlap.width >= self.rect.width * 0.5
                and overlap.height >= self.rect.height * 0.5
            )
            if on_target and not self._on_target:
                self._on_target = True
                self.solve()
            elif not on_target and self._on_target:
                self._on_target = False
        # Player push interaction (simple proximity-based push).
        if self.pushable and player_rect is not None and self.rect is not None:
            self._try_push(player_rect)

    def _try_push(self, player_rect: pygame.Rect) -> None:
        if self.rect is None:
            return
        # Determine push direction from player relative to block.
        px, py = player_rect.center
        bx, by = self.rect.center
        dx = px - bx
        dy = py - by
        dist = math.hypot(dx, dy)
        if dist < 40.0:  # Player is close enough to push
            # Push block away from player.
            push_dx = -dx / max(dist, 1.0) * 60.0
            push_dy = -dy / max(dist, 1.0) * 60.0
            self.rect.x = int(self.rect.x + push_dx * 0.016)
            self.rect.y = int(self.rect.y + push_dy * 0.016)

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
        # Target outline (glowing floor marking).
        tr = self._target_rect.copy()
        tr.x -= int(camera_x)
        pulse = 0.6 + 0.4 * __import__("math").sin(__import__("pygame").time.get_ticks() * 0.004)
        alpha = int(120 * pulse)
        layer = pygame.Surface((tr.width, tr.height), pygame.SRCALPHA)
        pygame.draw.rect(layer, (235, 229, 211, alpha), layer.get_rect(), 2)
        surface.blit(layer, tr.topleft)
        # Block body.
        pygame.draw.rect(surface, (12, 14, 18), r, border_radius=3)
        # Rim light.
        pygame.draw.rect(surface, (235, 229, 211), r, 1, border_radius=3)
        # When on target, glow both.
        if self._on_target:
            glow = pygame.Surface((r.width + 10, r.height + 10), pygame.SRCALPHA)
            pygame.draw.rect(glow, (211, 177, 112, 80), glow.get_rect(), border_radius=8)
            surface.blit(glow, (r.left - 5, r.top - 5))
