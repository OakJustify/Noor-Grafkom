"""Perception-puzzle API: projection geometry and playable states."""

from .projection import FAMILIES, OFFSETS, PLANES, draw_projection, hypercube_projection
from .state import HallucinationPlan, HallucinationState

__all__ = [
    "FAMILIES",
    "OFFSETS",
    "PLANES",
    "HallucinationAudio",
    "HallucinationPlan",
    "HallucinationState",
    "HallucinationVisuals",
    "PhantomDirector",
    "SanityManager",
    "draw_projection",
    "hypercube_projection",
]


def __getattr__(name):
    if name == "SanityManager":
        from .core import SanityManager
        return SanityManager
    if name == "HallucinationAudio":
        from .effects import HallucinationAudio
        return HallucinationAudio
    if name == "HallucinationVisuals":
        from .effects import HallucinationVisuals
        return HallucinationVisuals
    if name == "PhantomDirector":
        from .phantoms import PhantomDirector
        return PhantomDirector
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
