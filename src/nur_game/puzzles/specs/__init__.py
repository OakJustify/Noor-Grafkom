"""Puzzle Specifications — O3: Puzzle Design Specification (opencode).

This module provides:
- `load_puzzle_catalog()`: loads and validates puzzle_catalog.json against schema.json
- `validate_catalog()`: validates a catalog dict against schema
- Constants for category validation

opencode delivers the JSON files; freebuff consumes them via this module.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import jsonschema

try:
    import jsonschema as _jsonschema_mod
    HAS_JSONSCHEMA = True
except ImportError:
    _jsonschema_mod = None  # type: ignore
    HAS_JSONSCHEMA = False


CATALOG_PATH = Path(__file__).parent / "puzzle_catalog.json"
SCHEMA_PATH = Path(__file__).parent / "schema.json"

VALID_CATEGORIES = frozenset([
    "ColorLogic",
    "SequenceMemory",
    "PressurePlate",
    "ShadowAlignment",
    "SoundTrigger",
    "MirrorReflection",
    "SymbolDecoding",
    "TimingWindow",
    "SpatialReasoning",
    "ResourceTrade",
    "Environmental",
    "MemoryPalace",
])

VALID_COMPONENTS = frozenset([
    "ColorCycler",
    "SigilDetector",
    "GateLock",
    "SequenceMemory",
    "PressurePlate",
    "PatternMatch",
    "WeightBalance",
    "TimeEcho",
    "ShadowAligner",
    "TimingWindow",
    "SoundTrigger",
    "SoundMemory",
    "MirrorReflector",
    "LaserGrid",
    "SymbolDecoder",
    "RoomRotator",
    "PerspectiveShift",
    "FuelTrade",
    "WaterLevel",
    "WindCurrent",
    "EnvironmentalCombo",
    "MemoryPalace",
])


def load_puzzle_catalog() -> list[dict[str, Any]]:
    """Load and validate the puzzle catalog from JSON file."""
    with CATALOG_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    catalog = data.get("puzzles", [])
    validate_catalog(catalog)
    return catalog


def validate_catalog(catalog: list[dict[str, Any]]) -> list[str]:
    """Validate catalog entries. Returns list of errors (empty = valid)."""
    errors = []
    
    # Schema validation if jsonschema available
    if HAS_JSONSCHEMA:
        with SCHEMA_PATH.open("r", encoding="utf-8") as f:
            schema = json.load(f)
        try:
            assert _jsonschema_mod is not None
            _jsonschema_mod.validate({"puzzles": catalog}, schema)
        except _jsonschema_mod.ValidationError as e:
            errors.append(f"Schema validation: {e.message}")
    
    # Semantic validation
    seen_ids = set()
    for i, puzzle in enumerate(catalog):
        # Required fields
        for field in ("id", "name", "category", "difficulty", "description",
                      "requiredComponents", "prefabDependencies", "variantParams",
                      "unlockCondition", "failureState"):
            if field not in puzzle:
                errors.append(f"Puzzle {i}: missing required field '{field}'")
        
        # ID format
        pid = puzzle.get("id", "")
        if not pid.startswith("puzzle_") or pid in seen_ids:
            errors.append(f"Puzzle {i}: invalid or duplicate id '{pid}'")
        seen_ids.add(pid)
        
        # Category
        cat = puzzle.get("category")
        if cat not in VALID_CATEGORIES:
            errors.append(f"Puzzle {pid}: invalid category '{cat}'")
        
        # Components
        for comp in puzzle.get("requiredComponents", []):
            if comp not in VALID_COMPONENTS:
                errors.append(f"Puzzle {pid}: unknown component '{comp}'")
        
        # Difficulty range
        diff = puzzle.get("difficulty")
        if not isinstance(diff, int) or not 1 <= diff <= 5:
            errors.append(f"Puzzle {pid}: difficulty must be 1-5")
    
    # Minimum 20 puzzles
    if len(catalog) < 20:
        errors.append(f"Catalog has only {len(catalog)} puzzles; minimum is 20")
    
    # All categories represented at least once
    cats_present = {p.get("category") for p in catalog}
    missing = VALID_CATEGORIES - cats_present
    if missing:
        errors.append(f"Missing categories: {', '.join(sorted(missing))}")
    
    return errors


def get_puzzle_by_id(puzzle_id: str) -> dict[str, Any] | None:
    """Look up a puzzle spec by ID."""
    catalog = load_puzzle_catalog()
    for puzzle in catalog:
        if puzzle.get("id") == puzzle_id:
            return puzzle
    return None


__all__ = [
    "load_puzzle_catalog",
    "validate_catalog",
    "get_puzzle_by_id",
    "VALID_CATEGORIES",
    "VALID_COMPONENTS",
]