"""Self-check for the RimWorld-style worldgen pipeline."""

import os
import sys

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "src",
))

from procedural_generation.prc_world import (  # noqa: E402
    MATERIALS,
    TILE_SIZE,
    generate_level_terrain,
)


def _plats(t):
    return [(p.x, p.y, p.width) for p in t.platforms]


def test_worldgen_is_deterministic():
    a = generate_level_terrain("zone_02_temperate_grove", 100.0, 42)
    b = generate_level_terrain("zone_02_temperate_grove", 100.0, 42)
    assert a.tiles == b.tiles
    assert _plats(a) == _plats(b)


def test_seed_changes_the_world():
    a = generate_level_terrain("zone_02_temperate_grove", 100.0, 42)
    b = generate_level_terrain("zone_02_temperate_grove", 100.0, 43)
    assert a.tiles != b.tiles


def test_surface_is_walkable_and_fully_covered():
    t = generate_level_terrain("zone_02_temperate_grove", 100.0, 42)
    q = [int(round(y / TILE_SIZE)) * TILE_SIZE for y in t.tiles["surface_y"]]
    # No rise steeper than one tile per column (ascent clamp).
    for prev, cur in zip(q, q[1:]):
        assert cur >= prev - TILE_SIZE
    # Platforms tile the whole *ground* surface with no gaps or overlaps.
    ground_plats = [p for p in t.platforms if p.layer_type == "GROUND"]
    assert sum(p.width for p in ground_plats) == len(q) * TILE_SIZE
    assert sorted(_plats(t))[0][0] == t.tiles["x0"]


def test_platforms_match_tile_surface():
    t = generate_level_terrain("zone_02_temperate_grove", 100.0, 42)
    ts = t.tiles["tile_size"]
    surf = t.tiles["surface_y"]
    for p in t.platforms:
        if p.layer_type != "GROUND":
            continue
        c0 = int(round((p.x - t.tiles["x0"]) / ts))
        n = int(p.width / ts)
        assert all(int(surf[c]) == int(p.y) for c in range(c0, c0 + n))


def test_materials_are_valid():
    t = generate_level_terrain("zone_03_arid_canyon", 60.0, 42)
    for col in t.tiles["materials"]:
        assert all(m in MATERIALS for m in col)
