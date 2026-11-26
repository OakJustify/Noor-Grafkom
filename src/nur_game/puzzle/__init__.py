"""Puzzle package: logic puzzles integrated with obstacle system.

Replaces the old proximity-trigger puzzle system with modular puzzle types:
block push, pressure plate, light sequence, mirror reflection, hidden mechanism,
one-way gate, and light bridge. Inspired by Hollow Knight, Silksong, and Limbo.
"""

from __future__ import annotations

from .base import Puzzle, PuzzleKind, PuzzleState
from .block_push import BlockPushPuzzle
from .hidden_mechanism import HiddenMechanismPuzzle
from .light_bridge import LightBridgePuzzle
from .light_sequence import LightSequencePuzzle
from .manager import PuzzleManager
from .mirror_reflection import MirrorReflectionPuzzle
from .one_way_gate import OneWayGatePuzzle
from .pressure_plate import PressurePlatePuzzle
from .procgen import (
    PuzzleConstraints,
    generate_ch1_puzzles,
    generate_ch2_puzzles,
    generate_ch3_puzzles,
    generate_ch4_puzzles,
    generate_chapter_puzzles,
    generate_prologue_puzzles,
)

__all__ = [
    "BlockPushPuzzle",
    "HiddenMechanismPuzzle",
    "LightBridgePuzzle",
    "LightSequencePuzzle",
    "MirrorReflectionPuzzle",
    "OneWayGatePuzzle",
    "PressurePlatePuzzle",
    "Puzzle",
    "PuzzleConstraints",
    "PuzzleKind",
    "PuzzleManager",
    "PuzzleState",
    "generate_ch1_puzzles",
    "generate_ch2_puzzles",
    "generate_ch3_puzzles",
    "generate_ch4_puzzles",
    "generate_chapter_puzzles",
    "generate_prologue_puzzles",
]
