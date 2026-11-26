"""Base puzzle class and shared datatypes used by all puzzle types."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

import pygame

from ..config import VIRTUAL_SIZE


class PuzzleKind(Enum):
    """High-level category of puzzle mechanic."""

    BLOCK_PUSH = auto()      # Sokoban-style: push blocks onto targets.
    PRESSURE_PLATE = auto()  # Weight on plate activates mechanism.
    LIGHT_SEQUENCE = auto()  # Activate lights in correct order.
    MIRROR_REFLECTION = auto()  # Redirect light beam via mirrors.
    HIDDEN_MECHANISM = auto()   # Find and activate hidden mechanism.
    ONE_WAY_GATE = auto()       # Conditional passage / timed gate.
    LIGHT_BRIDGE = auto()       # Light forms temporary bridge.


class PuzzleState(Enum):
    """Lifecycle state of a puzzle instance."""

    INACTIVE = auto()   # Not yet discovered / waiting.
    ACTIVE = auto()     # Player is engaging with the puzzle.
    SOLVED = auto()     # Puzzle completed, effect applied.
    FAILED = auto()     # Puzzle failed (reset or penalty).
    LOCKED = auto()     # Prerequisite not yet met.


@dataclass(slots=True)
class Puzzle:
    """Base puzzle. Carries an optional pygame.Rect for spatial checks."""

    kind: PuzzleKind
    key: str                    # Unique identifier within a level.
    state: PuzzleState = PuzzleState.INACTIVE
    rect: pygame.Rect | None = None  # Spatial bounds for proximity checks.
    on_solve: Callable[[Puzzle], None] | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def activate(self) -> None:
        """Move puzzle into ACTIVE state."""
        self.state = PuzzleState.ACTIVE

    def solve(self) -> None:
        """Mark puzzle as solved and fire callback."""
        self.state = PuzzleState.SOLVED
        if self.on_solve:
            self.on_solve(self)

    def fail(self) -> None:
        """Mark puzzle as failed."""
        self.state = PuzzleState.FAILED

    def lock(self) -> None:
        """Mark puzzle as locked."""
        self.state = PuzzleState.LOCKED

    def unlock(self) -> None:
        """Return puzzle to INACTIVE (discoverable)."""
        self.state = PuzzleState.INACTIVE

    def reset(self) -> None:
        """Reset puzzle to initial state."""
        self.state = PuzzleState.INACTIVE

    # ------------------------------------------------------------------
    # Spatial helpers
    # ------------------------------------------------------------------
    def collides_with(self, other: pygame.Rect) -> bool:
        if self.rect is None:
            return False
        return self.rect.colliderect(other)

    def screen_rect(self, camera_x: float = 0.0) -> pygame.Rect | None:
        if self.rect is None:
            return None
        r = self.rect.copy()
        r.x -= int(camera_x)
        return r

    # ------------------------------------------------------------------
    # Rendering stub (subclasses implement)
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0) -> None:
        """Draw the puzzle visual. Subclasses must implement."""
        raise NotImplementedError
