"""Dynamic threat spawner (Python F2).

Lantern-driven spawn rate scaling with variety caps.
Monster prefabs are drawn from a weighted pool; the same type
cannot exceed max_same_type instances simultaneously.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING
import math
import random

if TYPE_CHECKING:
    from .config import SpawnConfig, LanternState
    from ..monsters import MonsterAIConfig

    import pygame


@dataclass
class MonsterPrefab:
    """A monster prefab definition for spawning."""
    type_id: int                          # MonsterAIConfig kind (0-4)
    variant: str                          # Visual variant name
    weight: float = 1.0                   # Selection weight
    min_lantern_brightness: float = 0.0   # Minimum lantern to spawn
    max_lantern_brightness: float = 1.0   # Maximum lantern to spawn
    tags: frozenset[str] = field(default_factory=frozenset)


class DynamicThreatSpawner:
    """Spawns monsters based on lantern brightness with variety caps.

    As lantern dims:
    - Spawn rate increases (base_rate -> max_rate)
    - More aggressive types become available
    - Pool draws from large prefab library to enforce variety
    """

    def __init__(self, config: "SpawnConfig"):
        self.config = config
        self._prefabs: list[MonsterPrefab] = []
        self._active_counts: dict[str, int] = {}  # type_id:variant -> count
        self._last_check = 0.0

    def register_prefab(self, prefab: MonsterPrefab) -> None:
        """Register a monster prefab in the spawn pool."""
        self._prefabs.append(prefab)

    def register_prefabs(self, prefabs: list[MonsterPrefab]) -> None:
        """Register multiple monster prefabs."""
        for p in prefabs:
            self.register_prefab(p)

    def _can_spawn(self, prefab: MonsterPrefab, lantern: "LanternState") -> bool:
        """Check if a prefab can spawn given current state."""
        key = f"{prefab.type_id}:{prefab.variant}"
        count = self._active_counts.get(key, 0)
        if count >= self.config.max_same_variant:
            return False

        # Check type-level cap
        type_count = sum(c for k, c in self._active_counts.items()
                         if k.startswith(f"{prefab.type_id}:"))
        if type_count >= self.config.max_same_type:
            return False

        # Check lantern brightness range
        if lantern.normalized_brightness < prefab.min_lantern_brightness:
            return False
        if lantern.normalized_brightness > prefab.max_lantern_brightness:
            return False

        return True

    def _available_prefabs(self, lantern: "LanternState") -> list[MonsterPrefab]:
        """Get prefabs that can currently spawn."""
        return [p for p in self._prefabs if self._can_spawn(p, lantern)]

    def _calculate_spawn_rate(self, lantern: "LanternState") -> float:
        """Calculate current spawn rate based on lantern brightness."""
        # Inverse relationship: dimmer lantern = higher spawn rate
        brightness = lantern.normalized_brightness
        t = 1.0 - brightness  # 0.0 at full, 1.0 at extinguished
        return self.config.base_spawn_rate + t * (
            self.config.max_spawn_rate - self.config.base_spawn_rate
        ) * lantern.drain_multiplier

    def update(self, dt: float, lantern: "LanternState", player_pos: tuple[float, float],
               active_monsters: list["MonsterAI"]) -> list[tuple[MonsterPrefab, tuple[float, float]]]:
        """Update spawner and return list of (prefab, position) to spawn.

        Returns empty list if no spawn needed this frame.
        """
        self._last_check += dt
        if self._last_check < self.config.check_interval:
            return []

        self._last_check = 0.0

        # Update active counts from current monsters
        self._active_counts.clear()
        for monster in active_monsters:
            kind = getattr(monster.config, 'kind', 0) if hasattr(monster, 'config') else getattr(monster, 'kind', 0)
            variant = getattr(monster, 'variant', 'default')
            key = f"{kind}:{variant}"
            self._active_counts[key] = self._active_counts.get(key, 0) + 1

        available = self._available_prefabs(lantern)
        if not available:
            return []

        spawn_rate = self._calculate_spawn_rate(lantern)
        # Expected spawns this interval
        expected = spawn_rate * (self.config.check_interval / 60.0)
        num_spawns = int(expected)

        if num_spawns <= 0:
            return []

        # Weighted random selection with variety enforcement
        import random
        spawns = []
        total_weight = sum(p.weight for p in available)

        for _ in range(num_spawns):
            if not available:
                break

            # Weighted choice
            r = random.uniform(0, total_weight)
            cumulative = 0.0
            chosen = None
            for p in available:
                cumulative += p.weight
                if r <= cumulative:
                    chosen = p
                    break

            if chosen is None:
                chosen = available[-1]

            # Random position around player
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(
                self.config.spawn_radius_min,
                self.config.spawn_radius_max
            )
            x = player_pos[0] + distance * math.cos(angle)
            y = player_pos[1] + distance * math.sin(angle)

            spawns.append((chosen, (x, y)))

            # Update availability after spawn
            key = f"{chosen.type_id}:{chosen.variant}"
            self._active_counts[key] = self._active_counts.get(key, 0) + 1
            available = self._available_prefabs(lantern)
            total_weight = sum(p.weight for p in available)

        return spawns

    def snapshot(self) -> dict:
        return {
            "prefabs_registered": len(self._prefabs),
            "active_counts": dict(self._active_counts),
            "last_check": self._last_check,
        }