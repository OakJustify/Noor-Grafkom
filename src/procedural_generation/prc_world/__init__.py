"""prc-world — Procedural World Generation for NOOR.

Public API:
- WorldGenerator: main entry point
- Data structures: WorldZone, BiomeDef, LevelTerrain, etc.
- Loaders: load_biomes, load_zones, load_fragments
- Terrain: generate_level_terrain
- Palette: BiomePalette, sanity transforms, shader uniforms
- Sanity morph: stage resolution, visual morph params
"""

from .world_generator import WorldGenerator, create_world_generator
from .zone_definition import (
    BiomeDef,
    BiomeType,
    CaveEntrance,
    DecorInstance,
    FragmentPlacement,
    FragmentType,
    Landmark,
    LandmarkType,
    LandmarkVisualState,
    LevelTerrain,
    Platform,
    SpawnAnchor,
    Vec2,
    WaterBody,
    sanity_stage_from_world_sanity,
    resolve_biome_for_sanity,
)
from .data_loader import (
    load_biomes,
    load_zones,
    load_fragments,
    get_biome,
    get_zone,
    get_landmark,
    get_fragment_type,
    get_zone_fragment_distribution,
    get_ordered_zones,
    get_unlocked_zones,
    clear_caches,
)
from .noise import (
    FastNoise,
    splitmix64,
)
from .world_fields import WorldFields, generate_fields
from .hydrology import Hydrology, compute_hydrology
from .material_map import (
    MATERIALS,
    TILE_SIZE,
    MaterialMap,
    build_material_map,
    extract_surface_platforms,
)
from .terrain_generator import (
    TerrainGenerator,
    generate_level_terrain,
)
from .palette import (
    BiomePalette,
    SanityPalette,
    generate_biome_palette,
    apply_sanity_transform,
    get_sanity_shader_uniforms,
    generate_shader_glsl,
    hsv_to_rgb,
    hsv_to_rgb_int,
    rgb_to_hsv,
)
from .sanity_morph import (
    MorphParams,
    get_morph_params,
    apply_morph_to_terrain,
    get_landmark_visual_state,
    get_sanity_curve_params,
    calculate_world_sanity,
)

__all__ = [
    # Main
    "WorldGenerator",
    "create_world_generator",
    # Zone defs
    "BiomeDef",
    "BiomeType",
    "CaveEntrance",
    "DecorInstance",
    "FragmentPlacement",
    "FragmentType",
    "Landmark",
    "LandmarkType",
    "LandmarkVisualState",
    "LevelTerrain",
    "Platform",
    "SpawnAnchor",
    "Vec2",
    "WaterBody",
    "sanity_stage_from_world_sanity",
    "resolve_biome_for_sanity",
    # Loaders
    "load_biomes",
    "load_zones",
    "load_fragments",
    "get_biome",
    "get_zone",
    "get_landmark",
    "get_fragment_type",
    "get_zone_fragment_distribution",
    "get_ordered_zones",
    "get_unlocked_zones",
    "clear_caches",
    # Terrain
    "TerrainGenerator",
    "FastNoise",
    "generate_level_terrain",
    "splitmix64",
    "WorldFields",
    "generate_fields",
    "Hydrology",
    "compute_hydrology",
    "MaterialMap",
    "build_material_map",
    "extract_surface_platforms",
    "MATERIALS",
    "TILE_SIZE",
    # Palette
    "BiomePalette",
    "SanityPalette",
    "generate_biome_palette",
    "apply_sanity_transform",
    "get_sanity_shader_uniforms",
    "generate_shader_glsl",
    "hsv_to_rgb",
    "hsv_to_rgb_int",
    "rgb_to_hsv",
    # Sanity morph
    "MorphParams",
    "get_morph_params",
    "apply_morph_to_terrain",
    "get_landmark_visual_state",
    "get_sanity_curve_params",
    "calculate_world_sanity",
]