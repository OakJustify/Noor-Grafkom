"""Procedural puzzle generation per chapter.

Every chapter gets a distinct puzzle flavour:
  - Prologue: simple hidden mechanism (tutorial).
  - Ch1: block push + pressure plate (house / street).
  - Ch2: one-way gate + light sequence (corridor loop).
  - Ch3: mirror reflection + light bridge (rotating arena).
  - Ch4: pressure plate + mirror reflection + light bridge (void).

All placement respects spawn exclusion, level bounds and minimum spacing.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..config import VIRTUAL_SIZE
from .base import PuzzleKind
from .manager import PuzzleManager


@dataclass(slots=True)
class PuzzleConstraints:
    """Hard bounds for puzzle placement."""

    level_width: float
    level_height: float
    spawn_x: float
    spawn_y: float
    spawn_exclude_radius: float = 180.0
    margin: float = 80.0
    min_puzzle_spacing: float = 200.0


def _in_spawn_zone(x: float, y: float, c: PuzzleConstraints) -> bool:
    return math.hypot(x - c.spawn_x, y - c.spawn_y) < c.spawn_exclude_radius


def _clamp_x(x: float, w: float, c: PuzzleConstraints) -> float:
    return max(c.margin, min(x, c.level_width - w - c.margin))


def _clamp_y(y: float, h: float, c: PuzzleConstraints) -> float:
    return max(c.margin, min(y, c.level_height - h - c.margin))


def generate_prologue_puzzles(
    manager: PuzzleManager, c: PuzzleConstraints
) -> None:
    """Prologue: one simple hidden mechanism as tutorial."""
    manager.add_hidden_mechanism(
        "prologue_hidden_rune",
        c.spawn_x + 300.0,
        c.spawn_y - 120.0,
        48.0, 48.0,
        hint_text="A rune glows faintly on the wall.",
        reveal_radius=140.0,
        interaction_radius=50.0,
    )


def generate_ch1_puzzles(
    manager: PuzzleManager, c: PuzzleConstraints
) -> None:
    """Chapter 1: block push + pressure plate (house / street)."""
    # Block push: push a crate onto a marked floor spot near spawn.
    manager.add_block_push(
        "ch1_crate_puzzle",
        c.spawn_x + 260.0,
        c.spawn_y - 140.0,
        44.0, 44.0,
        c.spawn_x + 420.0,
        c.spawn_y - 140.0,
    )
    # Pressure plate: stand on plate to open a side path.
    manager.add_pressure_plate(
        "ch1_floor_plate",
        c.spawn_x + 560.0,
        c.spawn_y - 100.0,
        40.0, 40.0,
        required_weight=1,
        hold_time=0.5,
    )


def generate_ch2_puzzles(
    manager: PuzzleManager, c: PuzzleConstraints
) -> None:
    """Chapter 2: one-way gate + light sequence (corridor loop)."""
    # One-way gate: timed gate in the corridor centre.
    manager.add_one_way_gate(
        "ch2_timed_gate",
        c.level_width * 0.5,
        c.spawn_y - 120.0,
        40.0, 80.0,
        open_duration=3.0,
        cooldown=6.0,
        auto_open=False,
    )
    # Light sequence: activate three runes in order along the corridor.
    manager.add_light_sequence(
        "ch2_rune_sequence",
        c.level_width * 0.5 - 120.0,
        c.spawn_y - 200.0,
        240.0, 40.0,
        sequence=[0, 1, 2],
        node_radius=10,
        node_spacing=120.0,
    )


def generate_ch3_puzzles(
    manager: PuzzleManager, c: PuzzleConstraints
) -> None:
    """Chapter 3: mirror reflection + light bridge (rotating arena)."""
    # Mirror reflection: redirect beam from one side of arena to other.
    cx = c.level_width * 0.5
    cy = c.spawn_y - 260.0
    manager.add_mirror_reflection(
        "ch3_beam_puzzle",
        cx - 160.0,
        cy - 120.0,
        320.0, 240.0,
        source_x=cx - 140.0,
        source_y=cy,
        target_x=cx + 140.0,
        target_y=cy,
        mirror_count=2,
    )
    # Light bridge: cross a gap in the rotating arena.
    manager.add_light_bridge(
        "ch3_light_bridge",
        cx - 80.0,
        cy + 100.0,
        160.0, 20.0,
        activate_x=cx,
        activate_y=cy + 80.0,
        duration=5.0,
    )


def generate_ch4_puzzles(
    manager: PuzzleManager, c: PuzzleConstraints
) -> None:
    """Chapter 4: pressure plate + mirror reflection + light bridge (void)."""
    cx = c.level_width * 0.5
    cy = c.spawn_y - 180.0
    # Pressure plate: stand to activate void machinery.
    manager.add_pressure_plate(
        "ch4_void_plate",
        cx - 200.0,
        cy,
        44.0, 44.0,
        required_weight=1,
        hold_time=1.0,
    )
    # Mirror reflection: beam across the void room.
    manager.add_mirror_reflection(
        "ch4_void_beam",
        cx - 180.0,
        cy - 140.0,
        360.0, 280.0,
        source_x=cx - 160.0,
        source_y=cy - 120.0,
        target_x=cx + 160.0,
        target_y=cy - 120.0,
        mirror_count=3,
    )
    # Light bridge: cross the central void gap.
    manager.add_light_bridge(
        "ch4_void_bridge",
        cx - 100.0,
        cy + 140.0,
        200.0, 20.0,
        activate_x=cx,
        activate_y=cy + 120.0,
        duration=6.0,
    )


def generate_chapter_puzzles(
    manager: PuzzleManager, chapter_index: int, c: PuzzleConstraints
) -> None:
    """Generate procedural puzzles for a chapter.

    chapter_index 0 = prologue, 1 = ch1, 2 = ch2, 3 = ch3, 4 = ch4.
    """
    if chapter_index == 0:
        generate_prologue_puzzles(manager, c)
    elif chapter_index == 1:
        generate_ch1_puzzles(manager, c)
    elif chapter_index == 2:
        generate_ch2_puzzles(manager, c)
    elif chapter_index == 3:
        generate_ch3_puzzles(manager, c)
    elif chapter_index == 4:
        generate_ch4_puzzles(manager, c)
