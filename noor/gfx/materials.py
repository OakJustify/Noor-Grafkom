"""Terrain skins ported from v7.1 (nur_game/materials.py + illustration.Ink).

SciPy's gaussian_filter is replaced with an FFT low-pass so v7 keeps its
numpy-only dependency set; the result is the same wrapped coherent field.
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
import pygame

# (base, face, edge) — dark body, mid face, bright walkable rim.
MATERIALS = {
    "wood": ((66, 57, 44), (108, 87, 55), (191, 167, 112)),
    "moss": ((42, 60, 51), (68, 86, 63), (160, 190, 127)),
    "stone": ((47, 61, 62), (76, 93, 89), (169, 183, 147)),
    "metal": ((37, 56, 64), (68, 93, 96), (171, 196, 174)),
    "tile": ((52, 72, 69), (89, 114, 103), (193, 201, 162)),
}

# Biome decor palette -> v7.1 material family.
BIOME_MATERIAL = {
    "haven": "moss", "grove": "moss", "taiga": "moss",
    "canyon": "wood", "mire": "stone", "ruins": "metal",
    "fractured_grove": "metal", "fractured_waste": "stone",
    "labyrinth_mire": "stone", "labyrinth_taiga": "metal",
    "end_void": "tile",
}


def biome_material(decor_palette: str) -> str:
    return BIOME_MATERIAL.get(decor_palette, "wood")


# Worldgen tile material -> v7.1 skin family (keeps per-tile variation visible).
TILE_SKIN = {
    "grass": "moss", "soil": "wood", "sand": "wood",
    "gravel": "stone", "rock": "stone", "water": "metal",
}


def tile_skin(tile_material: str, fallback: str = "wood") -> str:
    return TILE_SKIN.get(tile_material, fallback)


class Ink:
    """Draw at double resolution, then resolve edges with a smooth downsample."""

    def __init__(self, size):
        self.size = size
        self.surface = pygame.Surface((size[0] * 2, size[1] * 2), pygame.SRCALPHA)

    def rect(self, colour, rect, width=0, radius=0):
        pygame.draw.rect(self.surface, colour, tuple(round(v * 2) for v in rect),
                         width * 2, border_radius=radius * 2)

    def ellipse(self, colour, rect, width=0):
        pygame.draw.ellipse(self.surface, colour, tuple(round(v * 2) for v in rect), width * 2)

    def poly(self, colour, points, width=0):
        pygame.draw.polygon(self.surface, colour,
                            [(round(x * 2), round(y * 2)) for x, y in points], width * 2)

    def line(self, colour, start, end, width=1):
        pygame.draw.line(self.surface, colour, tuple(round(v * 2) for v in start),
                         tuple(round(v * 2) for v in end), width * 2)

    def finish(self):
        return pygame.transform.smoothscale(self.surface, self.size)


def coherent_field(size, seed, scales=(2, 7, 18)):
    """Periodic x/y texture suitable for seamless material tiles."""
    rng = np.random.default_rng(seed % (2 ** 64))
    field = np.zeros(size)
    fy = np.fft.fftfreq(size[0])[:, None]
    fx = np.fft.rfftfreq(size[1])[None, :]
    for scale, weight in zip(scales, (0.55, 0.30, 0.15)):
        layer = rng.normal(size=size)
        # Gaussian blur with wrap = multiply by a Gaussian in frequency space.
        kernel = np.exp(-2.0 * math.pi ** 2 * scale ** 2 * (fx ** 2 + fy ** 2))
        layer = np.fft.irfft2(np.fft.rfft2(layer) * kernel, s=size)
        field += layer / max(1e-6, layer.std()) * weight
    return np.clip(field / 2.5, -1, 1)


@lru_cache(maxsize=40)
def material_tile(material, seed):
    base, face, edge = MATERIALS[material]
    field = coherent_field((64, 48), seed, scales=(1, 3, 9))
    pixels = np.clip(np.array(face) + field[:, :, None] * 19, 0, 255).astype(np.uint8)
    tile = pygame.transform.smoothscale(
        pygame.surfarray.make_surface(pixels), (128, 96))
    if pygame.display.get_surface() is not None:
        tile = tile.convert_alpha()
    art = Ink(tile.get_size())
    if material in ("wood", "moss"):
        for y in (0, 24, 48, 72):
            art.line((*base, 210), (0, y), (128, y), 2)
            for index in range(3):
                sy = y + 6 + index * 5
                art.line((*base, 110), (0, sy), (128, sy + math.sin(index + seed) * 2))
            x = 26 if y % 48 else 89
            art.line((*base, 200), (x, y), (x, y + 24))
            art.ellipse((*edge, 100), (x + 4, y + 8, 2, 2))
    else:
        for y in (0, 32, 64):
            art.line((*base, 190), (0, y), (128, y), 2)
            for x in (0, 64, 128):
                tx = x + (32 if y == 32 else 0)
                art.line((*base, 160), (tx, y), (tx, y + 32), 2)
                art.line((*edge, 65), (tx + 6, y + 4), (tx + 54, y + 4))
    tile.blit(art.finish(), (0, 0))
    return tile


@lru_cache(maxsize=160)
def platform_sprite(width, height, material, seed):
    """Pivot (6, 4) is the physical top-left; supports are purely decorative."""
    base, face, edge = MATERIALS[material]
    art = Ink((width + 12, height + 34))
    x, y = 6, 4
    art.rect((9, 21, 24, 115), (x + 2, y + 5, width, height + 3), radius=3)
    art.rect(base, (x, y, width, height), radius=2)
    art.rect(face, (x + 2, y + 3, max(1, width - 4), max(1, height - 6)), radius=2)
    art.line(edge, (x, y), (x + width - 1, y), 2)
    art.line((*edge, 120), (x + 2, y + 3), (x + width - 3, y + 3))
    for dx in range(12, width - 4, 23):
        sy = y + 7 + (dx + seed) % max(1, height - 9)
        art.line((*base, 170), (x + dx, sy), (x + min(width - 5, dx + 17), sy))
    for dx in (9, max(10, width - 13)):
        art.ellipse((25, 43, 43), (x + dx, y + 7, 4, 4))
        art.line((*edge, 160), (x + dx, y + 7), (x + dx + 2, y + 7))
        art.poly((31, 49, 48, 210), [(x + dx - 1, y + height),
                                    (x + dx + 18, y + height), (x + dx + 2, y + height + 19)])
    if material == "moss":
        for dx in range(18, width - 6, 34):
            art.line((104, 147, 96, 180), (x + dx, y + 2), (x + dx - 3, y + 8), 2)
            art.line((43, 78, 66, 170), (x + dx, y + height), (x + dx - 2, y + height + 14), 2)
    return art.finish()
