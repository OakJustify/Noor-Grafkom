"""DSP primitives: filters, formants, reverb, distortion, bit-crush.

The module works on float32 numpy buffers shaped ``(n,)`` or ``(n, 2)``.  By
default filters run in the frequency domain, which keeps arbitrary-length
buffers fast, avoids sample-by-sample Python loops, and — because the transform
is circular — leaves a periodic loop exactly periodic.  Pass ``periodic=False``
for one-shots where the reverb tail must ring out instead of wrapping.
"""

from __future__ import annotations

import numpy as np

from .config import PEAK, SAMPLE_RATE, SEED


# --- buffer helpers ---------------------------------------------------------


def as_2d(x):
    """Return ``x`` as float32 ``(n, channels)`` without copying when possible."""
    arr = np.asarray(x, dtype=np.float32)
    if arr.ndim == 1:
        arr = arr[:, None]
    if arr.ndim != 2:
        raise ValueError(f"audio buffer must be 1-D or 2-D, got shape {arr.shape}")
    return arr


def as_output(x):
    """Return mono buffers 1-D, multichannel buffers 2-D, as float32."""
    arr = as_2d(x)
    arr = np.ascontiguousarray(arr, dtype=np.float32)
    return arr[:, 0] if arr.shape[1] == 1 else arr


def peak(x) -> float:
    arr = as_2d(x)
    return float(np.max(np.abs(arr))) if arr.size else 0.0


def rms(x) -> float:
    arr = as_2d(x)
    return float(np.sqrt(np.mean(arr * arr))) if arr.size else 0.0


def normalize(x, target=PEAK):
    """Scale to ``target`` peak; silence is returned untouched."""
    arr = as_2d(x)
    mx = float(np.max(np.abs(arr))) if arr.size else 0.0
    if mx <= 1e-12:
        return as_output(arr)
    return as_output(arr / mx * float(target))


def to_stereo(x, pan: float = 0.0):
    """Constant-power pan of a mono buffer (``pan`` in -1..1)."""
    mono = np.asarray(x, dtype=np.float32)
    if mono.ndim == 2:
        return mono
    p = max(-1.0, min(1.0, float(pan)))
    angle = (p + 1.0) * np.pi / 4.0
    return np.column_stack([mono * np.cos(angle), mono * np.sin(angle)]).astype(np.float32)


def _gain_envelope(x, gain, sr: int = SAMPLE_RATE):
    """Multiply each channel by ``gain(freqs)`` using a circular rfft."""
    arr = as_2d(x)
    n = arr.shape[0]
    spec = np.fft.rfft(arr, axis=0)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    return as_output(np.fft.irfft(spec * gain(freqs)[:, None], n, axis=0))


# --- filters ----------------------------------------------------------------


def lowpass(x, cutoff: float, order: int = 2, sr: int = SAMPLE_RATE):
    """Zero-phase Butterworth-magnitude low-pass."""
    cutoff = max(10.0, float(cutoff))

    def gain(freqs):
        return 1.0 / np.sqrt(1.0 + (freqs / cutoff) ** (2 * order))

    return _gain_envelope(x, gain, sr)


def highpass(x, cutoff: float, order: int = 2):
    cutoff = max(10.0, float(cutoff))

    def gain(freqs):
        ratio = np.maximum(freqs, 1e-9) / cutoff
        return ratio**order / np.sqrt(1.0 + ratio ** (2 * order))

    return _gain_envelope(x, gain)


def bandpass(x, lo: float, hi: float, order: int = 2):
    """Low-pass then high-pass; ``lo``/``hi`` in Hz."""
    return highpass(lowpass(x, hi, order), lo, order)


def formant(x, centers, gains=None, widths=None):
    """Add vocal-tract resonances as smooth gaussian bumps in log frequency.

    ``centers`` is a list of Hz, ``gains`` linear multipliers (default 2.5),
    ``widths`` in octaves (default 0.22).  This is a filter-bank approximation:
    it colours the source the way a formant chart would, without unstable
    recursive coefficients.
    """
    centers = [max(40.0, float(c)) for c in np.atleast_1d(centers)]
    gains = np.atleast_1d(gains if gains is not None else np.full(len(centers), 2.5))
    widths = np.atleast_1d(widths if widths is not None else np.full(len(centers), 0.22))

    def gain(freqs):
        with np.errstate(divide="ignore"):
            octaves = np.log2(np.maximum(freqs, 1e-9)[:, None] / np.array(centers))
        total = np.zeros(len(freqs))
        for index in range(len(centers)):
            # gains/widths are reused cyclically if fewer were supplied
            width = float(widths[index % len(widths)])
            gain_value = float(gains[index % len(gains)])
            bump = np.exp(-0.5 * (octaves[:, index] / width) ** 2)
            # a formant boost of `g` adds (g - 1) on top of the dry signal
            total += (gain_value - 1.0) * bump
        return 1.0 + total

    return _gain_envelope(x, gain)


# --- character --------------------------------------------------------------


def soft_clip(x, drive: float = 1.0):
    """Tanh saturation with unity-ish makeup so it stays level-matched."""
    drive = max(0.0, float(drive))
    if drive <= 0.0:
        return as_output(as_2d(x))
    arr = as_2d(x)
    out = np.tanh(arr * (1.0 + drive * 3.0))
    return as_output(out / np.tanh(1.0 + drive * 3.0))


def bitcrush(x, bits: int = 8, hold: int = 1):
    """Quantise amplitude and (optionally) sample-and-hold."""
    arr = as_2d(x)
    bits = max(2, min(16, int(bits)))
    levels = 2.0 ** (bits - 1)
    out = np.round(arr * levels) / levels
    hold = max(1, int(hold))
    if hold > 1:
        idx = (np.arange(arr.shape[0]) // hold) * hold
        out = out[idx]
    return as_output(out)


def detune(x, ratio: float, sr: int = SAMPLE_RATE, periodic: bool = True):
    """Resample by ``ratio`` (2 ** (cents / 1200)).

    Naive resampling breaks a loop: the tail ends up a fraction of a cycle away
    from the head, which is an audible click on every repeat.  For periodic
    input we render a little past the loop and crossfade that continuation into
    the head, so the seam lands exactly where the waveform would have gone.
    """
    arr = as_2d(x)
    n = arr.shape[0]
    ratio = float(ratio)
    if n == 0 or ratio == 1.0:
        return as_output(arr)
    src = np.arange(n)

    if not periodic:
        idx = np.arange(n) * ratio
        out = np.empty_like(arr)
        for channel in range(arr.shape[1]):
            out[:, channel] = np.interp(idx, src, arr[:, channel], right=0.0)
        return as_output(out)

    keep = min(2048, n // 8)
    total = n + keep
    idx = (np.arange(total) * ratio) % n
    resampled = np.empty((total, arr.shape[1]), dtype=np.float32)
    for channel in range(arr.shape[1]):
        resampled[:, channel] = np.interp(idx, src, arr[:, channel])

    out = resampled[:n].copy()
    if keep > 0:
        fade = np.linspace(0.0, 1.0, keep, dtype=np.float32)[:, None]
        out[:keep] = resampled[n:n + keep] * (1.0 - fade) + resampled[:keep] * fade
    return as_output(out)


# --- reverb -----------------------------------------------------------------


def _impulse_response(size: float, sr: int = SAMPLE_RATE, seed: int = SEED):
    """Synthetic convolution IR: early reflections plus a dark noise tail."""
    size = max(0.0, min(1.0, float(size)))
    length = int(sr * (0.25 + 1.1 * size))
    t = np.arange(length) / sr
    decay = 0.18 + 0.9 * size  # seconds to -60 dB
    rng = np.random.default_rng(seed)
    tail = rng.standard_normal(length) * np.exp(-t * (6.9 / decay))
    # darken the tail: real rooms eat high frequencies first
    freqs = np.fft.rfftfreq(length, 1.0 / sr)
    tail = np.fft.irfft(
        np.fft.rfft(tail) / np.sqrt(1.0 + (freqs / (1800.0 + 6000.0 * size)) ** 2),
        length,
    )
    ir = 0.5 * tail
    for tap, gain in ((0.011, 1.0), (0.023, -0.6), (0.037, 0.45), (0.053, -0.3)):
        index = int(tap * sr * (0.6 + size))
        if index < length:
            ir[index] += gain
    norm = float(np.sqrt(np.sum(ir * ir))) or 1.0
    return ir / norm


def reverb(x, size: float = 0.5, wet: float = 0.3, seed: int = SEED, periodic: bool = True):
    """Convolution reverb; circular when ``periodic`` so loops never click."""
    arr = as_2d(x)
    n = arr.shape[0]
    if n == 0 or wet <= 0.0:
        return as_output(arr)
    ir = _impulse_response(size, seed=seed)
    if periodic:
        if len(ir) > n:
            ir = np.resize(ir, n)
        spec = np.fft.rfft(arr, n, axis=0) * np.fft.rfft(ir, n)[:, None]
        wet_sig = np.fft.irfft(spec, n, axis=0)
        dry_scale = np.sqrt(max(0.0, 1.0 - float(wet)))
        return as_output(arr * dry_scale + wet_sig * float(wet))
    length = n + len(ir) - 1
    spec = np.fft.rfft(arr, length, axis=0) * np.fft.rfft(ir, length)[:, None]
    wet_sig = np.fft.irfft(spec, length, axis=0)
    dry = np.pad(arr * np.sqrt(max(0.0, 1.0 - float(wet))), ((0, length - n), (0, 0)))
    return as_output(dry + wet_sig * float(wet))


# --- chains -----------------------------------------------------------------

# Blueprint section 5: how a place and a mind shape the whole mix.
BIOME_DSP = {
    "open": {"reverb_size": 0.30, "reverb_wet": 0.16, "cutoff": 16000.0, "air": 1.0},
    "cave": {"reverb_size": 0.82, "reverb_wet": 0.38, "cutoff": 6000.0, "air": 0.7},
    "forest": {"reverb_size": 0.22, "reverb_wet": 0.12, "cutoff": 12000.0, "air": 0.85},
    "void": {"reverb_size": 0.95, "reverb_wet": 0.45, "cutoff": 3200.0, "air": 0.5},
}


def sanity_dsp(sanity: float) -> dict:
    """Extra degradation for a sanity value: LPF, drive, crush, detune.

    Sanity >= 88 is clean.  Below that the filter closes, saturation rises, and
    from stage 3 on the signal is detuned and bit-crushed a little.
    """
    s = max(0.0, min(100.0, float(sanity)))
    lost = (100.0 - s) / 100.0
    return {
        "cutoff": 20000.0 * (1.0 - lost) ** 2 + 500.0 * lost,
        "drive": 0.6 * lost**2,
        "bits": 16 if s >= 65.0 else (10 if s >= 35.0 else 7),
        "hold": 1 if s >= 65.0 else (2 if s >= 35.0 else 3),
        "detune_cents": 0.0 if s >= 65.0 else (9.0 if s >= 35.0 else 28.0),
    }


def preset_for(biome: str, sanity: float, depth: float = 0.0) -> dict:
    """Combined DSP preset for a place, a sanity value and a depth layer.

    ``depth`` (0 = open air, 1 = deep underground) closes the filter further,
    matching the blueprint's ``depth_layer`` mapping.
    """
    key = str(getattr(biome, "value", biome)).lower()
    place = dict(BIOME_DSP.get(key, BIOME_DSP["open"]))
    mind = sanity_dsp(sanity)
    depth = max(0.0, min(1.0, float(depth)))
    place["cutoff"] = min(place["cutoff"], 20000.0 * (1.0 - 0.75 * depth))
    return {
        "cutoff": min(place["cutoff"], mind["cutoff"]),
        "reverb_size": place["reverb_size"],
        "reverb_wet": place["reverb_wet"],
        "drive": mind["drive"],
        "bits": mind["bits"],
        "hold": mind["hold"],
        "detune_cents": mind["detune_cents"],
        "air": place["air"],
    }


def apply_chain(x, preset: dict, periodic: bool = False, seed: int = SEED):
    """Run one buffer through the preset's filter/saturation/reverb chain."""
    arr = as_2d(x)
    cutoff = float(preset.get("cutoff", 20000.0))
    if cutoff < 19000.0:
        arr = lowpass(arr, cutoff)
    if preset.get("drive", 0.0) > 0.0:
        arr = soft_clip(arr, preset["drive"])
    if int(preset.get("bits", 16)) < 16:
        arr = bitcrush(arr, preset["bits"], preset.get("hold", 1))
    cents = float(preset.get("detune_cents", 0.0))
    if cents:
        arr = detune(arr, 2.0 ** (cents / 1200.0), periodic=periodic)
    wet = float(preset.get("reverb_wet", 0.0))
    if wet > 0.0:
        arr = reverb(arr, preset.get("reverb_size", 0.5), wet, seed=seed, periodic=periodic)
    return as_output(arr)
