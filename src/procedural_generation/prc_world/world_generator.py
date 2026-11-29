"""WorldGenerator: zone sequencing, biome resolution, fragment/decor placement."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from .data_loader import (
    get_ordered_zones,
    get_unlocked_zones,
    get_biome,
    load_biomes,
    get_zone,
    get_landmark,
    get_zone_fragment_distribution,
)
from .noise import splitmix64
from .terrain_generator import generate_level_terrain
from .zone_definition import (
    BiomeDef,
    BiomeType,
    LevelTerrain,
    Landmark,
    ParallaxLayer,
    Vec2,
    WorldZone,
    sanity_stage_from_world_sanity,
    resolve_biome_for_sanity,
)
from .palette import BiomePalette, apply_sanity_transform, generate_biome_palette


@dataclass
class WorldGenerator:
    seed: int = 42

    def __post_init__(self):
        self._derive_seeds()
        self.biomes = load_biomes()
        self._zone_cache: Dict[Tuple[str, float], LevelTerrain] = {}

    def _derive_seeds(self):
        self.zone_seed = splitmix64(self.seed, "zone")
        self.terrain_seed = splitmix64(self.seed, "terrain")
        self.decor_seed = splitmix64(self.seed, "decor")
        self.palette_seed = splitmix64(self.seed, "palette")
        self.weather_seed = splitmix64(self.seed, "weather")
        self.sanity_seed = splitmix64(self.seed, "sanity")

    def generate_zone(self, zone_id: str, world_sanity: float) -> LevelTerrain:
        """Generate full L2 terrain for a zone at given sanity."""
        cache_key = (zone_id, round(world_sanity, 1))
        if cache_key in self._zone_cache:
            return self._zone_cache[cache_key]

        zone = get_zone(zone_id)
        base_biome = get_biome(zone.biome)
        biome = resolve_biome_for_sanity(base_biome, world_sanity, self.biomes)

        terrain = generate_level_terrain(zone_id, world_sanity, self.terrain_seed)
        self._zone_cache[cache_key] = terrain
        return terrain

    def get_zone_sequence(self) -> List[WorldZone]:
        return get_ordered_zones()

    def get_unlocked_zones(self, world_sanity: float) -> List[WorldZone]:
        return get_unlocked_zones(world_sanity)

    def get_current_zone(self, world_sanity: float) -> WorldZone:
        """Get the zone corresponding to current world sanity."""
        unlocked = self.get_unlocked_zones(world_sanity)
        if not unlocked:
            return get_ordered_zones()[0]
        return unlocked[-1]  # furthest unlocked

    def get_parallax_layers(self, biome: BiomeType, sanity_stage: int) -> List[ParallaxLayer]:
        """Load pre-rendered pycairo assets (placeholder returns empty)."""
        # Actual implementation loads from assets/nur/parallax/{biome}_{stage}/
        base_biome = self.biomes[biome]
        layers = []
        for i, name in enumerate(base_biome.parallax_layers):
            layers.append(ParallaxLayer(
                name=name,
                speed=0.05 + i * 0.15,
                tile_width=960,
                tile_height=540,
                texture_path=f"assets/parallax/{biome.value.lower()}_{sanity_stage}/{name}.png",
            ))
        return layers

    def get_palette(self, biome: BiomeType, sanity_stage: int) -> BiomePalette:
        base = generate_biome_palette(self.biomes[biome], self.palette_seed)
        return apply_sanity_transform(base, sanity_stage, self.palette_seed)

    def get_sanity_shader_params(self, world_sanity: float) -> Dict[str, float]:
        stage = sanity_stage_from_world_sanity(world_sanity)
        intensity = 1.0 - world_sanity / 100.0
        return {
            "stage": float(stage),
            "intensity": intensity,
            "time": 0.0,
            "seed": float(self.sanity_seed & 0xFFFFFFFF),
            "glitch_strength": intensity * 0.5,
            "chromatic_aberration": intensity * 0.3,
            "vignette": intensity * 0.8,
            "desaturation": min(0.9, intensity * 1.2),
        }

    def get_creature_archetype_weights(self, biome: BiomeType, world_sanity: float) -> Dict[str, float]:
        base_biome = self.biomes[biome]
        resolved = resolve_biome_for_sanity(base_biome, world_sanity, self.biomes)
        return resolved.creature_archetype_weights

    def advance_stage(self, current_sanity: float) -> Optional[WorldZone]:
        """Return next zone if sanity threshold met, else None."""
        all_zones = self.get_zone_sequence()
        for zone in all_zones:
            if current_sanity <= zone.sanity_threshold:
                return zone
        return None


def create_world_generator(seed: int = 42) -> WorldGenerator:
    return WorldGenerator(seed=seed)