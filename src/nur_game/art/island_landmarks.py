"""World-anchored memory scenery, drawn behind the player and real platforms."""

from functools import lru_cache

import pygame

from ..continuum import REGIONS
from . import islands


# The first four regions introduce the scenes that recur along the route.
GROUND = (
    (("terrain/jagged_rocks", 277, 115, 85), ("vegetation/floating_flowers", 459, 96, 76),
     ("structures/ancient_arches", 698, 212, 214), ("environmental_objects/broken_statues", 880, 115, 134)),
    (("structures/broken_pillars", 443, 151, 166), ("vegetation/floating_grass", 575, 129, 53)),
    (("vegetation/glowing_plants", 469, 117, 117),),
    (("vegetation/floating_grass", 408, 112, 48),),
)

# These are the drifting objects in the artwork, not loose plants or pickups.
REMNANTS = (
    (),
    (("environmental_objects/floating_clocks", 331, 278, 107, 107),),
    (("environmental_objects/floating_books", 634, 323, 159, 112),),
    (),
)

SKY_POS = ((338, 141), (443, 125), (384, 127), (379, 105))


def _place(board, name, x, y, width, height):
    sprite = islands.fitted(name, width, height)
    if sprite is not None:
        board.blit(sprite, (x, y))


def _bank(board, name, x, y, width, height):
    sprite = islands.landing_art(name) or islands.landing_art("terrain/floating_stone_platforms")
    if sprite is None:
        return False
    board.blit(pygame.transform.smoothscale(sprite, (width, height)), (x, y))
    return True


@lru_cache(maxsize=4)
def skyline(scene):
    """Whole groups bob together, well above the traversal lane."""
    board = pygame.Surface((350, 218), pygame.SRCALPHA)
    if scene == 0:
        _place(board, "structures/floating_ruins", 15, 8, 289, 190)
    elif scene == 1:
        if _bank(board, "terrain/hanging_cliffs", 11, 111, 114, 104):
            _place(board, "structures/floating_staircases", 52, 6, 232, 140)
    elif scene == 2:
        left = _bank(board, "terrain/broken_island_edges", 13, 56, 105, 80)
        right = _bank(board, "terrain/broken_island_edges", 224, 61, 105, 80)
        if left and right:
            _place(board, "structures/broken_bridges", 12, 7, 318, 170)
        _place(board, "terrain/suspended_pebbles", 109, 118, 132, 83)
    else:
        left = _bank(board, "terrain/floating_stone_platforms", 62, 26, 98, 39)
        right = _bank(board, "terrain/floating_stone_platforms", 171, 26, 98, 39)
        if left and right:
            _place(board, "structures/suspended_platforms", 42, 42, 237, 148)
        _place(board, "environmental_objects/floating_rocks", 271, 91, 72, 74)
    # Distant stairs and bridge lips must not read as the bright playable ledges.
    board.fill((182, 204, 222), special_flags=pygame.BLEND_RGB_MULT)
    board.set_alpha(142)
    return board


@lru_cache(maxsize=16)
def grounded_sprite(name, width, height):
    sprite = islands.fitted(name, width, height)
    if sprite is None:
        return None
    bounds = sprite.get_bounding_rect(min_alpha=64)
    if not bounds.w or not bounds.h:
        return None
    if name == "structures/ancient_arches":
        lantern = islands.fitted("environmental_objects/hanging_lanterns", 45, 74)
        if lantern is not None:
            # The chain starts under the center keystone (local y=55 in the arch PNG).
            sprite = sprite.copy()
            top = round(55 * sprite.get_height() / 232) - lantern.get_bounding_rect(min_alpha=64).top
            sprite.blit(lantern, (sprite.get_width() // 2 - lantern.get_width() // 2, top))
    return sprite.subsurface(bounds)


def draw_route(screen, camera, time):
    screen_width = screen.get_width()
    for region in REGIONS:
        local = camera - region.start
        if local >= 1000 or local + screen_width <= 0:
            continue
        scene = region.index % len(GROUND)
        sky_x, sky_y = SKY_POS[scene]
        bob, _ = islands.breeze(time, phase=region.index, height=4)
        screen.blit(skyline(scene), (round(sky_x - local), sky_y + bob))
        for name, x, width, height in GROUND[scene]:
            sx = round(x - local)
            if not -width < sx < screen_width + width:
                continue
            world_x = region.start + x
            supporting = next((r for r in region.terrain if r.h >= 30 and r.x <= world_x < r.x + r.w), None)
            if supporting is None:
                continue
            sprite = grounded_sprite(name, width, height)
            if sprite is not None:
                screen.blit(sprite, sprite.get_rect(midbottom=(sx, round(supporting.y) + 2)))
        for name, x, y, width, height in REMNANTS[scene]:
            float_y, _ = islands.breeze(time, phase=1.4, height=6)
            _place(screen, name, round(x - local) - width // 2, y + float_y, width, height)
