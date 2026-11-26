"""Platform types and data definitions — O1: Platform Prefab Library (opencode).

This module defines all platform categories, variants, and validation logic.
opencode implements the concrete prefabs/assets; this provides the data contracts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class PlatformType(str, Enum):
    """Platform categories — must match prefab naming: Platform_[Category]_[Variant]."""
    TABLE = "table"
    CHAIR = "chair"
    BOX = "box"
    BOOK_STACK = "book_stack"
    SHELF = "shelf"
    CABINET = "cabinet"
    BED = "bed"
    SOFA = "sofa"
    APPLIANCE = "appliance"
    MISC = "misc"


# Minimum variant counts per category (from TASK_SPLIT_SPEC.md)
MIN_VARIANTS = {
    PlatformType.TABLE: 4,
    PlatformType.CHAIR: 4,
    PlatformType.BOX: 5,
    PlatformType.BOOK_STACK: 3,
    PlatformType.SHELF: 3,
    PlatformType.CABINET: 3,
    PlatformType.BED: 2,
    PlatformType.SOFA: 2,
    PlatformType.APPLIANCE: 3,
    PlatformType.MISC: 4,
}

# Human-readable examples per category
CATEGORY_EXAMPLES = {
    PlatformType.TABLE: ["Dining", "Coffee", "Side", "Desk"],
    PlatformType.CHAIR: ["Dining", "Armchair", "Stool", "Office"],
    PlatformType.BOX: ["Cardboard", "Wooden", "Plastic", "Metal", "Storage"],
    PlatformType.BOOK_STACK: ["Horizontal", "Vertical", "Scattered"],
    PlatformType.SHELF: ["Bookshelf", "Floating", "Corner"],
    PlatformType.CABINET: ["Kitchen", "Wardrobe", "Bedside"],
    PlatformType.BED: ["Single", "Double"],
    PlatformType.SOFA: ["TwoSeater", "ThreeSeater"],
    PlatformType.APPLIANCE: ["Fridge", "WashingMachine", "Oven"],
    PlatformType.MISC: ["Piano", "TVStand", "Dresser", "Trunk"],
}


@dataclass
class PlatformData:
    """ScriptableObject-equivalent data for a platform variant.
    
    opencode creates one instance per prefab variant.
    freebuff reads these at runtime for validation/spawn checks.
    """
    platform_type: PlatformType
    variant_name: str                  # e.g., "Dining", "Coffee"
    max_stand_angle: float = 45.0      # degrees — max slope player can stand on
    is_stable: bool = True             # false = wobbles, tips, or breaks
    creak_sound: Optional[str] = None  # audio clip path (optional)
    
    # Computed at runtime
    prefab_path: str = ""              # e.g., "Assets/Prefabs/Platforms/Generated/Platform_Table_Dining.prefab"
    
    @property
    def prefab_name(self) -> str:
        """Standardized prefab name: Platform_[Type]_[Variant]."""
        return f"Platform_{self.platform_type.value.title()}_{self.variant_name}"


@dataclass
class PlatformValidator:
    """Validation rules for platform prefabs (opencode runs these)."""
    
    required_tag: str = "Platform"
    required_layer: int = 7  # Layer.STANDABLE
    required_components: tuple[str, ...] = ("BoxCollider2D", "PlatformData")
    
    def validate(self, prefab_path: str, platform_data: PlatformData) -> list[str]:
        """Return list of validation errors (empty = valid)."""
        errors = []
        # Note: actual Unity prefab inspection happens in opencode's test script
        # This defines the contract
        if not platform_data.prefab_path:
            errors.append(f"{prefab_path}: missing prefab_path in PlatformData")
        if platform_data.max_stand_angle <= 0 or platform_data.max_stand_angle > 90:
            errors.append(f"{prefab_path}: max_stand_angle must be 1-90")
        return errors


# Factory for generating all required platform data entries (opencode uses this)
def generate_platform_catalog() -> list[PlatformData]:
    """Generate the complete platform catalog with all required variants."""
    catalog = []
    for ptype, min_count in MIN_VARIANTS.items():
        examples = CATEGORY_EXAMPLES.get(ptype, [f"Variant{i}" for i in range(1, min_count + 1)])
        for i, variant in enumerate(examples[:min_count]):
            catalog.append(PlatformData(
                platform_type=ptype,
                variant_name=variant,
                prefab_path=f"Assets/Prefabs/Platforms/Generated/Platform_{ptype.value.title()}_{variant}.prefab",
            ))
    return catalog


__all__ = [
    "PlatformType",
    "MIN_VARIANTS",
    "CATEGORY_EXAMPLES",
    "PlatformData",
    "PlatformValidator",
    "generate_platform_catalog",
]