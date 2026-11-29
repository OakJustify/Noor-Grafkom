"""Timed, input-independent state for the optional Rumah memory board."""

from itertools import permutations
from math import dist
from random import Random

STATION_X = 344
STATION_Y = 438
_ORDERS = tuple(permutations(range(4)))


def near_station(position: tuple[float, float]) -> bool:
    return dist(position, (STATION_X, STATION_Y)) <= 56


class MemoryPuzzle:
    _PREPARE = 0.42
    _LIT = 0.63
    _BEAT = 0.80

    def __init__(self, rng: Random | None = None):
        self._rng = rng if rng is not None else Random()
        self.round_total = self._rng.randint(2, 3)
        self.round_number = 1
        self.sequence: tuple[int, ...] = ()
        self._new_round()

    def _new_round(self) -> None:
        self.sequence = self._rng.choice([order for order in _ORDERS if order != self.sequence])
        self._playback()

    def _playback(self) -> None:
        self.phase = "show"
        self.entered = 0
        self._elapsed = 0.0

    @property
    def highlighted(self) -> int | None:
        if self.phase != "show" or self._elapsed < self._PREPARE:
            return None
        slot, beat = divmod(self._elapsed - self._PREPARE, self._BEAT)
        if slot < len(self.sequence) and beat < self._LIT:
            return self.sequence[int(slot)]
        return None

    def update(self, dt: float) -> None:
        if self.phase == "show":
            self._elapsed += max(0.0, dt)
            if self._elapsed >= self._PREPARE + len(self.sequence) * self._BEAT:
                self.phase = "input"

    def choose(self, index: int) -> None:
        if self.phase != "input" or not 0 <= index < len(self.sequence):
            return
        if index != self.sequence[self.entered]:
            self.phase = "retry"
            return
        self.entered += 1
        if self.entered != len(self.sequence):
            return
        if self.round_number == self.round_total:
            self.phase = "won"
        else:
            self.round_number += 1
            self._new_round()

    def replay(self) -> None:
        if self.phase == "retry":
            self._playback()
