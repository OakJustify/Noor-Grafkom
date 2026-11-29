"""Multi-field worldgen: elevation, moisture, rock hardness, temperature.

RimWorld-style layered fields. Every field is independent noise so materials
and vegetation do not all correlate with elevation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .noise import FastNoise, splitmix64
from .zone_definition import BiomeDef


def _normalize(arr: np.ndarray) -> np.ndarray:
    lo, hi = float(arr.min()), float(arr.max())
    if hi - lo < 1e-6:
        return np.full_like(arr, 0.5)
    return (arr - lo) / (hi - lo)


@dataclass
class WorldFields:
    elevation: np.ndarray   # pixels above the 640 baseline
    moisture: np.ndarray    # 0..1
    rock: np.ndarray        # 0..1 hardness
    temperature: np.ndarray  # °C


def generate_fields(seed: int, n_cols: int, step: float, biome: BiomeDef) -> WorldFields:
    """Generate independent noise fields for one zone."""
    x = np.arange(n_cols, dtype=np.float32) * float(step)
    zero = np.zeros_like(x)
    elev_noise = FastNoise(splitmix64(seed, "elevation"))
    moist_noise = FastNoise(splitmix64(seed, "moisture"))
    rock_noise = FastNoise(splitmix64(seed, "rock"))
    temp_noise = FastNoise(splitmix64(seed, "temperature"))

    # Continents (broad) + hills (walkable) + ridges (sharp outcrops).
    continent = elev_noise.fbm(x * 0.0008, zero, octaves=4)
    hills = elev_noise.fbm(x * 0.004, zero, octaves=5)
    ridges = elev_noise.ridged_multifractal(x * 0.002, zero, octaves=4)
    base = _normalize(continent * 0.6 + hills * 0.4) - 0.5
    ridge = _normalize(ridges) - 0.5
    elevation = (base + ridge * biome.ridge_strength * 0.8) * biome.terrain_amplitude * 3.0

    rainfall = min(1.0, biome.base_rainfall / 1500.0)
    moisture = np.clip(
        _normalize(moist_noise.fbm(x * 0.002 + 1000, zero, octaves=4)) * 0.65
        + rainfall * 0.35,
        0.0, 1.0,
    )

    rock = np.clip(
        _normalize(rock_noise.fbm(x * 0.003 + 2000, zero, octaves=4)) * 0.6
        + biome.ridge_strength * 0.4,
        0.0, 1.0,
    )

    temperature = (
        biome.base_temperature
        + (_normalize(temp_noise.fbm(x * 0.001 + 3000, zero, octaves=3)) - 0.5) * 8.0
    )

    return WorldFields(
        elevation=elevation.astype(np.float32),
        moisture=moisture.astype(np.float32),
        rock=rock.astype(np.float32),
        temperature=temperature.astype(np.float32),
    )
