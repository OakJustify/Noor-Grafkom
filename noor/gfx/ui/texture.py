"""Generated paper grain, shadows and glows (ported from nur_game ui/texture)."""

from __future__ import annotations

import random

import pygame

from .theme import PAPER


class TextureMixin:
    def _ui_paper_tile(self) -> pygame.Surface:
        tile = getattr(self, "_ui_paper_tile_surface", None)
        if tile is not None:
            return tile
        rng = random.Random(0x4E00)
        tile = pygame.Surface((256, 256))
        tile.fill(PAPER)
        for _ in range(2400):
            x, y = rng.randrange(256), rng.randrange(256)
            delta = rng.choice((-8, -6, -4, 3, 4, 6, 8))
            tile.set_at((x, y), tuple(max(0, min(255, c + delta)) for c in PAPER))
        for _ in range(70):
            x, y = rng.randrange(256), rng.randrange(256)
            length = rng.randint(3, 14)
            shade = rng.choice((-9, -6, 5, 7))
            colour = tuple(max(0, min(255, c + shade)) for c in PAPER)
            pygame.draw.line(tile, colour, (x, y), (x + length, y + random.choice((-1, 0, 1))), 1)
        self._ui_paper_tile_surface = tile
        return tile

    def _ui_grain(self) -> pygame.Surface:
        grain = getattr(self, "_ui_grain_surface", None)
        if grain is not None:
            return grain
        rng = random.Random(77)
        grain = pygame.Surface((160, 160), pygame.SRCALPHA)
        for _ in range(1400):
            x, y = rng.randrange(160), rng.randrange(160)
            grain.set_at((x, y), (240, 232, 214, random.randint(4, 12)))
        self._ui_grain_surface = grain
        return grain

    def _ui_shadow(self, width: int, height: int, alpha: int = 80,
                   radius: int = 8) -> pygame.Surface:
        key = ("shadow", width, height, alpha, radius)
        cache = getattr(self, "_ui_shadow_cache", None)
        if cache is None:
            cache = {}
            self._ui_shadow_cache = cache
        if key in cache:
            return cache[key]
        surface = pygame.Surface((width + 32, height + 32), pygame.SRCALPHA)
        for i in range(6, 0, -1):
            value = max(6, alpha // (i + 1))
            pygame.draw.rect(surface, (8, 10, 12, value),
                             (16 - i, 16 - i + 6, width + 2 * i, height + 2 * i),
                             border_radius=radius + i)
        cache[key] = surface
        return surface

    def _ui_glow(self, width: int, height: int) -> pygame.Surface:
        key = ("glow", width, height)
        cache = getattr(self, "_ui_glow_cache", None)
        if cache is None:
            cache = {}
            self._ui_glow_cache = cache
        if key in cache:
            return cache[key]
        surface = pygame.Surface((width + 40, height + 40), pygame.SRCALPHA)
        for i in range(12, 0, -1):
            pygame.draw.rect(surface, (206, 164, 96, max(3, 20 - i)),
                             (20 - i, 20 - i, width + 2 * i, height + 2 * i),
                             border_radius=8 + i)
        cache[key] = surface
        return surface

    def _ui_blit_shadow(self, rect: pygame.Rect, alpha: int = 80) -> None:
        shadow = self._ui_shadow(rect.w, rect.h, alpha)
        self.canvas.blit(shadow, (rect.x - 16, rect.y - 16 + 5))