"""Zone definitions, biome types, landmarks, and terrain data structures."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class BiomeType(Enum):
    SAFE_HAVEN = "SAFE_HAVEN"
    TEMPERATE_GROVE = "TEMPERATE_GROVE"
    ARID_CANYON = "ARID_CANYON"
    SWAMP_MIRE = "SWAMP_MIRE"
    BOREAL_TAIGA = "BOREAL_TAIGA"
    VOID_RUINS = "VOID_RUINS"
    FRACTURED_GROVE = "FRACTURED_GROVE"
    FRACTURED_WASTE = "FRACTURED_WASTE"
    LABYRINTH_MIRE = "LABYRINTH_MIRE"
    LABYRINTH_TAIGA = "LABYRINTH_TAIGA"
    END_VOID = "END_VOID"


class LandmarkType(Enum):
    ALTAR = "ALTAR"
    TREE = "TREE"
    SPIRE = "SPIRE"
    GATE = "GATE"
    THRESHOLD = "THRESHOLD"
    RUIN = "RUIN"


class FragmentType(Enum):
    MEMORY = "MEMORY"
    ESSENCE = "ESSENCE"
    SHARD = "SHARD"
    CORE = "CORE"


@dataclass(frozen=True)
class Vec2:
    x: float
    y: float

    def __iter__(self):
        return iter((self.x, self.y))

    @classmethod
    def from_list(cls, lst: List[float]) -> Vec2:
        return cls(lst[0], lst[1])


@dataclass(frozen=True)
class BiomeDef:
    id: BiomeType
    name: str
    base_temperature: float
    base_rainfall: float
    terrain_amplitude: float
    ridge_strength: float
    water_frequency: float
    cave_chance: float
    decor_palette: str
    creature_archetype_weights: Dict[str, float]
    sanity_morph_stage2: BiomeType
    sanity_morph_stage3: BiomeType
    palette_hue_range: Tuple[float, float]
    palette_saturation: Tuple[float, float]
    palette_value: Tuple[float, float]
    accent_hue: float
    weather: str
    parallax_layers: List[str]


@dataclass(frozen=True)
class LandmarkVisualState:
    sprite: str
    particles: str
    audio: str


@dataclass(frozen=True)
class Landmark:
    landmark_id: str
    landmark_type: LandmarkType
    world_pos: Vec2
    unlock_sanity: float
    visual_states: Dict[int, LandmarkVisualState]
    associated_cutscene: Optional[str] = None


@dataclass(frozen=True)
class WorldZone:
    zone_id: str
    biome: BiomeType
    x_range: Tuple[float, float]
    sanity_threshold: float
    landmark: str  # landmark_id
    territory_center: Vec2
    difficulty_tier: int
    fragment_density: float
    connecting_zone_ids: List[str]


@dataclass(frozen=True)
class FragmentTypeDef:
    id: FragmentType
    name: str
    sanity_reward: float
    color: Tuple[int, int, int]
    rarity: str
    description: str


@dataclass(frozen=True)
class Platform:
    x: float
    y: float
    width: float
    height: float
    layer_type: str  # GROUND, MID, HIGH, CEILING
    biome_decor_hint: str = ""
    island_top: int = 0
    island_middle: int = 0
    island_bottom: int = 0
    island_flip: bool = False
    is_reached: bool = True
    cracked: bool = False
    bouncy: bool = False
    conveyor_speed: float = 0.0


@dataclass(frozen=True)
class WaterBody:
    x_range: Tuple[float, float]
    depth: float
    flow_dir: float  # -1 left, 1 right
    biome_type: BiomeType


@dataclass(frozen=True)
class CaveEntrance:
    x: float
    depth_layer: str  # SHALLOW, DEEP, ABYSS
    biome_type: BiomeType


@dataclass(frozen=True)
class SpawnAnchor:
    x: float
    y: float
    archetype_weights: Dict[str, float]
    territory_id: str


@dataclass(frozen=True)
class FragmentPlacement:
    fragment_type: FragmentType
    world_pos: Vec2
    guardian_archetype: Optional[str]
    sanity_reward: float
    required_ability: Optional[str]


@dataclass(frozen=True)
class DecorInstance:
    decor_type: str
    world_pos: Vec2
    scale: float = 1.0
    rotation: float = 0.0


@dataclass(frozen=True)
class ParallaxLayer:
    name: str
    speed: float
    tile_width: int
    tile_height: int
    texture_path: str


@dataclass
class LevelTerrain:
    zone_id: str
    biome: BiomeDef
    world_sanity: float
    heightmap: List[float]
    platforms: List[Platform]
    water_bodies: List[WaterBody]
    cave_entrances: List[CaveEntrance]
    spawn_anchors: List[SpawnAnchor]
    fragments: List[FragmentPlacement]
    decor: List[DecorInstance]
    landmark: Optional[Landmark] = None
    landmark_pos: Optional[Vec2] = None
    tiles: Optional[Dict[str, Any]] = None


def sanity_stage_from_world_sanity(world_sanity: float) -> int:
    if world_sanity > 75:
        return 1
    elif world_sanity > 50:
        return 2
    elif world_sanity > 25:
        return 3
    return 4


def resolve_biome_for_sanity(base_biome: BiomeDef, world_sanity: float, all_biomes: Dict[BiomeType, BiomeDef]) -> BiomeDef:
    stage = sanity_stage_from_world_sanity(world_sanity)
    if stage == 1:
        return base_biome
    elif stage == 2:
        return all_biomes[base_biome.sanity_morph_stage2]
    elif stage == 3:
        return all_biomes[base_biome.sanity_morph_stage3]
    return all_biomes[BiomeType.END_VOID]