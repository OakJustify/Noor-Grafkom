"""Seeded procedural monster designs.

This module keeps gameplay archetypes (``kind``) separate from visual identity.
A stable encounter identity produces a deterministic ``MonsterDesign``; the
renderer then turns that design into a cached Pygame surface.

No manual character art is required: body plan, palette, scale, limbs, eyes and
accessories are all derived from the seed.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from functools import lru_cache

import pygame

from ..illustration import Ink

PALETTES: tuple[tuple[tuple[int, int, int], ...], ...] = (
    ((34, 38, 54), (118, 108, 138), (246, 176, 126), (92, 160, 140)),
    ((42, 34, 48), (126, 98, 132), (236, 164, 118), (150, 104, 86)),
    ((30, 44, 52), (104, 126, 134), (244, 188, 132), (86, 148, 120)),
    ((38, 30, 44), (120, 96, 126), (232, 172, 122), (132, 118, 96)),
    ((28, 40, 46), (96, 118, 124), (240, 180, 128), (104, 156, 132)),
    ((44, 36, 44), (132, 108, 126), (248, 184, 136), (156, 124, 92)),
)


@dataclass(frozen=True)
class MonsterDesign:
    """Immutable visual identity for one monster instance."""

    seed: int
    body: int
    body_color: tuple[int, int, int]
    rim_color: tuple[int, int, int]
    light_color: tuple[int, int, int]
    accent_color: tuple[int, int, int]
    scale: float
    limb_count: int
    eye_count: int
    has_horns: bool
    has_wings: bool
    has_tail: bool
    has_spikes: bool
    motion: int


def _clamp_color(value: int) -> int:
    return max(0, min(255, int(value)))


def _vary(color: tuple[int, int, int], rng: random.Random, amount: int = 14) -> tuple[int, int, int]:
    return tuple(_clamp_color(channel + rng.randint(-amount, amount)) for channel in color)


def design_seed_for(kind: int, home: float, region: int = 0) -> int:
    """Convert a stable encounter identity into a deterministic seed."""
    return (int(kind) * 7919 + round(float(home) * 10.0) * 31 + int(region) * 97) & 0x7FFFFFFF


def generate_monster_design(seed: int) -> MonsterDesign:
    """Generate one immutable monster design from *seed*."""
    rng = random.Random(int(seed))
    palette = rng.choice(PALETTES)
    body = rng.randrange(8)
    return MonsterDesign(
        seed=int(seed),
        body=body,
        body_color=_vary(palette[0], rng),
        rim_color=_vary(palette[1], rng),
        light_color=_vary(palette[2], rng, 8),
        accent_color=_vary(palette[3], rng),
        scale=round(rng.uniform(0.78, 1.32), 3),
        limb_count=rng.choice((3, 4, 5, 6, 8)),
        eye_count=rng.choice((1, 2, 3)),
        has_horns=rng.random() < 0.42,
        has_wings=rng.random() < 0.34,
        has_tail=rng.random() < 0.52,
        has_spikes=rng.random() < 0.30,
        motion=rng.randrange(4),
    )


def _body_blob(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    art.ellipse(design.body_color, (x - 56, y - 72 + wave * 3, 112, 62))
    for n in range(design.limb_count):
        dx = (n - (design.limb_count - 1) / 2.0) * 17
        art.poly(design.body_color, [
            (x + dx, y - 32),
            (x + dx + wave * 5, y - 10),
            (x + dx + 13, y + 4),
            (x + dx - 4, y - 2),
        ])
    art.ellipse(design.rim_color, (x - 44, y - 68 + wave * 3, 90, 34), 2)


def _body_biped(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    for side in (-1, 1):
        knee = x + side * 34 + wave * side * 8
        art.poly(design.body_color, [
            (x + side * 14, y - 126),
            (knee, y - 66),
            (x + side * 46, y),
            (x + side * 32, y - 3),
            (knee - side * 9, y - 65),
        ])
        art.line(design.rim_color, (x + side * 18, y - 116), (knee, y - 65), 2)
    art.poly(design.body_color, [
        (x - 34, y - 138), (x - 18, y - 190), (x + 8, y - 208),
        (x + 32, y - 184), (x + 40, y - 128), (x, y - 106),
    ])
    art.ellipse((12, 23, 38), (x - 12, y - 184, 32, 56))


def _body_bell(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    art.poly(design.body_color, [
        (x - 7, 34), (x + 15, 32), (x + 72, 84), (x + 102, 174),
        (x + 70, 196), (x - 68, 200), (x - 106, 178), (x - 78, 88),
    ])
    art.poly(design.rim_color, [
        (x - 7, 34), (x + 15, 32), (x + 72, 84), (x + 102, 174),
        (x + 70, 196), (x - 68, 200), (x - 106, 178), (x - 78, 88),
    ], 2)
    for dx in (-44, -16, 18, 50):
        art.line(design.rim_color, (x + dx * 0.35, 68), (x + dx, 164), 2)
        art.line(design.body_color, (x + dx, 194), (x + dx + wave * 10, 248), 6)
    art.ellipse((15, 22, 37), (x - 42, 116, 84, 40))
    art.line(design.rim_color, (x, 0), (x + wave * 7, 46), 3)


def _body_centipede(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    count = max(5, design.limb_count + 2)
    for n in range(count):
        dx = x - 96 + n * 24
        sy = y - 28 + math.sin(wave * 0.8 + n) * 8
        art.ellipse(design.body_color, (dx - 16, sy - 16, 34, 26))
        art.ellipse(design.rim_color, (dx - 13, sy - 16, 28, 10), 2)
        for side in (-1, 1):
            art.line(design.body_color, (dx, sy), (dx + side * 10, sy + 26), 4)
            art.line(design.rim_color, (dx + side * 10, sy + 26), (dx + side * 18, sy + 20), 2)
    art.line(design.body_color, (x + 86, y - 38), (x + 112, y - 58), 3)


def _body_winged(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    art.poly(design.body_color, [
        (x - 12, y - 92), (x - 96, y - 148 - wave * 26), (x - 80, y - 72),
        (x - 40, y - 98), (x - 14, y - 54), (x + 6, y - 52), (x + 36, y - 94),
        (x + 90, y - 70), (x + 102, y - 148 - wave * 26), (x + 14, y - 94),
    ])
    for side in (-1, 1):
        art.line(design.rim_color, (x + side * 10, y - 88), (x + side * 88, y - 122 - wave * 22), 2)
        art.line(design.body_color, (x + side * 4, y - 56), (x + side * 22, y - 26), 5)
    art.ellipse(design.body_color, (x - 16, y - 104, 32, 34))


def _body_hunched(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    art.poly(design.body_color, [
        (x - 68, y - 68), (x - 14, y - 90), (x + 26, y - 72), (x + 58, y - 90),
        (x + 72, y - 60), (x + 60, y - 32), (x + 20, y - 46), (x - 40, y - 36),
    ])
    for dx in (-50, -30, 22, 44):
        art.poly(design.body_color, [
            (x + dx - 5, y - 44),
            (x + dx + 8, y - 45),
            (x + dx + wave * 9, y),
            (x + dx - 9 + wave * 9, y),
        ])
    art.line(design.body_color, (x - 56, y - 68), (x - 96, y - 106 + wave * 14), 7)
    art.line(design.rim_color, (x - 50, y - 64), (x - 18, y - 78), 2)
    art.poly(design.body_color, [(x + 30, y - 78), (x + 25, y - 112), (x + 46, y - 82)])


def _body_vine(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    art.poly(design.body_color, [
        (x - 15, y), (x - 30, y - 74), (x - 12, y - 158), (x - 20, y - 218),
        (x + 10, y - 232), (x + 28, y - 180), (x + 14, y - 70), (x + 32, y),
    ])
    for side in (-1, 1):
        for n in range(4):
            sy = y - 46 - n * 38
            art.line(design.body_color, (x, sy), (x + side * (36 + n * 14), sy - 38 + wave * 6), 9 - n)
            art.line(design.body_color, (x + side * (36 + n * 14), sy - 38 + wave * 6),
                     (x + side * (56 + n * 18), sy - 70), 4)
        for n in range(3):
            art.line(design.body_color, (x, y - 20), (x + side * (42 + n * 20), y - 5 - n * 4), 6)
    art.ellipse((15, 22, 37), (x - 10, y - 166, 22, 36))


def _body_orb(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    cy = y - 66
    art.ellipse(design.body_color, (x - 62, cy - 62, 124, 124))
    art.ellipse(design.rim_color, (x - 54, cy - 54, 108, 108), 4)
    for n in range(10):
        angle = (n + wave * 0.5) * math.tau / 10.0
        art.line(design.rim_color,
                 (x + math.cos(angle) * 24, cy + math.sin(angle) * 24),
                 (x + math.cos(angle) * 56, cy + math.sin(angle) * 56), 3)
        art.line(design.body_color,
                 (x + math.cos(angle) * 56, cy + math.sin(angle) * 56),
                 (x + math.cos(angle + 0.18) * 78, cy + math.sin(angle + 0.18) * 78), 5)
    art.ellipse(design.light_color, (x - 18, cy - 12, 36, 22))
    art.ellipse((15, 22, 37), (x - 6, cy - 11, 12, 20))


_BODY_RENDERERS = (
    _body_blob,
    _body_biped,
    _body_bell,
    _body_centipede,
    _body_winged,
    _body_hunched,
    _body_vine,
    _body_orb,
)


@dataclass(frozen=True)
class _BodyAnchor:
    """Attachment points for one body plan, relative to its ground origin."""

    eye: tuple[int, int]
    eye_span: int
    horn: tuple[int, int]
    wing: tuple[int, int]
    tail: tuple[int, int]
    tail_dir: int
    spike: tuple[int, int]


_BODY_ANCHORS: tuple[_BodyAnchor, ...] = (
    # blob: low round body, face near the top of the mass
    _BodyAnchor((0, -50), 18, (0, -74), (0, -45), (0, -20), -1, (0, -72)),
    # biped: tall torso with a dark head at y-184..y-128
    _BodyAnchor((0, -160), 10, (0, -190), (0, -155), (0, -120), -1, (0, -165)),
    # bell: broad hanging bell with a glowing mouth around y-96
    _BodyAnchor((0, -136), 16, (0, -192), (0, -132), (0, -52), 1, (0, -182)),
    # centipede: head at the right tip, body along y-28
    _BodyAnchor((88, -38), 6, (88, -44), (0, -45), (-60, -28), -1, (0, -45)),
    # winged: built-in wings, face at y-104..y-70
    _BodyAnchor((0, -92), 8, (0, -104), (0, -92), (0, -45), -1, (0, -70)),
    # hunched: head on the right shoulder at x+50, y-66
    _BodyAnchor((44, -68), 7, (38, -80), (0, -80), (-55, -50), -1, (0, -78)),
    # vine: tall trunk with a face at y-166..y-130
    _BodyAnchor((0, -154), 8, (0, -190), (0, -150), (0, -20), 1, (0, -170)),
    # orb: ring body with a mouth near its centre
    _BodyAnchor((0, -95), 14, (0, -126), (0, -66), (0, -10), 1, (0, -120)),
)


def _accessories(art: Ink, design: MonsterDesign, x: int, y: int, wave: float) -> None:
    anchor = _BODY_ANCHORS[design.body % len(_BODY_ANCHORS)]
    if design.has_horns:
        hx, hy = x + anchor.horn[0], y + anchor.horn[1]
        for side in (-1, 1):
            art.poly(design.accent_color, [
                (hx + side * 14, hy),
                (hx + side * 26, hy - 36),
                (hx + side * 8, hy - 16),
            ])
    if design.has_wings and design.body not in (4,):
        wx, wy = x + anchor.wing[0], y + anchor.wing[1]
        for side in (-1, 1):
            art.poly(design.accent_color, [
                (wx + side * 18, wy),
                (wx + side * 86, wy - 50 - wave * 18),
                (wx + side * 72, wy + 20),
            ], 1)
    if design.has_tail:
        tx, ty = x + anchor.tail[0], y + anchor.tail[1]
        points = [(tx, ty)]
        for n in range(1, 6):
            points.append((tx + anchor.tail_dir * n * 11,
                           ty - 6 - n * 13 + wave * (3 if n % 2 else -3)))
        for i in range(len(points) - 1):
            art.line(design.body_color, points[i], points[i + 1], max(2, 7 - i))
    if design.has_spikes:
        sx, sy = x + anchor.spike[0], y + anchor.spike[1]
        for n in range(design.limb_count):
            dx = sx - 48 + n * (96 // max(1, design.limb_count - 1))
            art.poly(design.accent_color, [
                (dx - 4, sy),
                (dx, sy - 22),
                (dx + 4, sy),
            ])


def _eyes(art: Ink, design: MonsterDesign, x: int, y: int, body: int) -> None:
    anchor = _BODY_ANCHORS[body % len(_BODY_ANCHORS)]
    eye_x, eye_y = x + anchor.eye[0], y + anchor.eye[1]
    span = anchor.eye_span if design.eye_count > 1 else 0
    start = eye_x - span * (design.eye_count - 1) / 2.0
    for i in range(design.eye_count):
        ex = int(start + i * span)
        art.ellipse(design.light_color, (ex - 4, eye_y - 3, 8, 6))
        art.ellipse((15, 22, 37), (ex - 2, eye_y - 2, 4, 4))


@lru_cache(maxsize=512)
def _render_cached(design: MonsterDesign, frame: int, facing_right: bool) -> pygame.Surface:
    art = Ink((240, 270))
    x, y = 120, 232
    wave = math.sin(frame * math.tau / 8.0)
    renderer = _BODY_RENDERERS[design.body % len(_BODY_RENDERERS)]
    renderer(art, design, x, y, wave)
    _accessories(art, design, x, y, wave)
    _eyes(art, design, x, y, design.body)
    image = art.finish()
    if not facing_right:
        image = pygame.transform.flip(image, True, False)
    return image


def render_monster_design(design: MonsterDesign, frame: int = 0, facing_right: bool = True) -> pygame.Surface:
    """Render and cache one frame of *design*."""
    return _render_cached(design, int(frame) % 8, bool(facing_right))


def creature_sprite_for_design(design: MonsterDesign, frame: int = 0, facing_right: bool = True) -> pygame.Surface:
    """Compatibility alias for render_monster_design."""
    return render_monster_design(design, frame, facing_right)


def monster_sprite(design: MonsterDesign, animator=None) -> pygame.Surface:
    """Render a design using an optional animator for frame/facing."""
    frame = 0
    facing_right = True
    if animator is not None:
        try:
            frame = animator.frame()
        except (AttributeError, TypeError, RuntimeError):
            frame = 0
        facing_right = bool(getattr(animator, "facing_right", True))
    return creature_sprite_for_design(design, frame, facing_right)


__all__ = [
    "MonsterDesign",
    "creature_sprite_for_design",
    "design_seed_for",
    "generate_monster_design",
    "monster_sprite",
    "render_monster_design",
]
