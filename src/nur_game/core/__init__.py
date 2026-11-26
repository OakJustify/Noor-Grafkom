"""Core shared constants, layer matrix, and tag definitions for NUR."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum


class Layer(IntEnum):
    """Collision layers (bitmasks). Immutable — both agents must honor."""
    STANDABLE = 7      # Platforms, player ground check, monster spawn validation
    OBSTACLE = 8       # Obstacles, player/monster collision
    MONSTER = 9        # Monster colliders
    PLAYER = 10        # Player collider
    LANTERN_LIGHT = 11 # Light detection (LOS)
    PUZZLE = 12        # Puzzle triggers, pressure plates
    PHANTOM = 13       # Hallucination phantoms (render only, no collision)


class Tag(str, Enum):
    """GameObject tags. Immutable."""
    PLATFORM = "Platform"
    OBSTACLE = "Obstacle"
    MONSTER = "Monster"
    PLAYER = "Player"
    LANTERN = "Lantern"
    PUZZLE_ELEMENT = "PuzzleElement"
    SANITY_PICKUP = "SanityPickup"
    GATE = "Gate"
    PATROL_POINT = "PatrolPoint"


class AnimatorParam(str, Enum):
    """Animator parameter names. Immutable — used by AnimatorControllers."""
    SPEED = "Speed"
    IS_FLEEING = "IsFleeing"
    FACING_RIGHT = "FacingRight"
    SANITY_INTENSITY = "SanityIntensity"


@dataclass(frozen=True)
class SpawnConfig:
    """Shared spawn configuration constants."""
    MIN_RADIUS: float = 12.0
    MAX_RADIUS: float = 25.0
    MAX_SAME_TYPE_ALIVE: int = 3
    PREWARM_PER_TYPE: int = 5
    MAX_ATTEMPTS_PER_SPAWN: int = 10
    SPAWN_CHECK_RADIUS: float = 1.5


@dataclass(frozen=True)
class SanityConfig:
    """Shared sanity/hallucination constants."""
    MAX_SANITY: float = 100.0
    BASE_DRAIN: float = 0.05
    HALLUCINATION_DRAIN_PER_SEC: float = 5.0
    HALLUCINATION_COOLDOWN: float = 3.0
    LANTERN_DIM_MULTIPLIER: float = 1.5
    MAX_LANTERN_MULTIPLIER: float = 3.0
    MULTIPLIER_STEP: float = 0.2
    BREAK_POINTS: tuple[float, ...] = (75.0, 50.0, 25.0, 0.0)


@dataclass(frozen=True)
class MonsterAIConfig:
    """Shared monster AI constants."""
    DETECTION_RADIUS: float = 320.0
    SAFE_DISTANCE: float = 480.0
    PATROL_RANGE: float = 140.0
    PATROL_SPEED: float = 25.0
    FLEE_SPEED: float = 205.0
    RETURN_SPEED: float = 70.0
    TURN_SPEED: float = 360.0  # deg/s
    BRIGHTNESS_DETECT: float = 0.3
    BRIGHTNESS_FLEE: float = 0.5


# Re-export for convenience
__all__ = [
    "Layer",
    "Tag",
    "AnimatorParam",
    "SpawnConfig",
    "SanityConfig",
    "MonsterAIConfig",
]