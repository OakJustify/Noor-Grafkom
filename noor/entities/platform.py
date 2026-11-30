"""Runtime platform entities.

A ``Platform`` is the unified representation used by gameplay, collision and
rendering.  Worldgen data (``zone_definition.Platform``) is converted via
``Platform.from_worldgen``; obstacle platforms are built directly.

Behaviour is driven by interaction hooks so new platform kinds only override
the hooks they need instead of duplicating collision/render code.
"""

from __future__ import annotations

from typing import Iterable

import pygame


class Platform:
    """Base platform: solid, static, one-way capable."""

    def __init__(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        kind: str = "solid",
        is_one_way: bool = True,
        is_reached: bool = True,
        material: str = "stone",
        cracked: bool = False,
        bouncy: bool = False,
        conveyor_speed: float = 0.0,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.w = float(w)
        self.h = float(h)
        self.kind = kind
        self.is_one_way = is_one_way
        self.is_reached = is_reached
        self.material = material
        self.cracked = cracked
        self.bouncy = bouncy
        self.conveyor_speed = conveyor_speed

    # ------------------------------------------------------------------
    # Geometry
    # ------------------------------------------------------------------
    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), int(self.w), int(self.h))

    @property
    def is_solid(self) -> bool:
        return True

    # Backward-compat: existing code unpacks platforms as 4-tuples.
    def __iter__(self) -> Iterable[float]:
        yield self.x
        yield self.y
        yield self.w
        yield self.h

    def __getitem__(self, idx):
        return (self.x, self.y, self.w, self.h)[idx]

    # ------------------------------------------------------------------
    # Interaction hooks (override in subclasses)
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        """Per-frame logic (movement, timers). Default: static."""

    def on_land(self, player) -> None:
        """Called once when the player lands on top."""

    def on_stand(self, player, dt: float) -> None:
        """Called every frame while the player stands on it."""

    def on_leave(self, player) -> None:
        """Called when the player leaves the platform."""

    def on_hit_below(self, player) -> None:
        """Called when the player hits the platform from below."""

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------
    @classmethod
    def from_worldgen(cls, p) -> "Platform":
        layer = str(getattr(p, "layer_type", None) or p.get("type", "ground")).lower()
        kind = "mid" if layer == "mid" else "solid"
        is_reached = bool(getattr(p, "is_reached", None)
                          if getattr(p, "is_reached", None) is not None
                          else p.get("is_reached", True))
        return cls(
            x=p["x"] if hasattr(p, "get") else p.x,
            y=p["y"] if hasattr(p, "get") else p.y,
            w=p["w"] if hasattr(p, "get") else p.width,
            h=p["h"] if hasattr(p, "get") else p.height,
            kind=kind,
            is_reached=is_reached,
            cracked=bool(p.get("cracked", False) if hasattr(p, "get") else getattr(p, "cracked", False)),
            bouncy=bool(p.get("bouncy", False) if hasattr(p, "get") else getattr(p, "bouncy", False)),
            conveyor_speed=float(p.get("conveyor_speed", 0.0) if hasattr(p, "get") else getattr(p, "conveyor_speed", 0.0)),
        )

    def __repr__(self) -> str:
        return f"Platform({self.x:.0f},{self.y:.0f},{self.w:.0f},{self.h:.0f},{self.kind})"

class CrackedPlatform(Platform):
    """Platform that cracks and breaks after being stood on, then respawns."""

    def __init__(self, x, y, w, h, *, crack_time: float = 1.2,
                 respawn_time: float = 3.0, **kw):
        super().__init__(x, y, w, h, **kw)
        self.crack_time = crack_time
        self.respawn_time = respawn_time
        self._timer = crack_time
        self._cracking = False
        self._broken = False
        self._respawn_timer = 0.0

    @property
    def is_solid(self) -> bool:
        return not self._broken

    def on_land(self, player) -> None:
        self._cracking = True
        self._timer = self.crack_time

    def on_stand(self, player, dt: float) -> None:
        if self._cracking:
            self._timer -= dt
            if self._timer <= 0:
                self._broken = True
                self._cracking = False
                self._respawn_timer = self.respawn_time
                if getattr(player, "on_ground", False) and getattr(player, "_standing_on", None) is self:
                    player.on_ground = False

    def on_leave(self, player) -> None:
        if self._cracking:
            self._cracking = False
            self._timer = self.crack_time

    def update(self, dt: float) -> None:
        if self._broken:
            self._respawn_timer -= dt
            if self._respawn_timer <= 0:
                self._broken = False
                self._timer = self.crack_time
                self._cracking = False

    @property
    def crack_progress(self) -> float:
        if self._broken:
            return 1.0
        if not self._cracking:
            return 0.0
        return 1.0 - max(0.0, self._timer) / self.crack_time


class BouncyPlatform(Platform):
    """Platform that launches the player upward on landing."""

    def __init__(self, x, y, w, h, *, bounce_v: float = 900.0, **kw):
        super().__init__(x, y, w, h, **kw)
        self.bounce_v = bounce_v

    def on_land(self, player) -> None:
        player.vy = -self.bounce_v
        player.on_ground = False
        player.jump_buffer = 0.0


class ConveyorPlatform(Platform):
    """Platform that pushes the player horizontally while standing."""

    def __init__(self, x, y, w, h, *, conveyor_speed: float = 60.0, **kw):
        super().__init__(x, y, w, h, **kw)
        self.conveyor_speed = conveyor_speed

    def on_stand(self, player, dt: float) -> None:
        player.x += self.conveyor_speed * dt
