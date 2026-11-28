"""Audio profiles and their data file.

A creature never stores WAVs.  It stores an ``AudioProfile`` (blueprint 4.2)
plus a behaviour state; the engine renders the buffer on demand.  Profiles are
also loadable from ``data/audio/creature_profiles.json`` so new archetypes can
be tuned without touching code.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from .config import DATA_DIR

PROFILES_PATH = DATA_DIR / "creature_profiles.json"

# Formant ratios used when a profile comes from bare numbers instead of a
# morphology: a neutral, slightly nasal tract.
DEFAULT_FORMANTS = (2.0, 3.5, 5.0)


@dataclass(frozen=True)
class AudioProfile:
    """Blueprint 4.2: the whole vocal identity of a creature."""

    base_freq: float
    harmonic_ratio: float
    filter_cutoff: float
    attack_ms: float
    decay_ms: float

    def as_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "AudioProfile":
        missing = [
            key
            for key in ("base_freq", "harmonic_ratio", "filter_cutoff", "attack_ms", "decay_ms")
            if key not in data
        ]
        if missing:
            raise ValueError(f"AudioProfile is missing {', '.join(missing)}")
        return cls(
            base_freq=float(data["base_freq"]),
            harmonic_ratio=max(0.0, min(1.0, float(data["harmonic_ratio"]))),
            filter_cutoff=float(data["filter_cutoff"]),
            attack_ms=max(1.0, float(data["attack_ms"])),
            decay_ms=max(10.0, float(data["decay_ms"])),
        )


@lru_cache(maxsize=1)
def load_profiles(path: str | Path | None = None) -> dict[str, AudioProfile]:
    """Load ``name -> AudioProfile``; returns ``{}`` when the file is absent."""
    target = Path(path) if path is not None else PROFILES_PATH
    if not target.exists():
        return {}
    with target.open(encoding="utf-8") as handle:
        raw = json.load(handle)
    return {name: AudioProfile.from_dict(entry) for name, entry in raw.items()}


def profile_from_vocal(vocal, call_type: str | None = None) -> AudioProfile:
    """Build a profile from a creature ``VocalParams`` (duck-typed).

    Kept duck-typed so ``prc-audio`` never imports ``prc-creature`` and cannot
    create an import cycle.  The creature module passes its own dataclass in.
    """
    base = float(getattr(vocal, "fundamental_freq", 140.0))
    ratios = list(getattr(vocal, "formant_ratios", DEFAULT_FORMANTS) or DEFAULT_FORMANTS)
    calls = getattr(vocal, "call_types", {}) or {}
    config = calls.get(call_type, calls.get("idle", {})) if call_type else {}
    harmonicity = float(config.get("harmonicity", 0.8))
    duration = config.get("duration", (1.0, 1.6))
    if isinstance(duration, (tuple, list)):
        length = sum(float(v) for v in duration) / len(duration)
    else:
        length = float(duration)
    breathiness = float(getattr(vocal, "breathiness", 0.2))
    # A breathier creature needs a higher harmonic ratio to stay audible over
    # its own noise, which is what the source-filter model does anyway.
    harmonic_ratio = max(0.05, min(0.98, harmonicity * (1.0 - 0.35 * breathiness)))
    highest = max(ratios) if ratios else 3.0
    return AudioProfile(
        base_freq=base,
        harmonic_ratio=harmonic_ratio,
        filter_cutoff=min(15000.0, base * highest * 2.0),
        attack_ms=20.0 + 80.0 * breathiness,
        decay_ms=max(60.0, length * 1000.0 * 0.55),
    )
