"""Terrain generation: fields -> hydrology -> material tiles -> collision."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List

from .hydrology import compute_hydrology
from .material_map import (
    TILE_SIZE,
    MaterialMap,
    build_material_map,
    extract_surface_platforms,
)
from .noise import splitmix64
from .world_fields import generate_fields
from .zone_definition import (
    BiomeDef,
    CaveEntrance,
    DecorInstance,
    FragmentPlacement,
    FragmentType,
    LevelTerrain,
    Platform,
    SpawnAnchor,
    Vec2,
    WaterBody,
    sanity_stage_from_world_sanity,
    resolve_biome_for_sanity,
)

# One zone is short (800-1400px); stretch levels so a run has room.
MIN_LEVEL_WIDTH = 6400


@dataclass
class TerrainGenerator:
    seed: int

    def place_decor(self, platforms: List[Platform], biome: BiomeDef,
                    world_sanity: float, decor_seed: int) -> List[DecorInstance]:
        """Poisson-disc decor placement per platform segment."""
        stage = sanity_stage_from_world_sanity(world_sanity)
        decor: List[DecorInstance] = []
        rng = random.Random(decor_seed)

        decor_pools = self._get_decor_pool(biome, stage)
        if not decor_pools:
            return decor

        for plat in platforms:
            if plat.width < 50:
                continue
            n_attempts = max(1, int(plat.width / 60))
            min_dist = 30.0

            for _ in range(n_attempts):
                x = plat.x + rng.uniform(20, plat.width - 20)
                y = plat.y - rng.uniform(10, 50)

                too_close = any(
                    (d.world_pos.x - x) ** 2 + (d.world_pos.y - y) ** 2 < min_dist ** 2
                    for d in decor
                )
                if too_close:
                    continue

                decor.append(DecorInstance(
                    decor_type=rng.choice(decor_pools),
                    world_pos=Vec2(x, y),
                    scale=rng.uniform(0.8, 1.2),
                    rotation=rng.uniform(-0.1, 0.1),
                ))

        return decor

    def _get_decor_pool(self, biome: BiomeDef, stage: int) -> List[str]:
        base_pools = {
            "haven": ["glowing_flower", "soft_grass", "stone_marker"],
            "grove": ["fern", "fallen_log", "mushroom_cluster"],
            "canyon": ["cracked_earth", "bleached_bone", "cactus"],
            "mire": ["reeds", "lily_pad", "submerged_root"],
            "taiga": ["pine_needles", "frost_crystal", "icicle"],
            "ruins": ["floating_glyph", "broken_arch", "void_dust"],
            "fractured_grove": ["cracked_tree", "bleeding_light", "void_tendril"],
            "fractured_waste": ["shattered_rock", "void_dust", "bleached_bone"],
            "labyrinth_mire": ["mirror_water", "inverted_root", "glitch_moss"],
            "labyrinth_taiga": ["inverted_tree", "frozen_void", "crystal_shard"],
            "end_void": ["void_glyph", "abstract_form"],
        }

        pool = base_pools.get(biome.decor_palette, [])
        if stage >= 2:
            corruption = ["crack", "void_tendril", "bleeding_light", "glitch_shard"]
            pool = pool + corruption
        return pool

    def place_fragments(self, platforms: List[Platform], zone_id: str,
                        world_sanity: float, fragment_dist: Dict[FragmentType, int],
                        seed: int) -> List[FragmentPlacement]:
        """Deterministic fragment placement."""
        fragments: List[FragmentPlacement] = []
        rng = random.Random(splitmix64(seed, f"fragments_{zone_id}"))

        candidates = []
        for plat in platforms:
            if plat.layer_type != "GROUND" and plat.layer_type != "MID":
                continue
            n = max(1, int(plat.width / 200))
            for i in range(n):
                x = plat.x + (i + 0.5) * plat.width / n
                candidates.append((x, plat.y))

        if not candidates:
            return fragments

        rng.shuffle(candidates)
        cand_idx = 0

        for frag_type in [FragmentType.CORE, FragmentType.SHARD,
                          FragmentType.ESSENCE, FragmentType.MEMORY]:
            count = fragment_dist.get(frag_type, 0)
            for _ in range(count):
                if cand_idx >= len(candidates):
                    for plat in platforms:
                        x = plat.x + rng.uniform(50, max(50, plat.width - 50))
                        candidates.append((x, plat.y - 50))
                    if cand_idx >= len(candidates):
                        break

                x, y = candidates[cand_idx]
                cand_idx += 1

                guardian = None
                if frag_type == FragmentType.SHARD:
                    guardian = "territorial"
                elif frag_type == FragmentType.ESSENCE:
                    guardian = "scavenger"
                elif frag_type == FragmentType.CORE:
                    guardian = "guardian"

                frag_def = self._get_fragment_def(frag_type)
                fragments.append(FragmentPlacement(
                    fragment_type=frag_type,
                    world_pos=Vec2(x, y),
                    guardian_archetype=guardian,
                    sanity_reward=frag_def.sanity_reward,
                    required_ability=None,
                ))

        return fragments

    def _get_fragment_def(self, frag_type: FragmentType):
        from .data_loader import get_fragment_type
        return get_fragment_type(frag_type)

    def place_spawn_anchors(self, platforms: List[Platform], zone: "WorldZone",
                            biome: BiomeDef) -> List[SpawnAnchor]:
        """Spawn anchors near territory center."""
        anchors: List[SpawnAnchor] = []
        tx, ty = zone.territory_center.x, zone.territory_center.y
        anchors.append(SpawnAnchor(
            x=tx,
            y=ty,
            archetype_weights=biome.creature_archetype_weights,
            territory_id=f"{zone.zone_id}_main",
        ))

        ground_plats = [p for p in platforms if p.layer_type == "GROUND"]
        for i, plat in enumerate(ground_plats[::3]):
            anchors.append(SpawnAnchor(
                x=plat.x + plat.width * 0.5,
                y=plat.y,
                archetype_weights=biome.creature_archetype_weights,
                territory_id=f"{zone.zone_id}_secondary_{i}",
            ))

        return anchors


def _water_bodies(hydro, matmap: MaterialMap, biome: BiomeDef) -> List[WaterBody]:
    """Group contiguous wet columns into water bodies."""
    wet = hydro.river | hydro.lake
    bodies: List[WaterBody] = []
    ts = matmap.tile_size
    i = 0
    while i < len(wet):
        if not wet[i]:
            i += 1
            continue
        j = i
        while j < len(wet) and wet[j]:
            j += 1
        bodies.append(WaterBody(
            x_range=(matmap.x0 + i * ts, matmap.x0 + j * ts),
            depth=float(hydro.water_depth[i:j].max()),
            flow_dir=1.0,
            biome_type=biome.id,
        ))
        i = j
    return bodies


def _roll_platform_behavior(rng: random.Random) -> dict:
    """Mutually exclusive special behavior for a floating platform."""
    roll = rng.random()
    if roll < 0.25:
        return {"cracked": True, "bouncy": False, "conveyor_speed": 0.0}
    if roll < 0.35:
        return {"cracked": False, "bouncy": True, "conveyor_speed": 0.0}
    if roll < 0.45:
        return {"cracked": False, "bouncy": False,
                "conveyor_speed": rng.choice((-60.0, 60.0))}
    return {"cracked": False, "bouncy": False, "conveyor_speed": 0.0}


def _place_floating_platforms(matmap: MaterialMap, rng: random.Random) -> List[Platform]:
    """Add platformer-style floating ledges above the continuous ground.

    Sparse layout: ~12-16 main platforms with wide gaps (280-360 px), each gap
    bridged by a single mid-height stepping stone. Heights alternate between a
    high band (448-512) and a low band (544-576) so upper and lower platforms
    never crowd the same vertical slice. Every platform is reachability-checked.
    """
    from .zone_definition import Platform

    ts = matmap.tile_size
    n = len(matmap.surface_y)
    platforms: List[Platform] = []
    anchors: List[Tuple[float, float, float]] = []

    MAX_UP = 96
    MAX_DOWN = 256
    MAX_HORIZ = 200
    widths = (128, 160, 192, 224)
    high_offsets = (144, 160, 176)
    low_offsets = (96, 112)

    endx = matmap.x0 + n * ts - 200

    def ground_y_at(px):
        idx = int((px - matmap.x0) / ts)
        idx = max(0, min(n - 1, idx))
        return float(matmap.surface_y[idx])

    def reachable(cx, cy, width):
        gy = ground_y_at(cx)
        if gy - cy <= MAX_UP and cy <= gy - 32:
            return True
        for (ax, ay, aw) in anchors:
            gap = (cx - width / 2.0) - (ax + aw / 2.0)
            if gap < 0:
                gap = 0.0
            dy = cy - ay
            if gap <= MAX_HORIZ and -MAX_UP <= dy <= MAX_DOWN:
                return True
        return False

    def make_platform(x, y, width):
        cx = x + width / 2.0
        gy = ground_y_at(cx)
        if y < 120 or y >= gy - 32:
            y = gy - 96
        is_reached = reachable(cx, y, width)
        p = Platform(
            x=float(x), y=float(y), width=float(width), height=float(ts),
            layer_type="MID", biome_decor_hint="",
            island_top=rng.randrange(6), island_middle=rng.randrange(6),
            island_bottom=rng.randrange(6), island_flip=rng.random() < 0.5,
            is_reached=is_reached,
            **_roll_platform_behavior(rng),
        )
        platforms.append(p)
        if is_reached:
            anchors.append((cx, y, width))
        return p

    x = matmap.x0 + rng.randint(200, 320)
    high = False
    prev_y_cluster = None
    while x < endx - 200:
        width = rng.choice(widths)
        if x + width > endx:
            width = endx - x
            if width < 64:
                break
        gy = ground_y_at(x + width / 2)
        if prev_y_cluster is None:
            off = rng.choice((80, 96))
        elif high:
            off = int(round((gy - (prev_y_cluster - rng.choice((32, 48, 64)))) / 1.0))
            off = max(128, min(192, off))
        else:
            off = int(round((gy - (prev_y_cluster + rng.choice((32, 48, 64)))) / 1.0))
            off = max(80, min(144, off))
        y = round((gy - off) / ts) * ts
        if y < 120 or y >= gy - 32:
            y = gy - 96
        make_platform(x, y, width)
        prev_y_cluster = y

        # stepping stone in the gap (mid height)
        gap = rng.randint(280, 360)
        stone_x = x + width + (gap - 128) // 2
        if stone_x + 96 < endx:
            stone_w = rng.choice((96, 128))
            if stone_x + stone_w <= endx:
                sgy = ground_y_at(stone_x + stone_w / 2)
                if platforms and platforms[-1].is_reached:
                    prev_y = platforms[-1].y
                    stone_y = round((prev_y - rng.choice((0, 32, 48, 64))) / ts) * ts
                else:
                    stone_y = round((sgy - rng.choice((96, 112))) / ts) * ts
                if stone_y < 120 or stone_y >= sgy - 32:
                    stone_y = sgy - 96
                make_platform(stone_x, stone_y, stone_w)
                prev_y_cluster = platforms[-1].y

        x = x + width + gap
        high = not high
    return platforms


def generate_level_terrain(zone_id: str, world_sanity: float,
                           seed: int = 42) -> LevelTerrain:
    """Main entry point: generate full LevelTerrain for a zone."""
    from .data_loader import (
        get_zone, get_landmark, get_biome,
        get_zone_fragment_distribution, load_biomes,
    )

    zone = get_zone(zone_id)
    base_biome = get_biome(zone.biome)
    all_biomes = load_biomes()
    biome = resolve_biome_for_sanity(base_biome, world_sanity, all_biomes)
    landmark = get_landmark(zone.landmark)
    fragment_dist = get_zone_fragment_distribution(zone_id)

    level_width = max(int(zone.x_range[1] - zone.x_range[0]), MIN_LEVEL_WIDTH)
    n_cols = max(2, int(round(level_width / TILE_SIZE)))

    tgen = TerrainGenerator(splitmix64(seed, f"terrain_{zone_id}"))
    fields = generate_fields(tgen.seed, n_cols, TILE_SIZE, biome)
    hydro = compute_hydrology(fields.elevation, fields.moisture, biome)
    matmap = build_material_map(fields, hydro, x0=zone.x_range[0])

    platforms = extract_surface_platforms(matmap, random.Random(tgen.seed))
    # Add platformer-style floating ledges (gaps + height variation) above the
    # continuous walkable ground.
    platforms = platforms + _place_floating_platforms(matmap, random.Random(tgen.seed + 1))
    decor = tgen.place_decor(platforms, biome, world_sanity,
                             splitmix64(seed, f"decor_{zone_id}"))
    fragments = tgen.place_fragments(platforms, zone_id, world_sanity,
                                     fragment_dist, seed)
    spawn_anchors = tgen.place_spawn_anchors(platforms, zone, biome)

    cave_entrances: List[CaveEntrance] = []
    if biome.cave_chance > 0:
        n_caves = max(1, int(level_width * biome.cave_chance * 0.001))
        rng = random.Random(splitmix64(seed, f"caves_{zone_id}"))
        for _ in range(n_caves):
            x = zone.x_range[0] + rng.uniform(100, level_width - 100)
            layer = rng.choice(["SHALLOW", "DEEP", "ABYSS"])
            cave_entrances.append(CaveEntrance(x=x, depth_layer=layer,
                                               biome_type=biome.id))

    return LevelTerrain(
        zone_id=zone_id,
        biome=biome,
        world_sanity=world_sanity,
        heightmap=fields.elevation.tolist(),
        platforms=platforms,
        water_bodies=_water_bodies(hydro, matmap, biome),
        cave_entrances=cave_entrances,
        spawn_anchors=spawn_anchors,
        fragments=fragments,
        decor=decor,
        landmark=landmark,
        landmark_pos=landmark.world_pos,
        tiles=matmap.to_dict(),
    )
