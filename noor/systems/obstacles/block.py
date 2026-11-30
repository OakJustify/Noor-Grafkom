"""BlockObstacle: solid, immovable terrain. Hollow Knight-style walls/floors."""

from __future__ import annotations

import pygame

from ..config import VIRTUAL_SIZE
from .base import Obstacle, ObstacleKind


class BlockObstacle(Obstacle):
    """A solid block the player cannot pass through.

    Visual language:
      - Thick dark outer edge (readable silhouette against teal background).
      - Slightly lighter top rim so the walkable edge is obvious.
      - Interior texture hint (cracks or grain) kept minimal so it never reads
        as interactive decoration.
    """

    def __init__(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        damage: int = 0,
        knockback: tuple[float, float] = (0.0, 0.0),
        rim_colour: tuple[int, int, int] = (98, 108, 94),
        body_colour: tuple[int, int, int] = (12, 14, 18),
        top_colour: tuple[int, int, int] = (235, 229, 211),
    ) -> None:
        super().__init__(
            kind=ObstacleKind.BLOCK,
            rect=pygame.Rect(int(x), int(y), int(w), int(h)),
            damage=damage,
            knockback=knockback,
        )
        self.rim_colour = rim_colour
        self.body_colour = body_colour
        self.top_colour = top_colour

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0,
             camera_y: float = 0.0) -> None:
        r = self.screen_rect(camera_x, camera_y)
        if r.right < -40 or r.left > VIRTUAL_SIZE[0] + 40:
            return
        # Body.
        pygame.draw.rect(surface, self.body_colour, r)
        # Top rim — the "readable edge" principle from Hollow Knight.
        pygame.draw.line(surface, self.top_colour, r.topleft, r.topright, 2)
        # Bottom lip gives depth so it does not look like a flat decal.
        lip = pygame.Rect(r.left, r.bottom - 3, r.width, 3)
        pygame.draw.rect(surface, (6, 7, 9), lip)
        # Subtle vertical seam every 64 px (break up large walls).
        if r.width > 64:
            for x in range(r.left + 64, r.right, 64):
                pygame.draw.line(surface, (22, 26, 22), (x, r.top), (x, r.bottom), 1)
