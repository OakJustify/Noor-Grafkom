"""Threat director (Python F2).

Coordinates spawn waves, ambush patterns, and strategic positioning
based on lantern state and player progress.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import TYPE_CHECKING
import math
import random

if TYPE_CHECKING:
    from .spawner import DynamicThreatSpawner, MonsterPrefab
    from .config import SpawnConfig, LanternState
    from ..monsters import MonsterAI, MonsterAIConfig


class DirectorPhase(IntEnum):
    """Director operational phases."""
    DORMANT = 0      # Lantern bright, minimal spawns
    PROBING = 1      # Lantern dimming, testing player
    HUNTING = 2      # Lantern dim, active pursuit
    SIEGE = 3        # Lantern critical, overwhelming force


@dataclass
class WavePattern:
    """A spawn wave pattern definition."""
    name: str
    min_lantern: float
    max_lantern: float
    prefab_weights: dict[str, float]  # variant -> weight
    count_range: tuple[int, int]
    interval: float
    formation: str = "scatter"  # scatter, flank, ambush, surround


class ThreatDirector:
    """High-level threat orchestration.

    Manages wave patterns, tracks player pressure, and coordinates
    with DynamicThreatSpawner for tactical spawns.
    """

    def __init__(self, spawner: "DynamicThreatSpawner", config: "SpawnConfig"):
        self.spawner = spawner
        self.config = config
        self._patterns: list[WavePattern] = []
        self._current_phase = DirectorPhase.DORMANT
        self._phase_timer = 0.0
        self._wave_cooldown = 0.0
        self._pressure = 0.0  # 0.0 = safe, 1.0 = maximum threat

    def register_pattern(self, pattern: WavePattern) -> None:
        """Register a wave pattern."""
        self._patterns.append(pattern)

    def _evaluate_phase(self, lantern: "LanternState") -> DirectorPhase:
        """Determine current director phase from lantern state."""
        brightness = lantern.normalized_brightness
        if brightness > 0.7:
            return DirectorPhase.DORMANT
        elif brightness > 0.4:
            return DirectorPhase.PROBING
        elif brightness > 0.15:
            return DirectorPhase.HUNTING
        return DirectorPhase.SIEGE

    def _active_patterns(self, lantern: "LanternState") -> list[WavePattern]:
        """Get patterns valid for current lantern state."""
        return [p for p in self._patterns
                if p.min_lantern <= lantern.normalized_brightness <= p.max_lantern]

    def update(self, dt: float, lantern: "LanternState",
               player_pos: tuple[float, float],
               active_monsters: list["MonsterAI"]) -> dict:
        """Update director state and trigger waves if needed.

        Returns dict with spawn commands and phase info.
        """
        self._phase_timer += dt
        self._wave_cooldown = max(0.0, self._wave_cooldown - dt)

        new_phase = self._evaluate_phase(lantern)
        phase_changed = new_phase != self._current_phase
        if phase_changed:
            self._current_phase = new_phase
            self._phase_timer = 0.0

        # Calculate pressure (0-1)
        brightness = lantern.normalized_brightness
        self._pressure = max(0.0, min(1.0, 1.0 - brightness * 0.5))

        result = {
            "phase": self._current_phase.name,
            "phase_timer": self._phase_timer,
            "pressure": self._pressure,
            "phase_changed": phase_changed,
            "spawns": [],
        }

        # Check for wave triggers
        if self._wave_cooldown <= 0:
            patterns = self._active_patterns(lantern)
            if patterns:
                import random
                pattern = random.choice(patterns)
                count = random.randint(*pattern.count_range)

                # Select prefabs from pattern weights
                prefabs = []
                variants = list(pattern.prefab_weights.keys())
                weights = list(pattern.prefab_weights.values())
                total = sum(weights)

                for _ in range(count):
                    if not variants:
                        break
                    r = random.uniform(0, total)
                    cumulative = 0.0
                    for i, (var, w) in enumerate(zip(variants, weights)):
                        cumulative += w
                        if r <= cumulative:
                            # Find matching prefab in spawner
                            for p in self.spawner._prefabs:
                                if p.variant == var:
                                    prefabs.append(p)
                                    break
                            break

                if prefabs:
                    # Generate positions based on formation
                    spawns = self._generate_formation(pattern.formation, prefabs,
                                                     player_pos, lantern)
                    result["spawns"] = spawns
                    result["wave_name"] = pattern.name
                    self._wave_cooldown = pattern.interval

        return result

    def _generate_formation(self, formation: str, prefabs: list["MonsterPrefab"],
                           player_pos: tuple[float, float],
                           lantern: "LanternState") -> list[tuple["MonsterPrefab", tuple[float, float]]]:
        """Generate spawn positions based on formation type."""
        import random
        import math

        px, py = player_pos
        spawns = []

        if formation == "scatter":
            for p in prefabs:
                angle = random.uniform(0, 2 * math.pi)
                dist = random.uniform(self.config.spawn_radius_min,
                                     self.config.spawn_radius_max)
                x = px + dist * math.cos(angle)
                y = py + dist * math.sin(angle)
                spawns.append((p, (x, y)))

        elif formation == "flank":
            # Spawn on left and right sides
            for i, p in enumerate(prefabs):
                side = 1 if i % 2 == 0 else -1
                angle = side * random.uniform(math.pi * 0.3, math.pi * 0.7)
                dist = random.uniform(self.config.spawn_radius_min,
                                     self.config.spawn_radius_max)
                x = px + dist * math.cos(angle)
                y = py + dist * math.sin(angle)
                spawns.append((p, (x, y)))

        elif formation == "ambush":
            # Spawn ahead of player movement (predictive)
            # For now, just spawn in front
            for p in prefabs:
                angle = random.uniform(-math.pi * 0.4, math.pi * 0.4)
                dist = random.uniform(self.config.spawn_radius_min * 0.7,
                                     self.config.spawn_radius_max * 0.7)
                x = px + dist * math.cos(angle)
                y = py + dist * math.sin(angle)
                spawns.append((p, (x, y)))

        elif formation == "surround":
            # Even distribution around player
            n = len(prefabs)
            for i, p in enumerate(prefabs):
                angle = (2 * math.pi * i / n) + random.uniform(-0.3, 0.3)
                dist = random.uniform(self.config.spawn_radius_min,
                                     self.config.spawn_radius_max)
                x = px + dist * math.cos(angle)
                y = py + dist * math.sin(angle)
                spawns.append((p, (x, y)))

        return spawns

    def snapshot(self) -> dict:
        return {
            "phase": self._current_phase.name,
            "phase_timer": self._phase_timer,
            "pressure": self._pressure,
            "patterns_registered": len(self._patterns),
            "wave_cooldown": self._wave_cooldown,
        }