"""Hydrology: flow accumulation, rivers and lakes.

RimWorld-style drainage: water enters at every column, flows downhill and
accumulates. High-flow columns become rivers; local sinks become lakes.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .zone_definition import BiomeDef


@dataclass
class Hydrology:
    flow: np.ndarray          # normalised accumulated flow 0..1
    river: np.ndarray         # bool per column
    lake: np.ndarray          # bool per column
    water_depth: np.ndarray   # metres per column


def compute_hydrology(elevation: np.ndarray, moisture: np.ndarray,
                      biome: BiomeDef) -> Hydrology:
    n = len(elevation)
    flow = np.ones(n, dtype=np.float64)
    sink = np.zeros(n, dtype=bool)

    # Descending elevation order: every cell routes its accumulated flow to
    # its lower neighbour. O(n log n), plenty for one zone.
    for i in np.argsort(-elevation):
        left = elevation[i - 1] if i > 0 else np.inf
        right = elevation[i + 1] if i < n - 1 else np.inf
        if min(left, right) >= elevation[i]:
            sink[i] = True
            continue
        j = i - 1 if left <= right else i + 1
        flow[j] += flow[i]

    flow_norm = (flow - flow.min()) / (flow.max() - flow.min() + 1e-6)

    river = np.zeros(n, dtype=bool)
    lake = np.zeros(n, dtype=bool)
    depth = np.zeros(n, dtype=np.float64)

    if biome.water_frequency > 0.0:
        # More water in the biome -> wider rivers.
        river_fraction = 0.02 + 0.10 * biome.water_frequency
        threshold = np.percentile(flow, 100.0 * (1.0 - river_fraction))
        wet = moisture > 0.35
        river = (flow >= threshold) & wet
        # Sinks with enough catchment and moisture pool into lakes.
        lake = sink & wet & (flow > np.percentile(flow, 80))
        depth[river] = 0.4 + 1.2 * flow_norm[river]
        depth[lake] = 0.8 + 1.8 * flow_norm[lake]

    return Hydrology(flow=flow_norm, river=river, lake=lake, water_depth=depth)
