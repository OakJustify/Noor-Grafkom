"""LightSequencePuzzle: activate lights in correct order (Hollow Knight / Limbo style)."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class LightSequencePuzzle(Puzzle):
    """Activate lights (or runes) in a specific sequence.

    Visual language:
      - Each node: diamond-shaped node, dim when inactive.
      - Correct next node: glows brighter (telegraphed).
      - Wrong activation: all reset, brief flash.
      - All correct: puzzle solves, bridge/door opens.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        sequence: list[int],
        *,
        node_radius: int = 10,
        node_spacing: float = 40.0,
        reset_on_wrong: bool = True,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.LIGHT_SEQUENCE,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.sequence = list(sequence)
        self.node_radius = node_radius
        self.node_spacing = node_spacing
        self.reset_on_wrong = reset_on_wrong
        self._progress = 0  # How many steps correctly activated.
        self._node_positions: list[tuple[float, float]] = []
        self._compute_node_positions()

    def _compute_node_positions(self) -> None:
        """Arrange nodes in an arc across the puzzle rect."""
        if self.rect is None:
            return
        count = len(self.sequence)
        cx, cy = self.rect.centerx, self.rect.centery
        total_w = (count - 1) * self.node_spacing
        start_x = cx - total_w / 2
        self._node_positions = [
            (start_x + i * self.node_spacing, cy) for i in range(count)
        ]

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        # Check player proximity to next node in sequence.
        if player_rect is None or self._progress >= len(self.sequence):
            return
        next_index = self.sequence[self._progress]
        if next_index < 0 or next_index >= len(self._node_positions):
            return
        nx, ny = self._node_positions[next_index]
        dx = player_rect.centerx - nx
        dy = player_rect.centery - ny
        dist = math.hypot(dx, dy)
        if dist < 30.0:  # Player standing on next node
            self._progress += 1
            self.activate()
            if self._progress >= len(self.sequence):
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
        # Draw sequence path line.
        if len(self._node_positions) > 1:
            pts = [
                (px - int(camera_x), py) for px, py in self._node_positions
            ]
            pygame.draw.lines(surface, (98, 108, 94), False, pts, 1)
        # Draw each node.
        for index, (px, py) in enumerate(self._node_positions):
            sx = px - int(camera_x)
            node_r = pygame.Rect(0, 0, self.node_radius * 2, self.node_radius * 2)
            node_r.center = (sx, py)
            # Node color by state.
            is_next = index == self.sequence[self._progress] if self._progress < len(self.sequence) else False
            is_done = index in self.sequence[: self._progress]
            if is_done:
                color = (235, 229, 211)  # bone white - completed
                alpha = 255
            elif is_next:
                color = (211, 177, 112)  # accent gold - next target
                alpha = 255
            else:
                color = (60, 60, 60)  # dim - not yet
                alpha = 120
            layer = pygame.Surface((node_r.width, node_r.height), pygame.SRCALPHA)
            pygame.draw.circle(layer, (*color, alpha), (self.node_radius, self.node_radius), self.node_radius)
            pygame.draw.circle(layer, (235, 229, 211, min(255, alpha + 40)), (self.node_radius, self.node_radius), self.node_radius, 1)
            surface.blit(layer, node_r.topleft)
