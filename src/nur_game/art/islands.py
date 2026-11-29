"""Cached Pygame views of the Pycairo archive. No Cairo dependency at runtime."""

import json
from functools import lru_cache
from math import floor, sin
from random import Random

import pygame

from .. import config


PACK = config.ROOT / "cairo" / "assets" / "floating_islands"
ROCK = (59, 59, 54)
RIM = (185, 196, 159)
ISLETS = (
    ("Pulau Rimbun", "terrain/floating_soil_islands", "vegetation/small_trees", "vegetation/hanging_roots"),
    ("Teras Pinus", "terrain/mossy_terrace", "vegetation/windswept_pine", "vegetation/hanging_vines"),
    ("Pulau Birch", "terrain/mossy_terrace", "vegetation/birch_grove", None),
    ("Pulau Gelagah", "terrain/split_slate_island", "vegetation/reed_flower_patch", None),
    ("Batu Penanda", "terrain/split_slate_island", "structures/waystone_cairn", "environmental_objects/wind_chime"),
    ("Pulau Album", "terrain/floating_stone_platforms", "environmental_objects/closed_memory_album", None),
)


@lru_cache(maxsize=48)
def image(name):
    try:
        return pygame.image.load(str(PACK / f"{name}.png")).convert_alpha()
    except (OSError, pygame.error):
        return None


@lru_cache(maxsize=72)
def fitted(name, width, height):
    sprite = image(name)
    if sprite is None:
        return None
    w, h = sprite.get_size()
    factor = min(width / w, height / h)
    return pygame.transform.smoothscale(sprite, (max(1, round(w * factor)), max(1, round(h * factor))))


@lru_cache(maxsize=1)
def manifest():
    try:
        data = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


@lru_cache(maxsize=8)
def landing_art(name):
    sprite = image(name)
    if sprite is None:
        return None
    try:
        left, right, y = manifest()[f"{name}.png"]["landing"][0]
        area = pygame.Rect(left, y, right - left, sprite.get_height() - y)
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    return sprite.subsurface(area) if area.w > 0 and area.h > 0 and sprite.get_rect().contains(area) else None


@lru_cache(maxsize=64)
def ledge_sprite(width, height, variant, max_height=None):
    standard, alternate = (("floating_soil_islands", "mossy_terrace") if width >= 190 else
                           ("floating_stone_platforms", "split_slate_island"))
    sprite = landing_art(f"terrain/{alternate if variant else standard}") or landing_art(f"terrain/{standard}")
    if sprite is None:
        return None
    depth = max(24, min(66, round(width * 0.24)))
    if max_height is not None:
        depth = min(depth, max(0, max_height - height))
    ledge = pygame.transform.smoothscale(sprite, (width, height + depth))
    if variant == 0:
        fissures = fitted("terrain/cracked_ground", max(1, width - 16), 23)
        if fissures is not None:
            ledge.blit(fissures, (8, 6))
    return ledge


@lru_cache(maxsize=2)
def floor_sprite(mirrored):
    sprite = landing_art("terrain/floating_soil_islands")
    if sprite is None:
        return None
    # The continuous road is solid underneath its visible layers of sediment.
    art = pygame.transform.smoothscale(sprite, (352, 148))
    if mirrored:
        art = pygame.transform.flip(art, True, False)
    return art


def draw_island_terrain(screen, rect, x, *, saws=()):
    ground = pygame.Rect(x, round(rect.y), round(rect.w), round(rect.h))
    if ground.h < 30:
        # Only shorten the decorative rock hanging beneath a real collision box.
        max_height = min((floor(oy - radius) - ground.y - 3
                          for ox, oy, radius, travel, _ in saws
                          if rect.x < ox + travel + radius and rect.x + rect.w > ox - travel - radius
                          and oy - radius >= rect.y + rect.h), default=None)
        art = ledge_sprite(ground.w, ground.h, round(rect.x) // 80 % 2, max_height)
        if art is None:
            return False
        pygame.draw.rect(screen, ROCK, ground)
        screen.blit(art, ground.topleft)
    else:
        art = floor_sprite(False)
        if art is None:
            return False
        pygame.draw.rect(screen, ROCK, ground)
        stride = art.get_width()
        first = max(0, -ground.x // stride)
        stop = min(ground.right, screen.get_width())
        for cell, col in enumerate(range(ground.x + first * stride, stop, stride), first):
            tile = floor_sprite(bool(cell % 2))
            if tile is not None:
                screen.blit(tile, (col, ground.y), (0, 0, min(stride, ground.right - col), ground.h))
    pygame.draw.line(screen, RIM, ground.topleft, (ground.right - 1, ground.y), 2)
    return True


def _mount(board, name, anchor, box, tilt):
    sprite = image(name)
    entry = manifest().get(f"{name}.png")
    if sprite is None or not isinstance(entry, dict):
        return
    pivot = entry.get("pivot")
    if (not isinstance(pivot, list) or len(pivot) != 2 or
            not all(type(unit) is int for unit in pivot) or not sprite.get_rect().collidepoint(pivot)):
        return
    piece = fitted(name, *box)
    if piece is None:
        return
    w, h = piece.get_size()
    offset = pygame.Vector2(pivot[0] * w / sprite.get_width() - w / 2,
                            pivot[1] * h / sprite.get_height() - h / 2)
    if tilt:
        piece = pygame.transform.rotate(piece, tilt)
        offset = offset.rotate(-tilt)
    pivot_target = pygame.Vector2(anchor) - offset
    board.blit(piece, piece.get_rect(center=(round(pivot_target.x), round(pivot_target.y))))


@lru_cache(maxsize=60)
def islet_sprite(style, tilt, zoom):
    _, base, upper, hanging = ISLETS[style]
    rock = landing_art(base)
    if rock is None:
        return None
    board = pygame.Surface((118 * zoom, 120 * zoom), pygame.SRCALPHA)
    if hanging:
        # Paint the roots or chime behind the rock so the attachment is buried in it.
        _mount(board, hanging, (59 * zoom, 77 * zoom), (57 * zoom, 36 * zoom), -tilt)
    board.blit(pygame.transform.smoothscale(rock, (108 * zoom, 49 * zoom)), (5 * zoom, 64 * zoom))
    sway = tilt if upper.startswith("vegetation/") else 0
    _mount(board, upper, (59 * zoom, 66 * zoom), (76 * zoom, 60 * zoom), sway)
    return board


@lru_cache(maxsize=1)
def available_islets():
    return tuple(i for i, (_, base, upper, _) in enumerate(ISLETS)
                 if landing_art(base) is not None and image(upper) is not None)


def breeze(time, phase: float = 0, height=5):
    """One offset per assembly; the rock, roots and props share that origin."""
    if time is None:
        return 0, 0
    return round(height * sin(time * 1.3 + phase)), round(2 * sin(time * 1.65 + phase)) * 2


@lru_cache(maxsize=96)
def _islet_positions(chunk, seed, forest):
    rng = Random(seed + 371 * chunk + 23757)
    return tuple(((chunk + i + 2 * forest) % len(ISLETS), x + rng.randrange(-16, 17),
                  rng.randrange(155, 278), rng.uniform(0, 6))
                 for i, x in enumerate((40, 218, 393, 571, 770)))


def draw_islets(screen, x_offset, chunk, seed, forest, time=None):
    for style, x, y, phase in _islet_positions(chunk, seed, forest):
        if not -118 < x + x_offset < screen.get_width():
            continue
        bob, sway = breeze(time, phase)
        sprite = islet_sprite(style, sway, 1)
        if sprite is not None:
            screen.blit(sprite, (x + x_offset, y + bob))


@lru_cache(maxsize=20)
def tile(plane, chunk, seed, forest):
    if image("background/dreamlike_sky") is None:
        return None
    board = pygame.Surface(config.SIZE, pygame.SRCALPHA)
    rng = Random(seed + 371 * chunk + 7919 * plane)
    if plane == 4:
        mountains = image("background/abstract_mountains")
        if mountains is not None:
            if chunk % 2:
                mountains = pygame.transform.flip(mountains, True, False)
            board.blit(mountains, (0, 229))
        islands = image("background/distant_floating_islands")
        if islands is not None:
            if rng.randrange(2):
                islands = pygame.transform.flip(islands, True, False)
            board.blit(islands, (0, rng.randrange(37, 95)))
        ruin = fitted("background/distant_ruins", 346, 166)
        stone = fitted("background/large_floating_rocks", 190, 148)
        if ruin is not None:
            board.blit(ruin, (rng.randrange(34, 264), rng.randrange(113, 198)))
        if stone is not None:
            board.blit(stone, (rng.randrange(610, 751), rng.randrange(177, 257)))
        fog = image("atmosphere/atmospheric_fog")
        if fog is not None:
            board.blit(fog, (0, 175))
    else:
        draw_islets(board, 0, chunk, seed, forest)
    return board
