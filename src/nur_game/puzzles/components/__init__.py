"""F4 Puzzle Components — 22 concrete implementations.

Each component is a small, data-driven class; variantParams from the catalog
are read with camelCase keys and mirrored as snake_case attributes.

Components by category:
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

from .components import (
    GateLock,
    ColorCycler,
    SigilDetector,
    SequenceMemory,
    PressurePlate,
    PatternMatch,
    WeightBalance,
    TimeEcho,
    ShadowAligner,
    TimingWindow,
    SoundTrigger,
    SoundMemory,
    MirrorReflector,
    LaserGrid,
    SymbolDecoder,
    RoomRotator,
    PerspectiveShift,
    FuelTrade,
    WaterLevel,
    WindCurrent,
    EnvironmentalCombo,
    MemoryPalace,
)

__all__ = [
    "GateLock",
    "ColorCycler",
    "SigilDetector",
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
]