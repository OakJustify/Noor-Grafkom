"""Obstacle package: blocked terrain, moving platforms, traps and enemies.

Integrates with pygame via Rect-based collision and surface blitting.
Inspired by Hollow Knight, Hollow Knight: Silksong and Limbo — obstacles are
readable silhouettes that force player decisions, not just decoration.
"""

from __future__ import annotations

from .base import Obstacle, ObstacleKind, ObstacleState
from .block import BlockObstacle
from .enemy import EnemyObstacle
from .manager import ObstacleManager
from .platform import PlatformObstacle
from .procgen import (
    GenConstraints,
    generate_ceiling_blocks,
    generate_chapter_layout,
    generate_patrol_enemies,
    generate_radial_traps,
    generate_wave_platforms,
)
from .trap import TrapObstacle

__all__ = [
    "BlockObstacle",
    "EnemyObstacle",
    "GenConstraints",
    "Obstacle",
    "ObstacleKind",
    "ObstacleManager",
    "ObstacleState",
    "PlatformObstacle",
    "TrapObstacle",
    "generate_ceiling_blocks",
    "generate_chapter_layout",
    "generate_patrol_enemies",
    "generate_radial_traps",
    "generate_wave_platforms",
]
