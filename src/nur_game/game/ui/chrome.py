"""Hand-cut paper surfaces: stitched borders, cards, panels and rules."""

from __future__ import annotations

import math
import random

import pygame

from .theme import DASH, EDGE, EDGE_DARK, GAP, GOLD


class ChromeMixin:
    @staticmethod
    def _ui_cut_polygon(width: int, height: int, rng: random.Random) -> list[tuple[int, int]]:
        steps = 7
        points: list[tuple[int, int]] = []
        for i in range(steps):
            x = 2 + round((width - 4) * i / (steps - 1)) + rng.randint(-1, 1)
            points.append((x, 2 + rng.randint(0, 1)))
        for i in range(1, steps):
            y = 2 + round((height - 4) * i / (steps - 1)) + rng.randint(-1, 1)
            points.append((width - 3 + rng.randint(-1, 0), y))
        for i in range(steps - 2, -1, -1):
            x = 2 + round((width - 4) * i / (steps - 1)) + rng.randint(-1, 1)
            points.append((x, height - 3 - rng.randint(0, 1)))
        for i in range(steps - 2, 0, -1):
            y = 2 + round((height - 4) * i / (steps - 1)) + rng.randint(-1, 1)
            points.append((2 + rng.randint(0, 1), y))
        return points

    def _ui_dashed(self, surface: pygame.Surface, colour, start, end,
                   width: int = 1, dash: int = DASH, gap: int = GAP) -> None:
        ax, ay = start
        bx, by = end
        total = math.hypot(bx - ax, by - ay)
        if total <= 0:
            return
        ux, uy = (bx - ax) / total, (by - ay) / total
        position = 0.0
        while position < total:
            finish = min(total, position + dash)
            pygame.draw.line(surface, colour,
                             (round(ax + ux * position), round(ay + uy * position)),
                             (round(ax + ux * finish), round(ay + uy * finish)), width)
            position = finish + gap

    def _ui_stitch(self, surface: pygame.Surface, rect: pygame.Rect, colour) -> None:
        inset = 8
        left, top = rect.x + inset, rect.y + inset
        right, bottom = rect.right - inset, rect.bottom - inset
        self._ui_dashed(surface, colour, (left + 4, top), (right - 4, top))
        self._ui_dashed(surface, colour, (left + 4, bottom), (right - 4, bottom))
        self._ui_dashed(surface, colour, (left, top + 4), (left, bottom - 4))
        self._ui_dashed(surface, colour, (right, top + 4), (right, bottom - 4))

    def _ui_paper_surface(self, width: int, height: int, active: bool = False) -> pygame.Surface:
        key = ("paper", width, height, active)
        cache = getattr(self, "_ui_paper_cache", None)
        if cache is None:
            cache = {}
            self._ui_paper_cache = cache
        if key in cache:
            return cache[key]
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        tile = self._ui_paper_tile()
        for y in range(0, height, 256):
            for x in range(0, width, 256):
                surface.blit(tile, (x, y))
        wash = pygame.Surface((width, height), pygame.SRCALPHA)
        wash.fill((255, 246, 226, 16) if active else (122, 104, 78, 14))
        surface.blit(wash, (0, 0))
        rng = random.Random(width * 131 + height * 17 + (7 if active else 0))
        points = self._ui_cut_polygon(width, height, rng)
        pygame.draw.polygon(surface, EDGE_DARK, points, 2)
        self._ui_stitch(surface, pygame.Rect(0, 0, width, height),
                        GOLD if active else (190, 172, 139))
        corner = (206, 172, 108, 180) if active else (196, 180, 150)
        for cx, cy, sx, sy in ((10, 10, 1, 1), (width - 10, 10, -1, 1),
                               (10, height - 10, 1, -1), (width - 10, height - 10, -1, -1)):
            pygame.draw.line(surface, corner, (cx, cy), (cx + sx * 7, cy), 2)
            pygame.draw.line(surface, corner, (cx, cy), (cx, cy + sy * 7), 2)
        cache[key] = surface
        return surface

    def _ui_card(self, rect: pygame.Rect, selected: bool = False) -> None:
        self._ui_blit_shadow(rect, 90 if selected else 64)
        if selected:
            glow = self._ui_glow(rect.w, rect.h)
            self.canvas.blit(glow, (rect.x - 20, rect.y - 20))
        self.canvas.blit(self._ui_paper_surface(rect.w, rect.h, selected), rect.topleft)
        if selected:
            pygame.draw.rect(self.canvas, GOLD, (rect.x + 5, rect.y + 10, 3, rect.h - 20))
            cx, cy = rect.x - 15, rect.centery
            pygame.draw.polygon(self.canvas, GOLD,
                                [(cx + 7, cy - 6), (cx + 1, cy), (cx + 7, cy + 6), (cx + 10, cy)])

    def _ui_panel(self, rect: pygame.Rect) -> None:
        self._ui_blit_shadow(rect, 110)
        self.canvas.blit(self._ui_paper_surface(rect.w, rect.h, True), rect.topleft)

    def _ui_divider(self, x: int, y: int, width: int, colour=EDGE) -> None:
        self._ui_dashed(self.canvas, colour, (x, y), (x + width, y), 1, 5, 4)
        pygame.draw.circle(self.canvas, GOLD, (x + width // 2, y), 2)
