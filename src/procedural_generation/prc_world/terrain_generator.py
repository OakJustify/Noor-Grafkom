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
