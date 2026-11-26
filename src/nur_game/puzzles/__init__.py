"""Puzzle Framework — F4: Puzzle Component Framework & 20+ Implementations (freebuff).

This package provides:
- `base`: PuzzleComponent base class, events, parameter helpers
- `manager`: PuzzleManager for registry, generation, save/load
- `registry`: COMPONENT_CLASSES mapping, create_component factory
- `components`: 22 concrete puzzle component implementations
- `specs`: Puzzle catalog JSON + schema (O3 - opencode delivers)

Component Categories (matching puzzle_catalog.json):
  ColorLogic:        ColorCycler, SigilDetector
  SequenceMemory:    SequenceMemory, PatternMatch
  PressurePlate:     PressurePlate
  ShadowAlignment:   ShadowAligner
  SoundTrigger:      SoundTrigger, SoundMemory
  MirrorReflection:  MirrorReflector
  SymbolDecoding:    SymbolDecoder
  TimingWindow:      TimingWindow
  SpatialReasoning:  RoomRotator, PerspectiveShift, LaserGrid
  ResourceTrade:     FuelTrade, WeightBalance
  Environmental:     WaterLevel, WindCurrent, EnvironmentalCombo
  MemoryPalace:      MemoryPalace, TimeEcho
"""

from __future__ import annotations

from .base import PuzzleComponent, PuzzleEvent, _float, _int, _params

# Re-export components for convenience
from .components import (
    ColorCycler,
    EnvironmentalCombo,
    FuelTrade,
    GateLock,
    LaserGrid,
    MemoryPalace,
    MirrorReflector,
    PatternMatch,
    PerspectiveShift,
    PressurePlate,
    RoomRotator,
    SequenceMemory,
    ShadowAligner,
    SigilDetector,
    SoundMemory,
    SoundTrigger,
    SymbolDecoder,
    TimeEcho,
    TimingWindow,
    WaterLevel,
    WeightBalance,
    WindCurrent,
)
from .manager import GeneratedPuzzle, PuzzleManager
from .registry import COMPONENT_CLASSES, create_component
from .specs import load_puzzle_catalog

__all__ = [
    # Registry
    "COMPONENT_CLASSES",
    "ColorCycler",
    "EnvironmentalCombo",
    "FuelTrade",
    # Components
    "GateLock",
    "GeneratedPuzzle",
    "LaserGrid",
    "MemoryPalace",
    "MirrorReflector",
    "PatternMatch",
    "PerspectiveShift",
    "PressurePlate",
    # Base
    "PuzzleComponent",
    "PuzzleEvent",
    # Manager
    "PuzzleManager",
    "RoomRotator",
    "SequenceMemory",
    "ShadowAligner",
    "SigilDetector",
    "SoundMemory",
    "SoundTrigger",
    "SymbolDecoder",
    "TimeEcho",
    "TimingWindow",
    "WaterLevel",
    "WeightBalance",
    "WindCurrent",
    "_float",
    "_int",
    "_params",
    "create_component",
    "load_puzzle_catalog",
]