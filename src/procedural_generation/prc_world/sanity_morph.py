"""Sanity stage resolution and morph logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from .zone_definition import BiomeDef, BiomeType, LevelTerrain, Vec2, sanity_stage_from_world_sanity, resolve_biome_for_sanity
from .data_loader import load_biomes, get_landmark


@dataclass(frozen=True)
class MorphParams:
    """Visual morph parameters for a sanity stage."""
    stage: int
    biome: BiomeType
    desaturation: float
    hue_shift: float
    contrast: float
    vertex_jitter: float
    mirror_factor: float
    fog_density: float
    void_noise: float
    vignette: float
    chromatic_aberration: float
    particle_override: Optional[str]
    decor_override: List[str]


def get_morph_params(biome: BiomeDef, world_sanity: float) -> MorphParams:
    stage = sanity_stage_from_world_sanity(world_sanity)
    intensity = 1.0 - world_sanity / 100.0

    if stage == 1:
        return MorphParams(
            stage=1, biome=biome.id,
            desaturation=0.0, hue_shift=0.0, contrast=1.0,
            vertex_jitter=0.0, mirror_factor=0.0, fog_density=0.0,
            void_noise=0.0, vignette=0.0, chromatic_aberration=0.0,
            particle_override=None, decor_override=[]
        )

    elif stage == 2:  # Fractured
        return MorphParams(
            stage=2, biome=biome.sanity_morph_stage2,
            desaturation=0.3, hue_shift=15.0, contrast=1.2,
            vertex_jitter=0.0, mirror_factor=0.0, fog_density=0.1,
            void_noise=0.0, vignette=0.2, chromatic_aberration=0.1,
            particle_override="void_dust", decor_override=["crack", "void_tendril", "bleeding_light"]
        )

    elif stage == 3:  # Labyrinth
        return MorphParams(
            stage=3, biome=biome.sanity_morph_stage3,
            desaturation=0.6, hue_shift=45.0, contrast=1.5,
            vertex_jitter=2.0 * intensity, mirror_factor=0.5 * intensity, fog_density=0.6 * intensity,
            void_noise=0.0, vignette=0.5 * intensity, chromatic_aberration=0.3 * intensity,
            particle_override="glitch_shards", decor_override=["glitch_shard", "mirror_surface", "inverted_decor"]
        )

    else:  # Stage 4 - End Void
        return MorphParams(
            stage=4, biome=BiomeType.END_VOID,
            desaturation=0.9, hue_shift=0.0, contrast=1.0,
            vertex_jitter=0.0, mirror_factor=0.0, fog_density=0.0,
            void_noise=0.3 * intensity, vignette=0.8, chromatic_aberration=0.5,
            particle_override="light_rays", decor_override=["void_glyph", "abstract_form"]
        )


def apply_morph_to_terrain(terrain: LevelTerrain, world_sanity: float) -> LevelTerrain:
    """Apply sanity morph to terrain (visual only, geometry unchanged)."""
    morph = get_morph_params(terrain.biome, world_sanity)

    # Heightmap unchanged - pure visual morph
    # Platforms unchanged - positions same, only shader params change

    # Update biome reference to morphed biome
    all_biomes = load_biomes()
    morphed_biome = all_biomes[morph.biome]

    return LevelTerrain(
        zone_id=terrain.zone_id,
        biome=morphed_biome,
        world_sanity=world_sanity,
        heightmap=terrain.heightmap,
        platforms=terrain.platforms,
        water_bodies=terrain.water_bodies,
        cave_entrances=terrain.cave_entrances,
        spawn_anchors=terrain.spawn_anchors,
        fragments=terrain.fragments,
        decor=terrain.decor,
        landmark=terrain.landmark,
        landmark_pos=terrain.landmark_pos,
    )


def get_landmark_visual_state(landmark_id: str, world_sanity: float) -> Dict[str, str]:
    """Get visual state for landmark at current sanity."""
    landmark = get_landmark(landmark_id)
    stage = sanity_stage_from_world_sanity(world_sanity)
    visual = landmark.visual_states.get(stage, landmark.visual_states[1])
    return {
        "sprite": visual.sprite,
        "particles": visual.particles,
        "audio": visual.audio,
    }


def get_sanity_curve_params(seed: int) -> Dict[str, float]:
    """Deterministic sanity decay curve parameters."""
    # Derived from seed for reproducibility
    rng = np.random.RandomState(seed & 0xFFFFFFFF)
    return {
        "base_decay_rate": 0.05 + rng.uniform(-0.01, 0.01),
        "fragment_reduction": rng.uniform(0.8, 1.2),
        "combat_penalty": rng.uniform(1.5, 2.5),
        "exploration_bonus": rng.uniform(0.3, 0.7),
        "threshold_1": 75.0,
        "threshold_2": 50.0,
        "threshold_3": 25.0,
        "threshold_4": 0.0,
    }


def calculate_world_sanity(
    base_sanity: float,
    fragments_collected: List[str],
    time_elapsed: float,
    deaths: int,
    combat_events: int,
    exploration_progress: float,
    seed: int = 42,
) -> float:
    """Calculate world sanity from game state."""
    params = get_sanity_curve_params(seed)

    sanity = base_sanity

    # Fragment rewards
    fragment_rewards = {
        "MEMORY": 0.5,
        "ESSENCE": 2.0,
        "SHARD": 8.0,
        "CORE": 25.0,
    }
    for frag_id in fragments_collected:
        # parse type from id like "zone_01_CORE_0"
        for ftype, reward in fragment_rewards.items():
            if ftype in frag_id:
                sanity -= reward * params["fragment_reduction"]
                break

    # Time decay
    sanity -= time_elapsed * params["base_decay_rate"]

    # Death penalty
    sanity -= deaths * 5.0

    # Combat events
    sanity -= combat_events * params["combat_penalty"]

    # Exploration bonus
    sanity += exploration_progress * 100.0 * params["exploration_bonus"]

    return max(0.0, min(100.0, sanity))