"""Base obstacle class and shared datatypes used by all obstacle types."""

from __future__ import annotations

import copy
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto

import pygame


class ObstacleKind(Enum):
    """High-level category, determines default collision and draw behaviour."""

    BLOCK = auto()      # Solid terrain the player cannot pass through.
    PLATFORM = auto()   # Walkable surface, may move or be one-way.
    TRAP = auto()       # Damages or kills on contact (spikes, pit, blade).
    ENEMY = auto()      # Active actor that patrols or chases the player.


class ObstacleState(Enum):
    """Lifecycle state of an obstacle instance."""

    IDLE = auto()       # Waiting / dormant.
    ACTIVE = auto()     # Currently threatening or solid.
    COOLDOWN = auto()   # Recharging after activation (traps).
    DEAD = auto()       # Destroyed / spent, no longer collides.


@dataclass(slots=True)
class Obstacle:
    """Base obstacle. Every subclass carries a pygame.Rect for collision."""

    kind: ObstacleKind
    rect: pygame.Rect
    state: ObstacleState = ObstacleState.IDLE
    damage: int = 0            # Damage dealt to player on contact.
    knockback: tuple[float, float] = (0.0, 0.0)
    active_timer: float = 0.0  # Seconds remaining in current state.
    cooldown: float = 0.0      # Seconds before it can activate again.
    on_trigger: Callable[[Obstacle], None] | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        """Advance timers and state machine. Override in subclasses."""
        if self.state == ObstacleState.COOLDOWN and self.cooldown > 0.0:
            self.active_timer -= dt
            if self.active_timer <= 0.0:
                self.state = ObstacleState.IDLE
                self.active_timer = 0.0

    def activate(self) -> None:
        """Move obstacle into ACTIVE state. Subclasses may extend."""
        self.state = ObstacleState.ACTIVE
        self.active_timer = 0.0
        if self.on_trigger:
            self.on_trigger(self)

    def deactivate(self) -> None:
        """Return to IDLE."""
        self.state = ObstacleState.IDLE

    def enter_cooldown(self, seconds: float) -> None:
        self.state = ObstacleState.COOLDOWN
        self.active_timer = seconds

    # ------------------------------------------------------------------
    # Collision helpers
    # ------------------------------------------------------------------
    def collides_with(self, other: pygame.Rect) -> bool:
        return self.rect.colliderect(other)

    def inflate(self, dx: float, dy: float) -> Obstacle:
        """Return a copy with rect padded by dx/dy (useful for forgiving hitboxes)."""
        new = copy.copy(self)
        new.rect = self.rect.inflate(dx, dy)
        return new

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0,
             camera_y: float = 0.0) -> None:
        """Draw the obstacle. Subclasses must implement."""
        raise NotImplementedError

    def screen_rect(self, camera_x: float = 0.0,
                    camera_y: float = 0.0) -> pygame.Rect:
        """Rect adjusted for camera offset."""
        r = self.rect.copy()
        r.x -= int(camera_x)
        r.y -= int(camera_y)
        return r
