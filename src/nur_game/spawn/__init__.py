"""Dynamic spawn system (Python F2).

Exports the main spawn manager types for lantern-driven threat scaling
with variety caps.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .spawner import DynamicThreatSpawner
    from .director import ThreatDirector
    from .config import SpawnConfig, LanternState
    from .director import WavePattern, DirectorPhase

__all__ = [
    "DynamicThreatSpawner",
    "ThreatDirector",
    "SpawnConfig",
    "LanternState",
    "WavePattern",
    "DirectorPhase",
]

# Lazy imports for runtime availability
def __getattr__(name: str):
    if name in __all__:
        if name in ("DynamicThreatSpawner",):
            from .spawner import DynamicThreatSpawner
            return DynamicThreatSpawner
        if name in ("ThreatDirector",):
            from .director import ThreatDirector
            return ThreatDirector
        if name in ("SpawnConfig", "LanternState"):
            from .config import SpawnConfig, LanternState
            return {"SpawnConfig": SpawnConfig, "LanternState": LanternState}[name]
        if name in ("WavePattern", "DirectorPhase"):
            from .director import WavePattern, DirectorPhase
            return {"WavePattern": WavePattern, "DirectorPhase": DirectorPhase}[name]
    raise AttributeError(f"module 'nur_game.spawn' has no attribute '{name}'")