"""Spawn configuration (Python F2).

Lantern-driven spawn rate scaling with variety caps to prevent
repetitive monster types.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SpawnConfig:
    """Configuration for dynamic threat spawning."""
    base_spawn_rate: float = 1.0          # Base spawns per minute
    max_spawn_rate: float = 5.0           # Maximum spawns per minute at minimum lantern
    lantern_brightness_min: float = 0.0   # Minimum lantern brightness (0.0-1.0)
    lantern_brightness_max: float = 1.0   # Maximum lantern brightness (0.0-1.0)
    max_same_type: int = 3                # Maximum instances of same monster type
    max_same_variant: int = 4             # Maximum instances of same variant
    variety_pool_size: int = 20           # Minimum unique monster designs required
    spawn_radius_min: float = 400.0       # Minimum spawn distance from player
    spawn_radius_max: float = 800.0       # Maximum spawn distance from player
    despawn_radius: float = 1200.0        # Despawn distance from player
    check_interval: float = 5.0           # Seconds between spawn checks


@dataclass(frozen=True)
class LanternState:
    """Current lantern state for spawn scaling."""
    brightness: float = 1.0               # 0.0 = extinguished, 1.0 = full
    fuel: float = 100.0                   # Remaining fuel
    max_fuel: float = 100.0               # Maximum fuel capacity
    drain_multiplier: float = 1.0         # Sanity-driven drain multiplier

    @property
    def normalized_brightness(self) -> float:
        """Brightness normalized to 0-1 range."""
        if self.max_fuel <= 0:
            return 0.0
        return max(0.0, min(1.0, self.brightness))

    @property
    def is_critical(self) -> bool:
        """True if lantern is critically dim."""
        return self.normalized_brightness < 0.15