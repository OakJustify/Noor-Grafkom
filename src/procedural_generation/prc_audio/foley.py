"""Procedural foley: footsteps and impacts.

Blueprint section 3 asks for a categorised sample library with randomised
playback.  No real recordings exist in this project, so the library is baked
from the same synthesis the engine uses: ``data/audio/materials.json`` carries
the character of each surface, ``bake_library`` renders the WAV variants once,
and the runtime path can either play a baked sample or synthesise the identical
buffer on demand (deterministic, given the material and variant index).
"""

from __future__ import annotations

import json
import wave
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import dsp
from .config import DATA_DIR, FOOTSTEP_VARIANTS, PEAK, SAMPLE_DIR, SAMPLE_RATE, SEED

MATERIALS_PATH = DATA_DIR / "materials.json"

FALLBACK_MATERIALS = {
    "stone": {
        "samples": [],
        "pitch_range": [0.94, 1.06],
        "noise_band": [900.0, 5600.0],
        "body_freq": 190.0,
        "decay": 0.075,
        "brightness": 0.82,
        "gain": 0.85,
        "pan": 0.0,
    }
}


@lru_cache(maxsize=8)
def load_materials(path: str | Path | None = None) -> dict[str, dict]:
    """Load the material map; falls back to stone if the data file is missing."""
    target = Path(path) if path is not None else MATERIALS_PATH
    if not target.exists():
        return dict(FALLBACK_MATERIALS)
    with target.open(encoding="utf-8") as handle:
        return json.load(handle)


def materials():
    """Public alias kept short for engine use."""
    return load_materials()


def _material(name: str, table: dict | None = None) -> dict:
    table = table or materials()
    if name not in table:
        known = ", ".join(sorted(table))
        raise KeyError(f"unknown material {name!r} (expected one of: {known})")
    return table[name]


def _seed_for(material: str, variant: int) -> int:
    # crc32 instead of hash(): stable across processes and Python versions.
    return SEED + zlib.crc32(f"{material}:{variant}".encode()) % 100000


def render_footstep(
    material: str = "stone",
    variant: int = 0,
    speed: float = 1.0,
    mass: float = 1.0,
    depth: float = 0.0,
    sr: int = SAMPLE_RATE,
    table: dict | None = None,
):
    """Render one deterministic footstep as stereo float32.

    ``speed`` 0..1 scales the noise/high end, ``mass`` 0..1 adds low body, and
    ``depth`` 0..1 is the cave/open low-pass axis from the blueprint.  The
    ``variant`` index is the only source of variation, which keeps the whole
    library reproducible.
    """
    info = _material(material, table)
    rng = np.random.default_rng(_seed_for(material, int(variant)))
    pitch = rng.uniform(*info.get("pitch_range", (0.9, 1.1)))

    decay = max(0.02, float(info.get("decay", 0.09)))
    duration = min(0.45, decay * 4.0 + 0.05)
    n = max(32, int(sr * duration))
    t = np.arange(n) / sr

    speed = max(0.0, min(1.0, float(speed)))
    mass = max(0.0, min(1.0, float(mass)))
    depth = max(0.0, min(1.0, float(depth)))

    body_freq = float(info.get("body_freq", 150.0)) * pitch * (1.0 - 0.18 * mass)
    body = np.sin(2.0 * np.pi * body_freq * t * (1.0 + 0.4 * np.exp(-t * 60.0)))
    body *= np.exp(-t / max(decay * 0.65, 0.01)) * (0.45 + 0.55 * mass)

    lo, hi = info.get("noise_band", (300.0, 4000.0))
    bright = float(info.get("brightness", 0.6)) * (0.55 + 0.45 * speed)
    grit = rng.standard_normal(n)
    grit = dsp.bandpass(grit, lo * 0.6, hi)
    attack = max(1, int(0.002 * sr))
    grit_env = np.exp(-t / max(decay * (0.55 + 0.45 * speed), 0.01))
    grit_env[:attack] *= np.linspace(0.0, 1.0, attack)
    grit *= grit_env * bright * 0.8

    hit = body + grit
    cutoff = hi * (0.55 + 0.75 * bright) * (1.0 - 0.75 * depth)
    hit = dsp.lowpass(hit, max(200.0, cutoff))

    # A tiny pre-transient so the step cuts through a busy mix, then normalise.
    hit[:attack] += np.linspace(0.0, 1.0, attack) * 0.15 * dsp.highpass(grit[:attack], 1200.0)
    hit = dsp.normalize(hit, PEAK * 0.8 * float(info.get("gain", 0.85)))

    pan = float(info.get("pan", 0.0)) + (0.12 if int(variant) % 2 else -0.12)
    return dsp.to_stereo(hit, pan)


def render_impact(
    strength: float = 0.6,
    material: str = "stone",
    variant: int = 0,
    depth: float = 0.0,
    sr: int = SAMPLE_RATE,
    table: dict | None = None,
):
    """Heavier sibling of a footstep: a thump plus a low noise burst."""
    info = _material(material, table)
    strength = max(0.0, min(1.0, float(strength)))
    rng = np.random.default_rng(_seed_for(f"{material}:impact", int(variant)))

    duration = 0.22 + 0.28 * strength
    n = int(sr * duration)
    t = np.arange(n) / sr

    thump_freq = float(info.get("body_freq", 150.0)) * rng.uniform(0.6, 0.8)
    thump = np.sin(2.0 * np.pi * thump_freq * t * (1.0 + 0.8 * np.exp(-t * 40.0)))
    thump *= np.exp(-t * (7.0 - 3.0 * strength))

    lo, hi = info.get("noise_band", (300.0, 4000.0))
    burst = dsp.bandpass(rng.standard_normal(n), lo * 0.5, hi * 1.2)
    burst *= np.exp(-t * (18.0 - 8.0 * strength)) * (0.35 + 0.4 * strength)

    hit = thump * (0.6 + 0.4 * strength) + burst
    hit = dsp.lowpass(hit, max(300.0, hi * (0.7 - 0.5 * depth)))
    hit = dsp.soft_clip(hit, 0.25 * strength)
    hit = dsp.normalize(hit, PEAK)
    return dsp.to_stereo(hit, 0.0)


def bake_library(
    directory: str | Path | None = None,
    variants: int = FOOTSTEP_VARIANTS,
    sr: int = SAMPLE_RATE,
    table: dict | None = None,
):
    """Render the WAV sample library and return the written paths.

    Files are mono 16-bit so they stay small; the engine pans them at playback,
    like any sample-based footstep system would.
    """
    target = Path(directory) if directory is not None else SAMPLE_DIR
    target.mkdir(parents=True, exist_ok=True)
    table = table or materials()
    written = []
    for material in table:
        for variant in range(int(variants)):
            stereo = render_footstep(material, variant, table=table, sr=sr)
            mono = np.asarray(stereo)[:, 0]
            path = target / f"{material}_{variant}.wav"
            _write_wav(path, mono, sr)
            written.append(path)
    return written


def _write_wav(path: Path, samples, sr: int = SAMPLE_RATE):
    pcm = np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0)
    pcm = (pcm * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(int(sr))
        handle.writeframes(pcm.tobytes())
