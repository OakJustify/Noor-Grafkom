"""Source-filter vocal synthesis and oscillator primitives.

The blueprint's section 4 is a Farnell-style physical model: a buzzy source
(glottal saw plus breath noise) shaped by formant resonances, then a gentle
filter and saturation.  Nothing is sampled and nothing is random at call time:
given the same profile, state and seed the output is byte-identical.
"""

from __future__ import annotations

import numpy as np

from . import dsp
from .config import PEAK, SAMPLE_RATE, SEED
from .profiles import DEFAULT_FORMANTS, AudioProfile

PATTERNS = ("drone", "pulse", "click", "trill", "chirp", "scream")

MAX_HARMONICS = 24


# --- primitives -------------------------------------------------------------


def _hz(freq, sr: int = SAMPLE_RATE) -> float:
    return max(5.0, min(sr * 0.45, float(freq)))


def harmonic_saw(phase, freq, sr: int = SAMPLE_RATE, harmonics: int = MAX_HARMONICS):
    """Band-limited saw from an explicit phase array (no aliasing)."""
    limit = int(min(harmonics, max(1, (sr * 0.45) // max(freq, 1e-6))))
    out = np.zeros_like(phase)
    for h in range(1, limit + 1):
        out += np.sin(h * phase) / h
    return out * (2.0 / np.pi)


def adsr(n: int, attack: float, decay: float, sustain: float, release: float):
    """Linear ADSR in samples; tolerates envelopes longer than the buffer."""
    attack = max(1, int(attack))
    decay = max(1, int(decay))
    release = max(1, int(release))
    sustain_samples = max(0, n - attack - decay - release)
    env = np.concatenate(
        [
            np.linspace(0.0, 1.0, attack, endpoint=False),
            np.linspace(1.0, sustain, decay, endpoint=False),
            np.full(sustain_samples, sustain),
            np.linspace(sustain, 0.0, release, endpoint=False),
        ]
    )
    if len(env) < n:
        env = np.pad(env, (0, n - len(env)))
    return env[:n].astype(np.float32)


def noise(n: int, seed: int = SEED, color: str = "white"):
    rng = np.random.default_rng(seed)
    if color == "pink":
        spec = np.fft.rfft(rng.standard_normal(n))
        freqs = np.fft.rfftfreq(n, 1.0 / SAMPLE_RATE)
        spec = spec / np.sqrt(np.maximum(freqs, 1.0))
        out = np.fft.irfft(spec, n)
    elif color == "brown":
        out = np.cumsum(rng.standard_normal(n))
        out -= out.mean()
    else:
        out = rng.standard_normal(n)
    mx = float(np.max(np.abs(out))) or 1.0
    return (out / mx).astype(np.float32)


# --- vocalisation -----------------------------------------------------------


def _pick(rng, value, default):
    """Resolve a range/None deterministically from the seeded generator."""
    if value is None:
        return float(default)
    if isinstance(value, (tuple, list)):
        lo, hi = float(value[0]), float(value[-1])
        return float(rng.uniform(min(lo, hi), max(lo, hi)))
    return float(value)


RHYTHM_STYLES = {
    "continuous": (),
    "regular": (0.0, 0.33, 0.66),
    "burst": (0.0, 0.09, 0.18, 0.29, 0.4),
    "irregular": (0.0, 0.13, 0.47, 0.72),
}


def _rhythm_offsets(rhythm):
    """Normalise a rhythm style or an explicit list of offsets (0..1)."""
    if not rhythm:
        return ()
    if isinstance(rhythm, str):
        return RHYTHM_STYLES.get(rhythm.lower(), ())
    return tuple(float(value) for value in rhythm)


def _pitch_track(pattern: str, f0: float, t: np.ndarray, duration: float, rng):
    """Pitch contour in Hz: one shape per vocal pattern."""
    if pattern == "trill":
        wobble = rng.uniform(10.0, 18.0)
        rate = rng.uniform(9.0, 14.0)
        return f0 + wobble * np.sin(2 * np.pi * rate * t)
    if pattern == "chirp":
        return f0 * (1.0 + rng.uniform(0.35, 0.6) * np.exp(-rng.uniform(4.0, 7.0) * t))
    if pattern == "scream":
        return f0 * (1.0 + rng.uniform(0.5, 0.9) * (t / max(duration, 1e-6)) ** 1.5)
    if pattern == "pulse":
        return f0 * (1.0 + 0.04 * np.sin(2 * np.pi * rng.uniform(4.0, 7.0) * t))
    # drone and click: a slow drift, never a perfect sine
    drift = rng.uniform(0.006, 0.018)
    return f0 * (1.0 + drift * np.sin(2 * np.pi * rng.uniform(0.4, 0.9) * t + rng.uniform(0, 6.28)))


def render_vocalization(
    profile: AudioProfile,
    behavior_state: dict | None = None,
    seed: int = SEED,
    sr: int = SAMPLE_RATE,
):
    """Render one creature call as a mono float32 buffer.

    ``behavior_state`` accepts the shape used by ``prc-creature`` call types
    (``pattern``, ``duration``, ``pitch_range``, ``harmonicity``, ``rhythm``)
    plus ``formants`` in Hz and ``aggression``/``sanity`` for the distortion
    the blueprint maps from behaviour and the world.
    """
    state = dict(behavior_state or {})
    rng = np.random.default_rng(seed)

    pattern = str(state.get("pattern", "drone")).lower()
    if pattern not in PATTERNS:
        pattern = "drone"

    duration = max(0.08, _pick(rng, state.get("duration"), profile.decay_ms / 700.0))
    n = max(64, int(sr * duration))
    t = np.arange(n) / sr

    semitones = _pick(rng, state.get("pitch_range"), 0.0)
    f0 = _hz(profile.base_freq * 2.0 ** (semitones / 12.0), sr)

    pitch = _pitch_track(pattern, f0, t, duration, rng)
    phase = 2.0 * np.pi * np.cumsum(pitch) / sr

    # 1. Source: buzzy saw plus a sine core, then breath noise.
    tone = 0.7 * harmonic_saw(phase, float(np.max(pitch)), sr) + 0.3 * np.sin(phase)
    breath = noise(n, seed=seed + 11)
    harmonic_ratio = float(state.get("harmonic_ratio", profile.harmonic_ratio))
    harmonic_ratio = max(0.02, min(1.0, harmonic_ratio))
    source = harmonic_ratio * tone + (1.0 - harmonic_ratio) * breath * 0.6

    # 2. Vocal tract: formants in Hz, falling back to ratios of the fundamental.
    formants = state.get("formants") or [
        profile.base_freq * ratio for ratio in DEFAULT_FORMANTS
    ]
    gains = state.get("formant_gains", (2.6, 1.9, 1.4))
    widths = state.get("formant_widths", (0.18, 0.26, 0.32))
    shaped = dsp.formant(source, formants, gains, widths)

    # 3. Character: aggression opens the filter, low sanity distorts.
    aggression = max(0.0, min(1.0, float(state.get("aggression", 0.5))))
    sanity = max(0.0, min(100.0, float(state.get("sanity", 100.0))))
    cutoff = profile.filter_cutoff * (0.65 + 0.7 * aggression)
    shaped = dsp.lowpass(shaped, cutoff)
    drive = float(state.get("distortion", 0.0)) + 0.5 * aggression * 0.4
    drive += 0.8 * (1.0 - sanity / 100.0) ** 2
    if drive > 0.01:
        shaped = dsp.soft_clip(shaped, drive)

    # 4. Envelope: profile attack/decay, with a short click-free release.
    attack = sr * profile.attack_ms / 1000.0
    decay = min(n * 0.45, sr * profile.decay_ms / 1000.0)
    release = min(n * 0.25, sr * 0.12)
    sustain = 0.55 if pattern in ("drone", "pulse") else 0.25
    shaped = shaped * adsr(n, attack, decay, sustain, release)

    if pattern == "click":
        shaped *= np.exp(-28.0 * t)
    elif pattern == "pulse":
        shaped *= 0.55 + 0.45 * np.sin(2 * np.pi * 5.0 * t) ** 2

    # Optional rhythm: a deterministic gate so a "call" can repeat.  Creature
    # data names a style ("regular", "burst", ...) rather than raw offsets.
    offsets = _rhythm_offsets(state.get("rhythm"))
    if offsets:
        gate = np.zeros(n, dtype=np.float32)
        span = max(1, int(0.16 * n))
        for offset in offsets:
            start = int(float(offset) % 1.0 * n)
            stop = min(n, start + span)
            ramp = min(max(1, int(0.004 * sr)), stop - start)
            shape = np.linspace(1.0, 0.2, stop - start)
            shape[:ramp] *= np.linspace(0.0, 1.0, ramp)
            gate[start:stop] = np.maximum(gate[start:stop], shape)
        shaped *= gate

    return dsp.normalize(shaped, float(state.get("peak", PEAK))).astype(np.float32)
