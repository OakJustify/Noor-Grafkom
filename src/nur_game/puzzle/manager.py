"""PuzzleManager: owns all puzzles, updates them, handles pygame collision."""

from __future__ import annotations

from typing import Optional

import pygame

from .base import Puzzle, PuzzleKind, PuzzleState
from .block_push import BlockPushPuzzle
from .hidden_mechanism import HiddenMechanismPuzzle
from .light_bridge import LightBridgePuzzle
from .light_sequence import LightSequencePuzzle
from .mirror_reflection import MirrorReflectionPuzzle
from .one_way_gate import OneWayGatePuzzle
from .pressure_plate import PressurePlatePuzzle


class PuzzleManager:
    """Central registry. Call update() each frame, draw() after world render."""

    def __init__(self) -> None:
        self.puzzles: list[Puzzle] = []
        self._player_rect: pygame.Rect | None = None

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------
    def add(self, puzzle: Puzzle) -> None:
        self.puzzles.append(puzzle)

    def add_block_push(
        self, key: str, x: float, y: float, w: float, h: float,
        target_x: float, target_y: float, **kwargs
    ) -> BlockPushPuzzle:
        puzzle = BlockPushPuzzle(key, x, y, w, h, target_x, target_y, **kwargs)
        self.add(puzzle)
        return puzzle

    def add_pressure_plate(
        self, key: str, x: float, y: float, w: float, h: float,
        required_weight: int = 1, **kwargs
    ) -> PressurePlatePuzzle:
        puzzle = PressurePlatePuzzle(key, x, y, w, h, required_weight, **kwargs)
        self.add(puzzle)
        return puzzle

    def add_light_sequence(
        self, key: str, x: float, y: float, w: float, h: float,
        sequence: list[int], **kwargs
    ) -> LightSequencePuzzle:
        puzzle = LightSequencePuzzle(key, x, y, w, h, sequence, **kwargs)
        self.add(puzzle)
        return puzzle

    def add_mirror_reflection(
        self, key: str, x: float, y: float, w: float, h: float,
        source_x: float, source_y: float, target_x: float, target_y: float,
        **kwargs
    ) -> MirrorReflectionPuzzle:
        puzzle = MirrorReflectionPuzzle(
            key, x, y, w, h, source_x, source_y, target_x, target_y, **kwargs
        )
        self.add(puzzle)
        return puzzle

    def add_hidden_mechanism(
        self, key: str, x: float, y: float, w: float, h: float,
        hint_text: str = "", **kwargs
    ) -> HiddenMechanismPuzzle:
        puzzle = HiddenMechanismPuzzle(key, x, y, w, h, hint_text, **kwargs)
        self.add(puzzle)
        return puzzle

    def add_one_way_gate(
        self, key: str, x: float, y: float, w: float, h: float,
        open_duration: float = 3.0, cooldown: float = 5.0, **kwargs
    ) -> OneWayGatePuzzle:
        puzzle = OneWayGatePuzzle(key, x, y, w, h, open_duration, cooldown, **kwargs)
        self.add(puzzle)
        return puzzle

    def add_light_bridge(
        self, key: str, x: float, y: float, w: float, h: float,
        activate_x: float, activate_y: float, duration: float = 5.0, **kwargs
    ) -> LightBridgePuzzle:
        puzzle = LightBridgePuzzle(
            key, x, y, w, h, activate_x, activate_y, duration, **kwargs
        )
        self.add(puzzle)
        return puzzle

    def clear(self) -> None:
        self.puzzles.clear()

    # ------------------------------------------------------------------
    # Update / draw
    # ------------------------------------------------------------------
    def update(
        self, dt: float, player_pos: tuple[float, float] | None = None
    ) -> None:
        self._player_rect = None
        if player_pos is not None:
            self._player_rect = pygame.Rect(
                player_pos[0] - 16, player_pos[1] - 16, 32, 32
            )
        for puzzle in self.puzzles:
            if puzzle.state == PuzzleState.SOLVED:
                continue
            puzzle.update(dt, self._player_rect)

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0) -> None:
        for puzzle in self.puzzles:
            if puzzle.state == PuzzleState.SOLVED:
                continue
            puzzle.draw(surface, camera_x)

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------
    def get_unsolved(self) -> list[Puzzle]:
        """Return puzzles not yet solved."""
        return [p for p in self.puzzles if p.state != PuzzleState.SOLVED]

    def get_solved(self) -> list[Puzzle]:
        """Return solved puzzles."""
        return [p for p in self.puzzles if p.state == PuzzleState.SOLVED]

    def all_solved(self) -> bool:
        """True if every puzzle is solved."""
        return all(p.state == PuzzleState.SOLVED for p in self.puzzles)

    def colliding_with_player(self) -> list[Puzzle]:
        """Return puzzles currently overlapping the player rect."""
        if self._player_rect is None:
            return []
        return [p for p in self.puzzles if p.collides_with(self._player_rect)]
