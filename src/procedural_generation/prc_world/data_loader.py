"""Load biome, zone, and fragment data from JSON files."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple

from .zone_definition import (
    BiomeDef,
    BiomeType,
    FragmentType,
    FragmentTypeDef,
    Landmark,
    LandmarkType,
    LandmarkVisualState,
    Vec2,
    WorldZone,
)


_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_DATA_DIR = os.path.join(_BASE_DIR, "data")

_BIOMES_CACHE: Optional[Dict[BiomeType, BiomeDef]] = None
_ZONES_CACHE: Optional[Dict[str, WorldZone]] = None
_LANDMARKS_CACHE: Optional[Dict[str, Landmark]] = None
_FRAGMENTS_CACHE: Optional[Dict[FragmentType, FragmentTypeDef]] = None
_ZONE_DIST_CACHE: Optional[Dict[str, Dict[FragmentType, int]]] = None


def _load_json(filename: str) -> Any:
    path = os.path.join(_DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_biomes() -> Dict[BiomeType, BiomeDef]:
    global _BIOMES_CACHE
    if _BIOMES_CACHE is not None:
        return _BIOMES_CACHE

    data = _load_json("biomes.json")
    biomes: Dict[BiomeType, BiomeDef] = {}

    for b in data["biomes"]:
        biome_id = BiomeType(b["id"])
        weights = b.get("creature_archetype_weights", {})
        total = sum(weights.values())
        normalized = {k: v / total for k, v in weights.items()} if total > 0 else {}

        biomes[biome_id] = BiomeDef(
            id=biome_id,
            name=b["name"],
            base_temperature=b["base_temperature"],
            base_rainfall=b["base_rainfall"],
            terrain_amplitude=b["terrain_amplitude"],
            ridge_strength=b["ridge_strength"],
            water_frequency=b["water_frequency"],
            cave_chance=b["cave_chance"],
            decor_palette=b["decor_palette"],
            creature_archetype_weights=normalized,
            sanity_morph_stage2=BiomeType(b["sanity_morph_stage2"]),
            sanity_morph_stage3=BiomeType(b["sanity_morph_stage3"]),
            palette_hue_range=tuple(b["palette_hue_range"]),
            palette_saturation=tuple(b["palette_saturation"]),
            palette_value=tuple(b["palette_value"]),
            accent_hue=b["accent_hue"],
            weather=b["weather"],
            parallax_layers=b["parallax_layers"],
        )

    _BIOMES_CACHE = biomes
    return biomes


def load_zones() -> Tuple[Dict[str, WorldZone], Dict[str, Landmark]]:
    global _ZONES_CACHE, _LANDMARKS_CACHE
    if _ZONES_CACHE is not None and _LANDMARKS_CACHE is not None:
        return _ZONES_CACHE, _LANDMARKS_CACHE

    data = _load_json("zones.json")
    zones: Dict[str, WorldZone] = {}

    for z in data["zones"]:
        zones[z["zone_id"]] = WorldZone(
            zone_id=z["zone_id"],
            biome=BiomeType(z["biome"]),
            x_range=tuple(z["x_range"]),
            sanity_threshold=z["sanity_threshold"],
            landmark=z["landmark"],
            territory_center=Vec2.from_list(z["territory_center"]),
            difficulty_tier=z["difficulty_tier"],
            fragment_density=z["fragment_density"],
            connecting_zone_ids=z["connecting_zones"],
        )

    landmarks: Dict[str, Landmark] = {}
    for lid, lm in data.get("landmarks", {}).items():
        visual_states: Dict[int, LandmarkVisualState] = {}
        for stage_str, vs in lm["visual_states"].items():
            visual_states[int(stage_str)] = LandmarkVisualState(
                sprite=vs["sprite"],
                particles=vs["particles"],
                audio=vs["audio"],
            )
        landmarks[lid] = Landmark(
            landmark_id=lm["landmark_id"],
            landmark_type=LandmarkType(lm["landmark_type"]),
            world_pos=Vec2.from_list(lm["world_pos"]),
            unlock_sanity=lm["unlock_sanity"],
            visual_states=visual_states,
            associated_cutscene=lm.get("associated_cutscene"),
        )

    _ZONES_CACHE = zones
    _LANDMARKS_CACHE = landmarks
    return zones, landmarks


def load_fragments() -> Tuple[Dict[FragmentType, FragmentTypeDef], Dict[str, Dict[FragmentType, int]]]:
    global _FRAGMENTS_CACHE, _ZONE_DIST_CACHE
    if _FRAGMENTS_CACHE is not None and _ZONE_DIST_CACHE is not None:
        return _FRAGMENTS_CACHE, _ZONE_DIST_CACHE

    data = _load_json("fragments.json")
    fragments: Dict[FragmentType, FragmentTypeDef] = {}

    for f in data["fragment_types"]:
        fragments[FragmentType(f["id"])] = FragmentTypeDef(
            id=FragmentType(f["id"]),
            name=f["name"],
            sanity_reward=f["sanity_reward"],
            color=tuple(f["color"]),
            rarity=f["rarity"],
            description=f["description"],
        )

    zone_dist: Dict[str, Dict[FragmentType, int]] = {}
    for zone_id, dist in data.get("zone_distribution", {}).items():
        zone_dist[zone_id] = {FragmentType(k): v for k, v in dist.items()}

    _FRAGMENTS_CACHE = fragments
    _ZONE_DIST_CACHE = zone_dist
    return fragments, zone_dist


def get_biome(biome_type: BiomeType) -> BiomeDef:
    return load_biomes()[biome_type]


def get_zone(zone_id: str) -> WorldZone:
    zones, _ = load_zones()
    return zones[zone_id]


def get_landmark(landmark_id: str) -> Landmark:
    _, landmarks = load_zones()
    return landmarks[landmark_id]


def get_fragment_type(fragment_type: FragmentType) -> FragmentTypeDef:
    fragments, _ = load_fragments()
    return fragments[fragment_type]


def get_zone_fragment_distribution(zone_id: str) -> Dict[FragmentType, int]:
    _, zone_dist = load_fragments()
    return zone_dist.get(zone_id, {})


def get_ordered_zones() -> List[WorldZone]:
    zones, _ = load_zones()
    return sorted(zones.values(), key=lambda z: z.x_range[0])


def get_unlocked_zones(world_sanity: float) -> List[WorldZone]:
    all_zones = get_ordered_zones()
    return [z for z in all_zones if world_sanity <= z.sanity_threshold]


def clear_caches() -> None:
    global _BIOMES_CACHE, _ZONES_CACHE, _LANDMARKS_CACHE, _FRAGMENTS_CACHE, _ZONE_DIST_CACHE
    _BIOMES_CACHE = None
    _ZONES_CACHE = None
    _LANDMARKS_CACHE = None
    _FRAGMENTS_CACHE = None
    _ZONE_DIST_CACHE = None