"""Obstacle types and data definitions — O2: Obstacle Prefab Library (opencode).

This module defines all obstacle categories, variants, and validation logic.
opencode implements the concrete prefabs/assets; this provides the data contracts.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ObstacleType(str, Enum):
    """Obstacle categories — must match prefab naming: Obstacle_[Category]_[Variant]."""
    CLOTH_PILE = "cloth_pile"
    TOY_CLUSTER = "toy_cluster"
    WIRE_TANGLE = "wire_tangle"
    FURNITURE_LEG = "furniture_leg"
    RUG_EDGE = "rug_edge"
    THRESHOLD = "threshold"
    PLANT_POT = "plant_pot"
    DECOR_ITEM = "decor_item"
    STACKED_BOXES = "stacked_boxes"
    LAUNDRY_BASKET = "laundry_basket"


# Minimum variant counts per category (from TASK_SPLIT_SPEC.md)
MIN_VARIANTS = {
    ObstacleType.CLOTH_PILE: 3,
    ObstacleType.TOY_CLUSTER: 4,
    ObstacleType.WIRE_TANGLE: 3,
    ObstacleType.FURNITURE_LEG: 4,
    ObstacleType.RUG_EDGE: 3,
    ObstacleType.THRESHOLD: 3,
    ObstacleType.PLANT_POT: 3,
    ObstacleType.DECOR_ITEM: 4,
    ObstacleType.STACKED_BOXES: 3,
    ObstacleType.LAUNDRY_BASKET: 2,
}

# Human-readable examples per category
CATEGORY_EXAMPLES = {
    ObstacleType.CLOTH_PILE: ["Laundry", "Blankets", "Towels"],
    ObstacleType.TOY_CLUSTER: ["Blocks", "Plushies", "Cars", "Mixed"],
    ObstacleType.WIRE_TANGLE: ["ChargerCables", "ExtensionCords", "StringLights"],
    ObstacleType.FURNITURE_LEG: ["Table", "Chair", "Bed", "Cabinet"],
    ObstacleType.RUG_EDGE: ["CurledCorner", "Folded", "Torn"],
    ObstacleType.THRESHOLD: ["DoorSaddle", "Step", "TransitionStrip"],
    ObstacleType.PLANT_POT: ["Small", "Medium", "Large"],
    ObstacleType.DECOR_ITEM: ["Vase", "Lamp", "Frame", "Figurine"],
    ObstacleType.STACKED_BOXES: ["TwoHigh", "ThreeHigh", "LeaningTower"],
    ObstacleType.LAUNDRY_BASKET: ["Plastic", "Wicker"],
}

# Tuned parameters per category (opencode sets these in ObstacleData)
CATEGORY_TUNING = {
    ObstacleType.CLOTH_PILE:      {"tripping_chance": 0.3, "noise_level": 0.1, "can_be_cleared": True,  "clear_time": 1.5},
    ObstacleType.TOY_CLUSTER:     {"tripping_chance": 0.5, "noise_level": 0.7, "can_be_cleared": True,  "clear_time": 2.0},
    ObstacleType.WIRE_TANGLE:     {"tripping_chance": 0.8, "noise_level": 0.2, "can_be_cleared": True,  "clear_time": 3.0},
    ObstacleType.FURNITURE_LEG:   {"tripping_chance": 0.4, "noise_level": 0.0, "can_be_cleared": False, "clear_time": 0.0},
    ObstacleType.RUG_EDGE:        {"tripping_chance": 0.6, "noise_level": 0.1, "can_be_cleared": True,  "clear_time": 1.0},
    ObstacleType.THRESHOLD:       {"tripping_chance": 0.3, "noise_level": 0.0, "can_be_cleared": False, "clear_time": 0.0},
    ObstacleType.PLANT_POT:       {"tripping_chance": 0.2, "noise_level": 0.3, "can_be_cleared": True,  "clear_time": 2.5},
    ObstacleType.DECOR_ITEM:      {"tripping_chance": 0.2, "noise_level": 0.4, "can_be_cleared": True,  "clear_time": 1.5},
    ObstacleType.STACKED_BOXES:   {"tripping_chance": 0.7, "noise_level": 0.5, "can_be_cleared": True,  "clear_time": 3.0},
    ObstacleType.LAUNDRY_BASKET:  {"tripping_chance": 0.4, "noise_level": 0.2, "can_be_cleared": True,  "clear_time": 1.5},
}


@dataclass
class ObstacleData:
    """ScriptableObject-equivalent data for an obstacle variant.
    
    opencode creates one instance per prefab variant.
    freebuff reads these at runtime for tripping/noise/clear mechanics.
    """
    obstacle_type: ObstacleType
    variant_name: str                  # e.g., "Laundry", "Blocks"
    tripping_chance: float = 0.3       # 0-1: chance player trips on contact
    noise_level: float = 0.2           # 0-1: noise generated (attracts monsters)
    can_be_cleared: bool = True        # can player interact to remove
    clear_time: float = 1.5            # seconds to clear (if can_be_cleared)
    
    # Computed at runtime
    prefab_path: str = ""              # e.g., "Assets/Prefabs/Obstacles/Generated/Obstacle_ClothPile_Laundry.prefab"
    
    @property
    def prefab_name(self) -> str:
        """Standardized prefab name: Obstacle_[Type]_[Variant]."""
        type_str = self.obstacle_type.value.replace("_", "").title()
        return f"Obstacle_{type_str}_{self.variant_name}"


@dataclass
class ObstacleValidator:
    """Validation rules for obstacle prefabs (opencode runs these)."""
    
    required_tag: str = "Obstacle"
    required_layer: int = 8  # Layer.OBSTACLE
    required_components: tuple[str, ...] = ("Collider2D", "ObstacleData")
    
    def validate(self, prefab_path: str, obstacle_data: ObstacleData) -> list[str]:
        """Return list of validation errors (empty = valid)."""
        errors = []
        if not obstacle_data.prefab_path:
            errors.append(f"{prefab_path}: missing prefab_path in ObstacleData")
        if not 0 <= obstacle_data.tripping_chance <= 1:
            errors.append(f"{prefab_path}: tripping_chance must be 0-1")
        if not 0 <= obstacle_data.noise_level <= 1:
            errors.append(f"{prefab_path}: noise_level must be 0-1")
        if obstacle_data.can_be_cleared and obstacle_data.clear_time <= 0:
            errors.append(f"{prefab_path}: clear_time must be >0 when can_be_cleared=True")
        return errors


# Factory for generating all required obstacle data entries (opencode uses this)
def generate_obstacle_catalog() -> list[ObstacleData]:
    """Generate the complete obstacle catalog with all required variants."""
    catalog = []
    for otype, min_count in MIN_VARIANTS.items():
        examples = CATEGORY_EXAMPLES.get(otype, [f"Variant{i}" for i in range(1, min_count + 1)])
        tuning = CATEGORY_TUNING.get(otype, {})
        for i, variant in enumerate(examples[:min_count]):
            catalog.append(ObstacleData(
                obstacle_type=otype,
                variant_name=variant,
                tripping_chance=tuning.get("tripping_chance", 0.3),
                noise_level=tuning.get("noise_level", 0.2),
                can_be_cleared=tuning.get("can_be_cleared", True),
                clear_time=tuning.get("clear_time", 1.5),
                prefab_path=f"Assets/Prefabs/Obstacles/Generated/Obstacle_{otype.value.replace('_', '').title()}_{variant}.prefab",
            ))
    return catalog


__all__ = [
    "ObstacleType",
    "MIN_VARIANTS",
    "CATEGORY_EXAMPLES",
    "CATEGORY_TUNING",
    "ObstacleData",
    "ObstacleValidator",
    "generate_obstacle_catalog",
]