"""Deterministic noise primitives for world generation."""

from __future__ import annotations

import zlib

import numpy as np


def splitmix64(seed: int, domain: str) -> int:
    """Derive an independent 32-bit seed per generation domain.

    Uses crc32 instead of ``hash()`` so worlds are identical across runs.
    """
    h = (seed + zlib.crc32(domain.encode("utf-8"))) & 0xFFFFFFFFFFFFFFFF
    h = (h ^ (h >> 30)) * 0xBF58476D1CE4E5B9 & 0xFFFFFFFFFFFFFFFF
    h = (h ^ (h >> 27)) * 0x94D049BB133111EB & 0xFFFFFFFFFFFFFFFF
    h = h ^ (h >> 31)
    return h & 0xFFFFFFFF


class FastNoise:
    """Numpy-only Perlin/Simplex-like noise for deterministic heightmaps."""

    def __init__(self, seed: int):
        self.seed = seed & 0xFFFFFFFF
        self.perm = self._generate_permutation(self.seed)

    def _generate_permutation(self, seed: int) -> np.ndarray:
        rng = np.random.RandomState(seed)
        perm = np.arange(256, dtype=np.uint8)
        rng.shuffle(perm)
        return np.concatenate([perm, perm])

    def _fade(self, t: np.ndarray) -> np.ndarray:
        return t * t * t * (t * (t * 6 - 15) + 10)

    def _lerp(self, a: np.ndarray, b: np.ndarray, t: np.ndarray) -> np.ndarray:
        return a + t * (b - a)

    def _grad(self, hash_val: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        h = hash_val & 3
        u = np.where(h < 2, x, y)
        v = np.where(h < 2, y, x)
        return np.where((h & 1) == 0, u, -u) + np.where((h & 2) == 0, v, -v)

    def noise2d(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        xi = np.floor(x).astype(np.int64) & 255
        yi = np.floor(y).astype(np.int64) & 255
        xf = x - np.floor(x)
        yf = y - np.floor(y)

        u = self._fade(xf)
        v = self._fade(yf)

        aa = self.perm[self.perm[xi] + yi]
        ab = self.perm[self.perm[xi] + yi + 1]
        ba = self.perm[self.perm[xi + 1] + yi]
        bb = self.perm[self.perm[xi + 1] + yi + 1]

        x1 = self._lerp(self._grad(aa, xf, yf), self._grad(ba, xf - 1, yf), u)
        x2 = self._lerp(self._grad(ab, xf, yf - 1), self._grad(bb, xf - 1, yf - 1), u)
        return self._lerp(x1, x2, v)

    def fbm(self, x: np.ndarray, y: np.ndarray, octaves: int = 6,
            lacunarity: float = 2.0, gain: float = 0.5) -> np.ndarray:
        total = np.zeros_like(x)
        amplitude = 1.0
        frequency = 1.0
        max_value = 0.0
        for _ in range(octaves):
            total += self.noise2d(x * frequency, y * frequency) * amplitude
            max_value += amplitude
            amplitude *= gain
            frequency *= lacunarity
        return total / max_value

    def ridged_multifractal(self, x: np.ndarray, y: np.ndarray,
                            octaves: int = 4, lacunarity: float = 2.0,
                            gain: float = 0.5) -> np.ndarray:
        total = np.zeros_like(x)
        amplitude = 1.0
        frequency = 1.0
        for _ in range(octaves):
            n = np.abs(self.noise2d(x * frequency, y * frequency))
            n = 1.0 - n
            n = n * n
            total += n * amplitude
            amplitude *= gain
            frequency *= lacunarity
        return total
