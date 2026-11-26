"""MirrorReflectionPuzzle: redirect light beam via mirrors to hit target."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE
from .base import Puzzle, PuzzleKind, PuzzleState


class MirrorReflectionPuzzle(Puzzle):
    r"""Redirect a light beam from source to target using rotatable mirrors.

    Visual language:
      - Source: glowing point on one side.
      - Target: glowing point on other side.
      - Mirrors: diagonal slashes (/) or backslashes that reflect beam.
      - Beam: bright line showing current path.
      - When beam hits target: puzzle solves.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        w: float,
        h: float,
        source_x: float,
        source_y: float,
        target_x: float,
        target_y: float,
        *,
        mirror_count: int = 2,
    ) -> None:
        super().__init__(
            kind=PuzzleKind.MIRROR_REFLECTION,
            key=key,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
        )
        self.source_x = float(source_x)
        self.source_y = float(source_y)
        self.target_x = float(target_x)
        self.target_y = float(target_y)
        self.mirror_count = mirror_count
        # Each mirror: (x, y, angle_radians) where angle is 0 (/) or pi/2 (\).
        self._mirrors: list[tuple[float, float, float]] = []
        self._place_mirrors()
        self._beam_hits_target = False

    def _place_mirrors(self) -> None:
        """Place mirrors evenly spaced between source and target."""
        if self.rect is None:
            return
        sx, sy = self.source_x, self.source_y
        tx, ty = self.target_x, self.target_y
        for i in range(self.mirror_count):
            t = (i + 1) / (self.mirror_count + 1)
            mx = sx + (tx - sx) * t
            my = sy + (ty - sy) * t
            # Alternate mirror angles.
            angle = 0.0 if i % 2 == 0 else math.pi / 2
            self._mirrors.append((mx, my, angle))

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_rect: pygame.Rect | None = None
    ) -> None:  # type: ignore[override]
        if self.state == PuzzleState.SOLVED:
            return
        # Compute beam path from source through mirrors.
        hit = self._compute_beam_hits_target()
        if hit and not self._beam_hits_target:
            self._beam_hits_target = True
            self.solve()
        elif not hit:
            self._beam_hits_target = False

    def _compute_beam_hits_target(self) -> bool:
        """Ray-cast from source through mirrors, check if reaches target."""
        # Start at source, heading toward first mirror (or target if none).
        cx, cy = self.source_x, self.source_y
        if self._mirrors:
            dx = self._mirrors[0][0] - cx
            dy = self._mirrors[0][1] - cy
        else:
            dx = self.target_x - cx
            dy = self.target_y - cy
        dist = math.hypot(dx, dy)
        if dist == 0:
            return False
        dx /= dist
        dy /= dist

        # Walk through mirrors.
        for mx, my, angle in self._mirrors:
            # Move to mirror.
            step = 0.0
            while step < dist:
                step += 4.0
                nx = cx + dx * step
                ny = cy + dy * step
                if math.hypot(nx - mx, ny - my) < 8.0:
                    # Hit mirror - reflect direction.
                    # Reflect vector across mirror line at angle.
                    # Mirror normal angle = angle + pi/2.
                    normal = angle + math.pi / 2
                    # Reflect: d' = d - 2(d·n)n
                    dot = dx * math.cos(normal) + dy * math.sin(normal)
                    dx = dx - 2 * dot * math.cos(normal)
                    dy = dy - 2 * dot * math.sin(normal)
                    cx, cy = mx, my
                    # New direction toward next mirror or target.
                    break
            else:
                return False  # Didn't hit this mirror
            # Recompute dist to next target.
            if self._mirrors.index((mx, my, angle)) < len(self._mirrors) - 1:
                nxt = self._mirrors[self._mirrors.index((mx, my, angle)) + 1]
                dx = nxt[0] - cx
                dy = nxt[1] - cy
            else:
                dx = self.target_x - cx
                dy = self.target_y - cy
            dist = math.hypot(dx, dy)
            if dist == 0:
                return False
            dx /= dist
            dy /= dist

        # Final check: beam reaches target.
        return math.hypot(cx - self.target_x, cy - self.target_y) < 12.0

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
        # Draw source and target.
        for px, py, col in [
            (self.source_x, self.source_y, (246, 208, 138)),
            (self.target_x, self.target_y, (235, 229, 211)),
        ]:
            spx = px - int(camera_x)
            pygame.draw.circle(surface, col, (int(spx), int(py)), 5)
            pygame.draw.circle(surface, (255, 255, 255), (int(spx), int(py)), 2)
        # Draw mirrors.
        for mx, my, angle in self._mirrors:
            smx = mx - int(camera_x)
            length = 16
            if abs(angle) < 0.1:  # / mirror
                pts = [
                    (int(smx - length * 0.7), int(py + length * 0.7)),
                    (int(smx + length * 0.7), int(py - length * 0.7)),
                ]
            else:  # \ mirror
                pts = [
                    (int(smx - length * 0.7), int(py - length * 0.7)),
                    (int(smx + length * 0.7), int(py + length * 0.7)),
                ]
            pygame.draw.line(surface, (174, 178, 160), pts[0], pts[1], 2)
        # Draw beam path.
        self._draw_beam(surface, camera_x)

    def _draw_beam(self, surface: pygame.Surface, camera_x: float) -> None:
        """Draw the current beam path."""
        if self.rect is None:
            return
        cx, cy = self.source_x, self.source_y
        if self._mirrors:
            dx = self._mirrors[0][0] - cx
            dy = self._mirrors[0][1] - cy
        else:
            dx = self.target_x - cx
            dy = self.target_y - cy
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        dx /= dist
        dy /= dist
        color = (246, 208, 138) if self._beam_hits_target else (100, 120, 100)
        for mx, my, angle in self._mirrors:
            step = 0.0
            hit = False
            while step < dist:
                step += 4.0
                nx = cx + dx * step
                ny = cy + dy * step
                if math.hypot(nx - mx, ny - my) < 8.0:
                    pygame.draw.line(
                        surface, color,
                        (int(cx - int(camera_x)), int(cy)),
                        (int(nx - int(camera_x)), int(ny)), 2,
                    )
                    # Reflect.
                    normal = angle + math.pi / 2
                    dot = dx * math.cos(normal) + dy * math.sin(normal)
                    dx = dx - 2 * dot * math.cos(normal)
                    dy = dy - 2 * dot * math.sin(normal)
                    cx, cy = mx, my
                    hit = True
                    break
            if not hit:
                # Draw to end of segment.
                pygame.draw.line(
                    surface, color,
                    (int(cx - int(camera_x)), int(cy)),
                    (int(cx + dx * dist - int(camera_x)), int(cy + dy * dist)), 2,
                )
                return
            # Next segment.
            idx = self._mirrors.index((mx, my, angle))
            if idx < len(self._mirrors) - 1:
                nxt = self._mirrors[idx + 1]
                dx = nxt[0] - cx
                dy = nxt[1] - cy
            else:
                dx = self.target_x - cx
                dy = self.target_y - cy
            dist = math.hypot(dx, dy)
            if dist == 0:
                return
            dx /= dist
            dy /= dist
        # Final segment to target.
        pygame.draw.line(
            surface, color,
            (int(cx - int(camera_x)), int(cy)),
            (int(self.target_x - int(camera_x)), int(self.target_y)), 2,
        )
