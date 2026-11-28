"""Biome ambience as vertical layers (blueprint section 2.1).

Every biome renders three seamless loops:

``core``    the constant bed (wind, cave hum, leaves, void pressure)
``life``    sparse deterministic events (birds, drips, insects, distant cries)
``sanity``  dissonant, uncanny material that rises as sanity falls

The loops are exactly periodic — frequencies are snapped to a whole number of
cycles and noise is built in the frequency domain — so playback never restarts
or crossfades, and only the gains move.
"""

from __future__ import annotations

import numpy as np

from . import dsp
from .config import AMBIENCE_SECONDS, BiomeType, SAMPLE_RATE, SANITY_MAX

SEED_EVENTS = 4242
SEED_WHISPER = 9091

LAYERS = ("core", "life", "sanity")

# Layer mix at full sanity vs. zero sanity: (start, end, weight)
MIX = {
    "core": (0.0, 0.0, 0.58),
    "life": (0.0, 0.0, 0.28),
    "sanity": (0.25, 0.95, 0.42),
}

BIOME_PRESETS = {
    BiomeType.OPEN: {
        "root": 55.0,
        "air": (140.0, 2400.0, 1.0),
        "fifth": 0.32,
        "octave": 0.18,
        "swell_cycles": 1,
        "events": ((0.08, "bird"), (0.34, "bird"), (0.62, "bird"), (0.81, "wind")),
        "sanity_band": (1800.0, 6500.0),
    },
    BiomeType.CAVE: {
        "root": 41.2,
        "air": (60.0, 1100.0, 1.5),
        "fifth": 0.45,
        "octave": 0.12,
        "swell_cycles": 2,
        "events": ((0.12, "drip"), (0.29, "drip"), (0.55, "drip"), (0.74, "rumble")),
        "sanity_band": (900.0, 4200.0),
    },
    BiomeType.FOREST: {
        "root": 49.0,
        "air": (380.0, 5200.0, 0.75),
        "fifth": 0.22,
        "octave": 0.26,
        "swell_cycles": 2,
        "events": ((0.06, "insects"), (0.31, "bird"), (0.48, "rustle"), (0.7, "insects"), (0.88, "rustle")),
        "sanity_band": (2200.0, 7800.0),
    },
    BiomeType.VOID: {
        "root": 36.7,
        "air": (40.0, 700.0, 1.8),
        "fifth": 0.5,
        "octave": 0.08,
        "swell_cycles": 1,
        "events": ((0.18, "moan"), (0.52, "moan"), (0.86, "rumble")),
        "sanity_band": (500.0, 3200.0),
    },
}


# --- periodic primitives ----------------------------------------------------


def loop_samples(seconds: float = AMBIENCE_SECONDS):
    return int(round(SAMPLE_RATE * seconds))


def _q(freq: float, seconds: float = AMBIENCE_SECONDS) -> float:
    """Snap ``freq`` to a whole number of cycles per loop."""
    cycles = max(1, round(float(freq) * seconds))
    return cycles / seconds


def _wave(freq: float, n: int, kind: str = "sine", phase: float = 0.0):
    t = np.arange(n) / SAMPLE_RATE
    ph = 2.0 * np.pi * freq * t + phase
    if kind == "triangle":
        return (2.0 / np.pi) * np.arcsin(np.sin(ph))
    if kind == "saw":
        out = np.zeros(n)
        for h in range(1, 9):
            if freq * h >= SAMPLE_RATE / 2:
                break
            out += np.sin(h * ph) / h
        return out * (2.0 / np.pi)
    return np.sin(ph)


def _lfo(cycles: int, n: int, depth: float = 0.5, offset: float = 1.0, phase: float = 0.0):
    t = np.arange(n) / n
    return offset + depth * np.sin(2.0 * np.pi * cycles * t + phase)


def _loop_noise(n: int, alpha: float = 1.2, seed: int = 0, lo: float = 40.0, hi: float = 4000.0):
    """Band-limited noise with an exact period of ``n`` samples."""
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1.0 / SAMPLE_RATE)
    band = (freqs >= lo) & (freqs <= hi)
    mag = np.zeros_like(freqs)
    mag[band] = 1.0 / np.maximum(freqs[band], 1.0) ** alpha
    spec = spec / np.maximum(np.abs(spec), 1e-12) * mag
    spec[0] = 0.0
    out = np.fft.irfft(spec, n)
    peak = float(np.max(np.abs(out))) or 1.0
    return out / peak


def _pan(x: np.ndarray, pan: float):
    return dsp.to_stereo(x, pan)


def _place(out: np.ndarray, mono: np.ndarray, start: int):
    """Add a mono burst at ``start``, wrapping around the loop end."""
    n = len(out)
    if len(mono) >= n:
        out += mono[:n]
        return
    index = int(start) % n
    first = min(len(mono), n - index)
    out[index:index + first] += mono[:first]
    if first < len(mono):
        out[: len(mono) - first] += mono[first:]


# --- layers -----------------------------------------------------------------


def _core(preset: dict, n: int):
    root = _q(preset["root"])
    swell = _lfo(preset["swell_cycles"], n, depth=0.22)
    body = _wave(root, n, "sine")
    body += preset["fifth"] * _wave(_q(preset["root"] * 1.5), n, "triangle")
    body += preset["octave"] * _wave(_q(preset["root"] * 2.0), n, "sine", phase=0.7)
    lo, hi, alpha = preset["air"]
    air = _loop_noise(n, alpha=alpha, seed=int(preset["root"] * 10), lo=lo, hi=hi)
    air *= _lfo(preset["swell_cycles"] + 1, n, depth=0.35, offset=0.65)
    body = body * swell
    left = body + 0.22 * _wave(_q(preset["root"] * 1.004), n, "sine") * swell
    right = body + 0.22 * _wave(_q(preset["root"] * 0.996), n, "sine") * swell
    stereo = np.column_stack([left, right]) + _pan(air * 0.55, -0.1)
    stereo += _pan(np.roll(air, 211) * 0.45, 0.15)
    return dsp.normalize(stereo, 0.7)


def _burst(kind: str, seed: int, sr: int = SAMPLE_RATE):
    """One short deterministic life event."""
    rng = np.random.default_rng(seed)
    if kind == "bird":
        n = int(0.22 * sr)
        t = np.arange(n) / sr
        f0 = rng.uniform(1800.0, 3200.0)
        glide = f0 * (1.0 + 0.5 * np.sin(2 * np.pi * rng.uniform(8.0, 14.0) * t))
        burst = np.sin(2 * np.pi * np.cumsum(glide) / sr)
        return burst * np.exp(-t * 16.0) * 0.6
    if kind == "drip":
        n = int(0.30 * sr)
        t = np.arange(n) / sr
        f = rng.uniform(900.0, 1500.0)
        burst = np.sin(2 * np.pi * f * t * (1.0 + 0.6 * np.exp(-t * 35.0)))
        return burst * np.exp(-t * 14.0) * 0.7
    if kind == "insects":
        n = int(0.55 * sr)
        t = np.arange(n) / sr
        f = rng.uniform(4200.0, 6200.0)
        trill = np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 26.0 * t))
        return trill * np.exp(-t * 3.5) * 0.25
    if kind == "rustle":
        n = int(0.45 * sr)
        t = np.arange(n) / sr
        burst = dsp.bandpass(rng.standard_normal(n), 900.0, 6000.0)
        return burst * np.exp(-t * 9.0) * 0.35
    if kind == "moan":
        n = int(1.4 * sr)
        t = np.arange(n) / sr
        f0 = rng.uniform(70.0, 110.0)
        tone = _wave(f0, n, "sine") + 0.4 * _wave(f0 * 1.5, n, "triangle")
        env = np.sin(np.pi * np.clip(t / (n / sr), 0.0, 1.0)) ** 2
        return tone * env * 0.35
    # rumble
    n = int(1.0 * sr)
    t = np.arange(n) / sr
    burst = dsp.lowpass(rng.standard_normal(n), 180.0)
    return burst * np.exp(-t * 2.5) * 0.5


def _life(preset: dict, n: int):
    out = np.zeros(n)
    for index, (position, kind) in enumerate(preset["events"]):
        burst = _burst(kind, seed=SEED_EVENTS + index)
        _place(out, burst, int(position * n))
    return dsp.normalize(dsp.to_stereo(out, 0.05), 0.5)


def _sanity(preset: dict, n: int):
    root = _q(preset["root"])
    trem = np.clip(_lfo(4, n, depth=0.9, offset=0.1), 0.0, None)
    x = _wave(_q(root * 12.0), n, "sine") * trem
    rub = _wave(_q(root * 12.0 * 2 ** (1 / 12)), n, "sine")
    x += 0.7 * rub * np.clip(_lfo(3, n, 0.9, 0.1, 1.7), 0.0, None)
    lo, hi = preset["sanity_band"]
    whisper = _loop_noise(n, alpha=0.55, seed=SEED_WHISPER, lo=lo, hi=hi)
    x = x * 0.7 + whisper * 0.5 * np.clip(_lfo(5, n, 0.9, 0.05, 0.9), 0.0, None)
    x = dsp.reverb(x, 0.9, 0.4, seed=SEED_WHISPER)
    return dsp.normalize(dsp.to_stereo(x, -0.12), 0.45)


# --- public API -------------------------------------------------------------


def stems(biome=BiomeType.OPEN, seconds: float = AMBIENCE_SECONDS):
    """Render the three layers for a biome.  Treat arrays as read-only."""
    preset = BIOME_PRESETS.get(BiomeType.parse(biome))
    if preset is None:
        raise ValueError(f"no ambience preset for biome {biome!r}")
    n = loop_samples(seconds)
    return {
        "core": _core(preset, n),
        "life": _life(preset, n),
        "sanity": _sanity(preset, n),
    }


def mix_weights(sanity: float):
    """Layer gains for a sanity value; totals stay at or below 1."""
    sanity = max(0.0, min(SANITY_MAX, float(sanity)))
    gone = (SANITY_MAX - sanity) / SANITY_MAX  # 0 = clear, 1 = gone
    weights = {}
    for name in LAYERS:
        start, full, weight = MIX[name]
        span = max(1e-6, full - start)
        k = max(0.0, min(1.0, (gone - start) / span)) if full > start else 1.0
        k = k * k * (3.0 - 2.0 * k)  # smoothstep: no audible step at onset
        weights[name] = weight * k
    return weights
