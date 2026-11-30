"""Font loading for the Noor UI (ported from nur_game baseline_game)."""

from pathlib import Path

import pygame

import noor.config as C

FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"
_FONT_CACHE: dict = {}


def load_font(size: int, title: bool = False) -> pygame.font.Font:
    name = "Alegreya[wght].ttf" if title else "Carlito-Regular.ttf"
    path = FONT_DIR / name
    key = (size, title)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    font = pygame.font.Font(str(path) if path.exists() else None, size)
    _FONT_CACHE[key] = font
    return font