"""Coordinate space and rect helpers (ported from nur_game ui/layout, adapted to v7 screen)."""

from __future__ import annotations

import pygame

import noor.config as C

SCREEN = (C.SCREEN_W, C.SCREEN_H)
MENU_PANEL = pygame.Rect(0, 0, 376, SCREEN[1])
PAUSE_PANEL = pygame.Rect(224, 57, 512, 426)
SETTINGS_PANEL = pygame.Rect(220, 74, 520, 392)


def viewport(size: tuple[int, int]) -> pygame.Rect:
    width, height = size
    scale = min(width / SCREEN[0], height / SCREEN[1])
    w, h = max(1, round(SCREEN[0] * scale)), max(1, round(SCREEN[1] * scale))
    return pygame.Rect((width - w) // 2, (height - h) // 2, w, h)


def canvas_position(pos, size):
    area = viewport(size)
    if not area.collidepoint(pos):
        return None
    return ((pos[0] - area.x) * SCREEN[0] // area.w,
            (pos[1] - area.y) * SCREEN[1] // area.h)


def menu_cards() -> list[pygame.Rect]:
    return [pygame.Rect(42, 140 + i * 65, 288, 56) for i in range(5)]


def pause_rows() -> list[pygame.Rect]:
    return [pygame.Rect(256, 158 + i * 67, 448, 58) for i in range(4)]


def settings_rows() -> list[pygame.Rect]:
    return [pygame.Rect(252, 190 + i * 72, 456, 62) for i in range(3)]


def pause_settings_rows() -> list[pygame.Rect]:
    return [pygame.Rect(256, 158 + i * 67, 448, 58) for i in range(3)]