"""Screen geometry shared by the menu renderer and mouse hit-testing.

Keeping every rectangle in one place means a button can never be drawn in a
different spot than the place the player has to click.
"""

from __future__ import annotations

import pygame

SCREEN = (960, 540)

# Main menu: a vertical stack of paper cards on the right.
MENU_X, MENU_Y = 560, 112
MENU_WIDTH, MENU_HEIGHT, MENU_GAP = 340, 58, 8

# Difficulty: three wide cards side by side.
DIFF_WIDTH, DIFF_HEIGHT, DIFF_GAP = 236, 316, 26
DIFF_X = (SCREEN[0] - (3 * DIFF_WIDTH + 2 * DIFF_GAP)) // 2
DIFF_Y = 154

SETTINGS_PANEL = pygame.Rect(200, 100, 560, 300)
PAUSE_PANEL = pygame.Rect(230, 70, 500, 410)


def menu_cards() -> list[pygame.Rect]:
    return [pygame.Rect(MENU_X, MENU_Y + i * (MENU_HEIGHT + MENU_GAP),
                        MENU_WIDTH, MENU_HEIGHT) for i in range(5)]


def difficulty_cards() -> list[pygame.Rect]:
    return [pygame.Rect(DIFF_X + i * (DIFF_WIDTH + DIFF_GAP), DIFF_Y,
                        DIFF_WIDTH, DIFF_HEIGHT) for i in range(3)]


def settings_rows() -> list[pygame.Rect]:
    return [pygame.Rect(230, 206, 500, 64), pygame.Rect(230, 278, 500, 64)]


def pause_rows() -> list[pygame.Rect]:
    return [pygame.Rect(262, 198 + i * 56, 436, 46) for i in range(4)]


def pause_settings_rows() -> list[pygame.Rect]:
    return [pygame.Rect(262, 198, 436, 52), pygame.Rect(262, 264, 436, 52)]


def menu_rects(state: str) -> list[pygame.Rect]:
    """Return the clickable rows for the current menu-like state."""
    if state == "menu":
        return menu_cards()
    if state == "difficulty":
        return difficulty_cards()
    if state == "settings":
        return settings_rows()
    if state == "paused":
        return pause_rows()
    if state == "pause_settings":
        return pause_settings_rows()
    return []
