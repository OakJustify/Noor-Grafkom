"""Adaptive music layers (blueprint section 2.2).

Three loops share the same length and root:

``melodic``  the biome's slow motif and pad — always present
``tension``   low pulse and a semitone rub, faded in by creature aggression
``void``      the motif reversed and detuned, faded in below 50 sanity

Like the ambience, all three are periodic and are mixed by gain only, so
entering a tense or insane state never restarts the music.
"""

from __future__ import annotations

import numpy as np

from . import dsp
from .config import BiomeType, MUSIC_SECONDS, SAMPLE_RATE, SANITY_MAX
from .ambience import _lfo, _loop_noise, _place, _q, _wave, loop_samples

LAYERS = ("melodic", "tension", "void")

ROOTS = {
    BiomeType.OPEN: 220.0,
    BiomeType.CAVE: 110.0,
    BiomeType.FOREST: 174.6,
    BiomeType.VOID: 82.4,
}

# relative semitones, in thirds of the loop
CHORDS = ((0, 3, 7), (-4, 0, 5), (3, 7, 10))
MOTIF = ((0.00, 0), (0.075, 7), (0.16, 3), (0.25, 10), (0.375, 7),
         (0.46, 3), (0.55, 12), (0.66, 7), (0.79, 3), (0.88, 10))


def _hz(root: float, semitones: float) -> float:
    return root * 2.0 ** (float(semitones) / 12.0)


def _bell(freq: float, n: int, seed: int):
    """Decaying bell: sine plus two partials, ending in silence by design."""
    t = np.arange(n) / SAMPLE_RATE
    x = np.sin(2 * np.pi * freq * t)
    x += 0.28 * np.sin(2 * np.pi * freq * 2.01 * t)
    x += 0.12 * np.sin(2 * np.pi * freq * 3.02 * t)
    x *= np.exp(-t * 4.2)
    attack = max(1, int(0.012 * SAMPLE_RATE))
    x[:attack] *= np.linspace(0.0, 1.0, attack)
    return (x * (0.9 + 0.1 * (seed % 3))).astype(np.float32)


def _melodic(root: float, n: int):
    stereo = np.zeros((n, 2))
    bar = n / len(CHORDS)
    for index, chord in enumerate(CHORDS):
        start = int(index * bar)
        for offset in chord:
            freq = _hz(root, offset)
            pad = _wave(_q(freq, MUSIC_SECONDS), n, "sine")
            pad += 0.3 * _wave(_q(freq * 2.0, MUSIC_SECONDS), n, "sine")
            # slow swell per chord, never a hard edge at the chord change
            gate = np.clip(np.sin(np.pi * np.linspace(0.0, 1.0, int(bar))), 0.0, None)
            segment = pad[start:start + int(bar)] * gate * 0.22
            stereo[start:start + int(bar), 0] += segment
            stereo[start:start + int(bar), 1] += np.roll(segment, 37)
    for index, (position, semitones) in enumerate(MOTIF):
        length = int(SAMPLE_RATE * 1.6)
        note = _bell(_hz(root, semitones), length, seed=index)
        channel = index % 2
        _place(stereo[:, channel], note * 0.5, int(position * n))
    return dsp.normalize(stereo, 0.6)


def _tension(root: float, n: int):
    out = np.zeros(n)
    beats = max(1, round(MUSIC_SECONDS / 2.0))
    period = n // beats
    for beat in range(beats):
        t = np.arange(min(period, int(0.9 * SAMPLE_RATE))) / SAMPLE_RATE
        hit = np.sin(2 * np.pi * root * 0.5 * t) * np.exp(-t * 6.0)
        out[beat * period:beat * period + len(hit)] += hit * 0.8
    rub = _wave(_q(root * 0.5 * 2 ** (1 / 12), MUSIC_SECONDS), n, "sine")
    rub *= 0.06 * np.clip(_lfo(3, n, 0.9, 0.15), 0.0, None)
    out += rub
    return dsp.normalize(dsp.to_stereo(out, -0.08), 0.5)


def _void(root: float, n: int):
    """The motif, reversed in time and inverted in pitch, smeared with reverb."""
    out = np.zeros(n)
    span = len(MOTIF)
    for index, (position, semitones) in enumerate(reversed(MOTIF)):
        length = int(SAMPLE_RATE * 1.9)
        freq = _hz(root, -semitones) * 0.5
        note = _bell(freq, length, seed=index + 17)
        _place(out, note * 0.45, int((1.0 - position) * n))
    out = dsp.detune(out, 2.0 ** (-18.0 / 1200.0))
    out = dsp.lowpass(out, 1200.0)
    out = dsp.reverb(out, 0.95, 0.45, seed=51)
    whisper = _loop_noise(n, alpha=0.7, seed=77, lo=700.0, hi=4200.0)
    out += whisper * 0.05 * np.clip(_lfo(2, n, 0.8, 0.1), 0.0, None)
    return dsp.normalize(dsp.to_stereo(out, 0.1), 0.45)


def layers(biome=BiomeType.OPEN, seconds: float = MUSIC_SECONDS):
    """Render the three music layers for a biome."""
    root = ROOTS.get(BiomeType.parse(biome))
    if root is None:
        raise ValueError(f"no music preset for biome {biome!r}")
    n = loop_samples(seconds)
    return {
        "melodic": _melodic(root, n),
        "tension": _tension(root, n),
        "void": _void(root, n),
    }


def mix_weights(sanity: float, aggression: float = 0.0):
    """Layer gains from sanity and aggression; totals stay at or below 1."""
    sanity = max(0.0, min(SANITY_MAX, float(sanity)))
    aggression = max(0.0, min(1.0, float(aggression)))
    tension_k = max(0.0, min(1.0, (aggression - 0.5) / 0.5))
    tension_k = tension_k * tension_k * (3.0 - 2.0 * tension_k)
    void_k = max(0.0, min(1.0, (50.0 - sanity) / 50.0))
    void_k = void_k * void_k * (3.0 - 2.0 * void_k)
    return {
        "melodic": 0.55,
        "tension": 0.30 * tension_k,
        "void": 0.40 * void_k,
    }
