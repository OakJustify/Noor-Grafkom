"""Procedural obstacle generation using bounded math, not pure randomness.

Placement is driven by sine/cosine waves, radial gradients and grid snapping
so layouts feel authored yet varied. Every generator respects hard constraints:
level bounds, minimum spacing, spawn exclusion zones and per-type caps.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .base import Obstacle, ObstacleState
from .block import BlockObstacle
from .enemy import EnemyObstacle
from .manager import ObstacleManager
from .platform import PlatformObstacle
from .trap import TrapObstacle


@dataclass(slots=True)
class GenConstraints:
    """Hard bounds all generators must respect."""

    level_width: float
    level_height: float
    spawn_x: float
    spawn_y: float
    spawn_exclude_radius: float = 220.0
    margin: float = 60.0
    min_obstacle_spacing: float = 140.0
    max_blocks: int = 12
    max_platforms: int = 8
    max_traps: int = 6
    max_enemies: int = 6
    floor_y: float = 920.0
    static_platforms: list = None  # type: ignore[assignment]

    def __post_init__(self):
        if self.static_platforms is None:
            self.static_platforms = []


def _in_spawn_zone(x: float, y: float, c: GenConstraints) -> bool:
    return math.hypot(x - c.spawn_x, y - c.spawn_y) < c.spawn_exclude_radius


def _too_close(obs: Obstacle, others: list[Obstacle], c: GenConstraints) -> bool:
    for other in others:
        # Size-aware: required separation accounts for both obstacle sizes
        # plus a minimum buffer so they never visually overlap.
        req_dx = (obs.rect.width + other.rect.width) / 2 + c.min_obstacle_spacing * 0.25
        req_dy = (obs.rect.height + other.rect.height) / 2 + c.min_obstacle_spacing * 0.25
        if (abs(obs.rect.centerx - other.rect.centerx) < req_dx
                and abs(obs.rect.centery - other.rect.centery) < req_dy):
            return True
    # Also avoid overlapping static platforms (ground + floating ledges).
    for sp in (c.static_platforms or []):
        sx, sy, sw, sh = (sp[0], sp[1], sp[2], sp[3]) if not hasattr(sp, "x") else (sp.x, sp.y, sp.w, sp.h)
        if (abs(obs.rect.centerx - (sx + sw / 2)) < (obs.rect.width + sw) / 2 + 8
                and abs(obs.rect.centery - (sy + sh / 2)) < (obs.rect.height + sh) / 2 + 8):
            return True
    return False


def _clamp_x(x: float, w: float, c: GenConstraints) -> float:
    return max(c.margin, min(x, c.level_width - w - c.margin))


def _clamp_y(y: float, h: float, c: GenConstraints) -> float:
    return max(c.margin, min(y, c.level_height - h - c.margin))


def _wave_offset(index: int, total: int, amplitude: float, period: float) -> float:
    """Deterministic wave displacement based on index, not random."""
    return amplitude * math.sin(2.0 * math.pi * index / max(1, total) * period)


def generate_wave_platforms(
    manager: ObstacleManager,
    c: GenConstraints,
    count: int = 6,
    start_y: float | None = None,
    step_x: float | None = None,
    amplitude: float = 90.0,
    period: float = 2.0,
    platform_w: float = 120.0,
    platform_h: float = 22.0,
    speed: float = 50.0,
) -> list[PlatformObstacle]:
    """Arrange platforms along a sine wave across the level.

    Players must time jumps between crests and troughs. Deterministic given
    the same constraints — no RNG involved.
    """
    if start_y is None:
        # Place above the highest static platform so moving platforms don't
        # collide with the world geometry.
        if c.static_platforms:
            top = min(sp[1] if not hasattr(sp, "y") else sp.y for sp in c.static_platforms)
            start_y = top - 120.0
        else:
            start_y = c.floor_y - 180.0
    if step_x is None:
        step_x = (c.level_width - 2 * c.margin) / max(1, count - 1)

    created: list[PlatformObstacle] = []
    placed: list[Obstacle] = []

    for i in range(count):
        x = c.margin + i * step_x
        wave = _wave_offset(i, count, amplitude, period)
        y = start_y + wave
        x = _clamp_x(x, platform_w, c)
        y = _clamp_y(y, platform_h, c)

        if _in_spawn_zone(x + platform_w / 2, y, c):
            continue
        obs = PlatformObstacle(x, y, platform_w, platform_h,
                               patrol_start=(x, y),
                               patrol_end=(x + platform_w, y),
                               speed=speed)
        # Ensure the patrol path doesn't cross a static platform.
        blocked = False
        for sp in (c.static_platforms or []):
            sx, sy, sw, sh = (sp[0], sp[1], sp[2], sp[3]) if not hasattr(sp, "x") else (sp.x, sp.y, sp.w, sp.h)
            if (abs((sy + sh / 2) - y) < (platform_h + sh) / 2 + 8
                    and sx < x + platform_w + platform_w and sx + sw > x - platform_w):
                blocked = True
                break
        if blocked:
            continue
        if _too_close(obs, placed, c):
            continue
        if len(created) >= c.max_platforms:
            break
        manager.add(obs)
        created.append(obs)
        placed.append(obs)
    return created


def generate_ceiling_blocks(
    manager: ObstacleManager,
    c: GenConstraints,
    count: int = 5,
    y_from_top: float = 120.0,
    block_w: float = 100.0,
    block_h: float = 60.0,
    gap_variation: float = 0.0,
) -> list[BlockObstacle]:
    """Drop ceiling blocks at wave-modulated X positions.

    Creates ceiling hazards the player must duck under.
    """
    created: list[BlockObstacle] = []
    placed: list[Obstacle] = []
    step_x = (c.level_width - 2 * c.margin) / max(1, count - 1)

    for i in range(count):
        base_x = c.margin + i * step_x
        x = base_x + _wave_offset(i, count, gap_variation, 1.5)
        x = _clamp_x(x, block_w, c)
        y = c.margin

        if _in_spawn_zone(x + block_w / 2, y + block_h / 2, c):
            continue
        obs = BlockObstacle(x, y, block_w, block_h)
        if _too_close(obs, placed, c):
            continue
        if len(created) >= c.max_blocks:
            break
        manager.add(obs)
        created.append(obs)
        placed.append(obs)
    return created


def generate_radial_traps(
    manager: ObstacleManager,
    c: GenConstraints,
    center_x: float,
    center_y: float,
    radius: float = 260.0,
    count: int = 6,
    trap_w: float = 40.0,
    trap_h: float = 40.0,
    start_active_delay: float = 0.5,
) -> list[TrapObstacle]:
    """Place traps in a ring around a point — Limbo-style ring hazard.

    Angles are spaced evenly; activation is staggered by delay so the player
    must time movement through the ring.
    """
    created: list[TrapObstacle] = []
    placed: list[Obstacle] = []

    for i in range(count):
        angle = 2.0 * math.pi * i / max(1, count)
        x = center_x + math.cos(angle) * radius - trap_w / 2
        y = center_y + math.sin(angle) * radius - trap_h / 2
        x = _clamp_x(x, trap_w, c)
        y = _clamp_y(y, trap_h, c)

        if _in_spawn_zone(x + trap_w / 2, y + trap_h / 2, c):
            continue
        obs = TrapObstacle(x, y, trap_w, trap_h,
                           damage=1,
                           active_duration=1.0,
                           cooldown=2.0,
                           start_active=(i % 3 == 0))
        # Stagger activation so the player must time movement through the ring.
        if obs.state == ObstacleState.IDLE:
            obs.active_timer = start_active_delay * i
        if _too_close(obs, placed, c):
            continue
        if len(created) >= c.max_traps:
            break
        manager.add(obs)
        created.append(obs)
        placed.append(obs)
    return created


def generate_patrol_enemies(
    manager: ObstacleManager,
    c: GenConstraints,
    count: int = 4,
    y_level: float | None = None,
    patrol_len: float = 200.0,
    speed: float = 70.0,
    enemy_w: float = 32.0,
    enemy_h: float = 32.0,
) -> list[EnemyObstacle]:
    """Place patrolling enemies along a line with even spacing.

    Each enemy patrols back and forth over patrol_len pixels.
    """
    if y_level is None:
        y_level = c.floor_y - 60.0

    created: list[EnemyObstacle] = []
    placed: list[Obstacle] = []
    step_x = (c.level_width - 2 * c.margin) / max(1, count + 1)

    for i in range(1, count + 1):
        base_x = c.margin + i * step_x
        x = base_x - patrol_len / 2 + _wave_offset(i, count, 30.0, 1.0)
        x = _clamp_x(x, enemy_w, c)
        y = _clamp_y(y_level, enemy_h, c)

        if _in_spawn_zone(x + enemy_w / 2, y + enemy_h / 2, c):
            continue
        obs = EnemyObstacle(x, y, enemy_w, enemy_h,
                            patrol_start=(x, y),
                            patrol_end=(x + patrol_len, y),
                            speed=speed,
                            detection_radius=260.0)
        if _too_close(obs, placed, c):
            continue
        if len(created) >= c.max_enemies:
            break
        manager.add(obs)
        created.append(obs)
        placed.append(obs)
    return created


def generate_chapter_layout(
    manager: ObstacleManager,
    chapter_index: int,
    c: GenConstraints,
) -> dict[str, list]:
    """Authored procedural layout per chapter.

    chapter_index drives the math seed so each chapter gets a distinct but
    reproducible arrangement. Returns created obstacles by type.
    """
    # Use chapter_index as a deterministic "seed" for wave phases.
    phase = chapter_index * 0.7
    result: dict[str, list] = {
        "blocks": [],
        "platforms": [],
        "traps": [],
        "enemies": [],
    }

    # Base platforms across the level.
    result["platforms"] = generate_wave_platforms(
        manager, c,
        count=5 + chapter_index,
        amplitude=80.0 + chapter_index * 20.0,
        period=1.5 + phase,
        speed=40.0 + chapter_index * 10.0,
    )

    # Ceiling blocks on even chapters (Hollow Knight-style vertical threat).
    if chapter_index % 2 == 0:
        result["blocks"] = generate_ceiling_blocks(
            manager, c,
            count=3 + chapter_index // 2,
            y_from_top=100.0,
            gap_variation=40.0,
        )

    # Traps in rings on odd chapters (Limbo-style).
    if chapter_index % 2 == 1:
        cx = c.level_width * 0.5
        cy = c.floor_y - 200.0
        result["traps"] = generate_radial_traps(
            manager, c,
            center_x=cx,
            center_y=cy,
            radius=180.0 + chapter_index * 30.0,
            count=5 + chapter_index,
        )

    # Enemies — more on later chapters.
    result["enemies"] = generate_patrol_enemies(
        manager, c,
        count=2 + chapter_index,
        y_level=c.floor_y - 80.0 - chapter_index * 20.0,
        patrol_len=160.0 + chapter_index * 30.0,
        speed=60.0 + chapter_index * 15.0,
    )

    return result
