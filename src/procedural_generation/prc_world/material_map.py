"""Tile material map: surface + subsurface materials per column.

RimWorld-style tile grid. One column per ``TILE_SIZE`` pixels; rows go down
from the surface. The renderer reads this grid; collision platforms are
derived from the same surface so visuals and physics cannot drift apart.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .hydrology import Hydrology
from .world_fields import WorldFields

TILE_SIZE = 32
DEPTH_ROWS = 12
GROUND_Y = 640.0

MATERIALS = ("grass", "soil", "sand", "gravel", "rock", "water")


@dataclass
class MaterialMap:
    x0: float
    tile_size: int
    surface_y: List[float]     # world y of row 0 per column
    materials: List[List[str]]  # [column][row], row 0 = surface

    def to_dict(self) -> dict:
        return {
            "x0": self.x0,
            "tile_size": self.tile_size,
            "surface_y": self.surface_y,
            "materials": self.materials,
        }

    def width_px(self) -> float:
        return len(self.surface_y) * self.tile_size


def _surface_material(moisture: float, rock: float, temp: float,
                      slope: float, water: bool) -> str:
    if water:
        return "water"
    if slope > 6.0:
        return "rock" if rock > 0.45 else "gravel"
    if moisture < 0.30 and temp > 20:
        return "sand"
    if moisture < 0.40 and rock > 0.55:
        return "gravel"
    return "grass"


def build_material_map(fields: WorldFields, hydro: Hydrology,
                       x0: float, tile_size: int = TILE_SIZE,
                       depth_rows: int = DEPTH_ROWS) -> MaterialMap:
    elev = fields.elevation
    n = len(elev)
    surface_y: List[float] = []
    columns: List[List[str]] = []
    prev_y = None

    for i in range(n):
        left = elev[i - 1] if i > 0 else elev[i]
        right = elev[i + 1] if i < n - 1 else elev[i]
        # Slope per 16px regardless of tile size, so material thresholds stay put.
        slope = abs(float(right - left)) * (8.0 / tile_size)
        water = bool(hydro.river[i] or hydro.lake[i])
        top = _surface_material(
            float(fields.moisture[i]), float(fields.rock[i]),
            float(fields.temperature[i]), slope, water,
        )

        # Higher elevation -> smaller world y. Water sits one tile low.
        y = GROUND_Y - float(elev[i])
        y = round(y / tile_size) * tile_size
        if water:
            y += tile_size
        # Ascent is limited to one tile per column so every hill is walkable;
        # descents are left alone (cliffs are allowed).
        if prev_y is not None and y < prev_y - tile_size:
            y = prev_y - tile_size
        surface_y.append(y)
        prev_y = y

        rock_depth = 2 + int(round(6 * (1.0 - float(fields.rock[i]))))
        col: List[str] = [top]
        for row in range(1, depth_rows):
            if top == "sand":
                col.append("sand" if row < 4 else "rock")
            elif top == "water":
                col.append("soil" if row < 3 else "rock")
            elif top == "gravel":
                col.append("gravel" if row == 1 else ("soil" if row < rock_depth else "rock"))
            elif row < rock_depth:
                col.append("soil")
            else:
                col.append("rock")
        columns.append(col)

    return MaterialMap(x0=x0, tile_size=tile_size,
                       surface_y=surface_y, materials=columns)


def extract_surface_platforms(matmap: MaterialMap, rng) -> list:
    """Collision platforms from the material surface.

    Runs of equal height merge into one platform, so every tile column is
    covered and there are no gaps to fall through.
    """
    from .zone_definition import Platform

    ts = matmap.tile_size
    q = [int(round(y / ts)) * ts for y in matmap.surface_y]

    platforms = []
    start = 0
    for i in range(1, len(q) + 1):
        if i == len(q) or q[i] != q[start]:
            platforms.append(Platform(
                x=matmap.x0 + start * ts,
                y=float(q[start]),
                width=float((i - start) * ts),
                height=float(ts),
                layer_type="GROUND",
                biome_decor_hint="",
                island_top=rng.randrange(6),
                island_middle=rng.randrange(6),
                island_bottom=rng.randrange(6),
                island_flip=rng.random() < 0.5,
            ))
            start = i
    return platforms
