"""Tuning constants for the procedural audio module.

Everything here is deliberately small and explicit: the whole module is
deterministic, so a parameter that changes the sound must have one obvious
home.  ``seed`` is the blueprint's fixed 42; per-event variation comes from an
explicit ``variant`` index chosen by the caller, never from hidden randomness.
"""

from enum import Enum
from pathlib import Path

SAMPLE_RATE = 44100
SEED = 42
PEAK = 0.9  # every rendered buffer is normalised to this peak, in dBFS terms -0.9

AMBIENCE_SECONDS = 8.0
MUSIC_SECONDS = 12.0

SANITY_MAX = 100.0
SANITY_FLOOR = 3.0
# Mirrors noor.config.CAP: stage 1 [88, 100], 2 [65, 88), 3 [35, 65), 4 [.., 35)
STAGE_BOUNDS = (88.0, 65.0, 35.0)

FOOTSTEP_VARIANTS = 6


class BiomeType(str, Enum):
    """Acoustic places.  The game has no biome system yet, so this enum is the
    source of truth; each value maps to an ambience, a music bed and a DSP
    preset (see ``ambience``, ``music`` and ``dsp.BIOME_DSP``).
    """

    OPEN = "open"
    CAVE = "cave"
    FOREST = "forest"
    VOID = "void"

    @classmethod
    def parse(cls, value) -> "BiomeType":
        if isinstance(value, cls):
            return value
        try:
            return cls(str(value).lower())
        except ValueError as exc:
            known = ", ".join(b.value for b in cls)
            raise ValueError(f"unknown biome {value!r} (expected one of: {known})") from exc

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data" / "audio"
SAMPLE_DIR = ROOT / "assets" / "audio" / "footsteps"


def normalize_sanity(value) -> float:
    """Return sanity on the 0..100 scale, accepting every form the game has.

    ``S`` (0..100) is the canonical unit.  An ``int`` in 1..4 is read as a
    stage (the game's own stage numbers), and a float in 0..1 as an intensity.
    The ambiguity is deliberate and documented: passing ``2`` means stage 2,
    passing ``2.0`` means "2% sanity"; callers who care should pass a stage or
    an explicit sanity value instead of a bare small number.
    """
    if isinstance(value, bool):
        raise TypeError("sanity must be a number, not a bool")
    if isinstance(value, int):
        if 1 <= value <= 4:
            return sanity_from_stage(value)
        value = float(value)
    value = float(value)
    if 0.0 <= value <= 1.0:
        return value * SANITY_MAX
    return max(0.0, min(SANITY_MAX, value))


def sanity_from_stage(stage: int) -> float:
    """Midpoint of a sanity stage, in the 0..100 scale."""
    stage = max(1, min(4, int(stage)))
    top = SANITY_MAX if stage == 1 else STAGE_BOUNDS[stage - 2]
    bottom = STAGE_BOUNDS[stage - 1]
    return (top + bottom) / 2.0


def stage_for(sanity: float) -> int:
    """Stage 1..4 for a sanity value on the 0..100 scale."""
    s = float(sanity)
    for index, bound in enumerate(STAGE_BOUNDS):
        if s >= bound:
            return index + 1
    return len(STAGE_BOUNDS) + 1


def intensity_for(sanity: float) -> float:
    """0..1 "how far gone": 0 at full sanity, 1 at the floor."""
    s = max(SANITY_FLOOR, min(SANITY_MAX, float(sanity)))
    return (SANITY_MAX - s) / (SANITY_MAX - SANITY_FLOOR)
