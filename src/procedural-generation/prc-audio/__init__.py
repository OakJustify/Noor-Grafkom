"""prc_audio — procedural audio engine for NOOR.

Hybrid design from ``BLUEPRINT.md``: events (footsteps, impacts, creature
calls) are synthesised per trigger, ambience and music are seamless layered
loops whose gains follow sanity and biome, and one DSP preset (filter,
saturation, bit-crush, detune, reverb) colours the whole mix.

Everything is deterministic: a buffer is a pure function of its parameters and
the engine seed.  Import as::

    from src.procedural_generation.prc_audio import AudioEngine, AudioProfile

The module never touches pygame or writes files unless you call ``bake()``.
"""

from .ambience import LAYERS as AMBIENCE_LAYERS
from .config import (
    DATA_DIR,
    PEAK,
    SAMPLE_DIR,
    SAMPLE_RATE,
    SEED,
    BiomeType,
    normalize_sanity,
    sanity_from_stage,
    stage_for,
)
from .engine import KNOWN_EVENTS, AudioEngine, state_to_pattern
from .foley import bake_library, load_materials, render_footstep, render_impact
from .music import LAYERS as MUSIC_LAYERS
from .profiles import AudioProfile, load_profiles, profile_from_vocal
from .synth import render_vocalization

__all__ = [
    "AMBIENCE_LAYERS",
    "MUSIC_LAYERS",
    "AudioEngine",
    "AudioProfile",
    "BiomeType",
    "DATA_DIR",
    "KNOWN_EVENTS",
    "PEAK",
    "SAMPLE_DIR",
    "SAMPLE_RATE",
    "SEED",
    "bake_library",
    "load_materials",
    "load_profiles",
    "normalize_sanity",
    "profile_from_vocal",
    "render_footstep",
    "render_impact",
    "render_vocalization",
    "sanity_from_stage",
    "stage_for",
    "state_to_pattern",
]
