"""One coordinate space for drawing, letterboxing and pointer hit tests."""

from __future__ import annotations

import pygame

from ... import config


SCREEN = config.SIZE
MENU_PANEL = pygame.Rect(0, 0, 376, SCREEN[1])
PREVIEW_INDEX = 5
SETTINGS_PANEL = pygame.Rect(220, 74, 520, 392)
PAUSE_PANEL = pygame.Rect(224, 57, 512, 426)
JOURNAL_PANEL = pygame.Rect(30, 18, 900, 504)
MEMORY_PANEL = pygame.Rect(118, 52, 724, 436)
MEMORY_REPLAY = 4
MEMORY_LEAVE = 5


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


# Main menu: reading order is top to bottom inside the slate column.
def menu_cards() -> list[pygame.Rect]:
    return [pygame.Rect(42, 140 + i * 65, 288, 56) for i in range(PREVIEW_INDEX)]


def preview_button() -> pygame.Rect:
    return pygame.Rect(714, 455, 207, 56)


def motion_button() -> pygame.Rect:
    return pygame.Rect(805, 481, 139, 48)


# Difficulty: side by side so the three choices can be compared.
def difficulty_cards() -> list[pygame.Rect]:
    return [pygame.Rect(100 + i * 262, 151, 236, 290) for i in range(3)]


def settings_rows() -> list[pygame.Rect]:
    return [pygame.Rect(252, 190 + i * 72, 456, 62) for i in range(3)]


def pause_rows() -> list[pygame.Rect]:
    return [pygame.Rect(256, 158 + i * 67, 448, 58) for i in range(4)]


def pause_settings_rows() -> list[pygame.Rect]:
    return [pygame.Rect(256, 158 + i * 67, 448, 58) for i in range(3)]


def journal_buttons() -> list[pygame.Rect]:
    return [pygame.Rect(x, 458, 148, 48) for x in (58, 216, 754)]


def memory_buttons() -> list[pygame.Rect]:
    return [pygame.Rect(502 + col * 143, 124 + row * 143, 128, 128)
            for row in range(2) for col in range(2)] + [
                pygame.Rect(150, 320, 292, 50), pygame.Rect(150, 382, 292, 50),
            ]


def menu_rects(state: str) -> list[pygame.Rect]:
    if state == "menu":
        return [*menu_cards(), preview_button()]
    if state == "playing":
        return [motion_button()]
    if state == "difficulty":
        return difficulty_cards()
    if state == "settings":
        return settings_rows()
    if state == "paused":
        return pause_rows()
    if state == "pause_settings":
        return pause_settings_rows()
    if state == "journal":
        return journal_buttons()
    if state == "memory":
        return memory_buttons()
    return []
