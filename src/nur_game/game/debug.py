"""Debug destinations and keyboard selection for the live campaign."""

from collections.abc import Callable
from dataclasses import dataclass

import pygame

from ..continuum import REGIONS
from ..memory_puzzle import STATION_X


@dataclass(frozen=True)
class PuzzleWaypoint:
    id: str
    name: str
    position: tuple[float, float]


def _build_waypoints() -> tuple[PuzzleWaypoint, ...]:
    waypoints = [PuzzleWaypoint("region-01", "RUMAH · Papan Ingatan", (STATION_X, 430))]
    for region in REGIONS:
        plate = region.source.level.plate
        if region.plan:
            node = region.plan.nodes[region.plan.order[0]]
            position = (node.x, node.y)
        elif plate is not None:  # Dapur uses a pressure plate instead of a quest plan.
            position = (region.start + plate.x - 48, 430)
        else:
            continue
        waypoints.append(PuzzleWaypoint(f"region-{region.index + 1:02d}", region.source.name, position))
    return tuple(waypoints)


PUZZLE_WAYPOINTS: tuple[PuzzleWaypoint, ...] = _build_waypoints()


class DebugMode:
    def __init__(self, waypoints: tuple[PuzzleWaypoint, ...] = PUZZLE_WAYPOINTS) -> None:
        self.waypoints = waypoints
        self.is_open = False
        self.index = 0
        self.error: str | None = None

    @property
    def selected(self) -> PuzzleWaypoint | None:
        return self.waypoints[self.index] if self.waypoints else None

    def handle_key(self, key: int, teleport: Callable[[PuzzleWaypoint], bool]) -> bool:
        """Handle a panel key; the controller gates gameplay while the panel is open."""
        if key == pygame.K_F1 or (self.is_open and key == pygame.K_ESCAPE):
            self.is_open = not self.is_open
            self.error = None
            return True
        if not self.is_open:
            return False
        if key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            if self.waypoints:
                delta = -1 if key == pygame.K_PAGEUP else 1
                self.index = (self.index + delta) % len(self.waypoints)
                self.error = None
            return True
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            waypoint = self.selected
            if waypoint is not None:
                if teleport(waypoint):
                    self.is_open = False
                    self.error = None
                else:
                    self.error = "Tidak bisa berpindah dengan aman. Pilih tujuan lain."
            return True
        return False
