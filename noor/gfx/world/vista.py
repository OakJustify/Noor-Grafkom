"""Four-depth parallax vista ported from ``nur_game/vistas.py``.

v7.1 authored the scenery at 960x540. Tiles are scaled once to the v7 canvas
instead of scaling the whole frame every tick.
"""

from functools import lru_cache

import pygame

from . import islands
from .scenery import TILE, scenery_tile, sky_surface

AUTHORED = islands.VISTA_SIZE
GROUND_LINE = 593  # authored 445 at 540, scaled to a 720-high canvas


@lru_cache(maxsize=8)
def _scaled_tile(plane, chunk, seed, forest, size):
    layer = islands.tile(plane, chunk, seed, forest) if plane != 1 else None
    if layer is None:
        layer = scenery_tile(plane, chunk, seed, forest)
    return pygame.transform.smoothscale(layer, size)


class Vista:
    # front-to-back; painting runs in reverse
    parallax = (0.12, 0.82, 1.0, 1.12)

    def __init__(self, seed=0, forest=False, size=(1280, 720)):
        self.seed = int(seed)
        self.forest = bool(forest)
        self.size = size
        self.k = size[0] / AUTHORED[0]
        self.tile = round(TILE * self.k)
        sky = islands.image("background/dreamlike_sky") or sky_surface(AUTHORED, self.seed)
        self.sky = pygame.transform.smoothscale(sky, size)
        self.veils = {
            name: self._fit(islands.image(f"atmosphere/{name}"))
            for name in ("star_particles", "floating_clouds", "light_rays",
                         "wind_trails", "floating_particles")
        }
        # Bake the static (non-animated) layers into one opaque surface so the
        # per-frame cost is a single blit instead of 4 full-screen alpha blits.
        self.backdrop = self.sky.copy()
        stars = self.veils["star_particles"]
        if stars is not None:
            self.backdrop.blit(stars, (0, 0))
        clouds = self.veils["floating_clouds"]
        if clouds is not None:
            self.backdrop.blit(clouds, (round(48 * self.k), round(44 * self.k)))
            self.backdrop.blit(clouds, (round(512 * self.k), round(112 * self.k)))
        for name, x, y in (("light_rays", 436, 6), ("wind_trails", 298, 140),
                           ("floating_particles", 166, 111)):
            veil = self.veils[name]
            if veil is not None:
                self.backdrop.blit(veil, (round(x * self.k), round(y * self.k)))
        # All static layers baked; clouds no longer animate.
        self.veils = {}
        self.sky = None  # free the source; only the baked backdrop is needed

    def _fit(self, surface):
        return None if surface is None else pygame.transform.smoothscale(surface, self.size)

    def _plane(self, screen, camera, plane, speed, drift_time=None, y_offset=0):
        offset = round(camera * speed)
        first = offset // self.tile
        for chunk in range(first, first + 2):
            x = chunk * self.tile - offset
            if (plane == 3 and drift_time is not None
                    and islands.image("background/dreamlike_sky") is not None):
                islands.draw_islets(screen, x, chunk, self.seed, self.forest,
                                    drift_time, self.k)
            else:
                screen.blit(_scaled_tile(plane, chunk, self.seed, self.forest, self.size),
                            (x, y_offset))
        if plane == 4 and y_offset < 0:
            # The horizon is raised to meet the playable surface; extend the
            # mountain silhouette down instead of leaving a hard sky seam.
            tile = _scaled_tile(plane, first, self.seed, self.forest, self.size)
            color = tile.get_at((tile.get_width() // 2, tile.get_height() - 1))
            screen.fill(color, (0, screen.get_height() + y_offset,
                                screen.get_width(), -y_offset))

    def draw_background(self, screen, camera, drift_time=None, y_offset=0):
        screen.blit(self.backdrop, (0, 0))
        self._plane(screen, camera, 4, self.parallax[0], y_offset=y_offset)
        self._plane(screen, camera, 3, self.parallax[1], drift_time, y_offset)

    def draw_foreground(self, screen, camera):
        self._plane(screen, camera, 1, self.parallax[-1])
