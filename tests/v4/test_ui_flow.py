"""Mouse and keyboard flow for the island menus."""

import pygame

from nur_game import config
from nur_game.game.ui import layout


def click(game, rect):
    for event_type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        game.event(pygame.event.Event(event_type, {'button': 1, 'pos': rect.center}))


def test_click_start_opens_difficulty_then_starts_at_region_one(game, tmp_path, monkeypatch):
    monkeypatch.setattr(config, 'SAVE_PATH', tmp_path / 'missing.json')
    game.state = 'menu'
    game.menu_index = 0
    click(game, layout.menu_cards()[0])
    assert game.state == 'difficulty'
    click(game, layout.difficulty_cards()[2])
    assert game.state == 'playing' and game.room == 0
    assert game.difficulty == 'hard'
    assert game.lantern.difficulty_multiplier == 1.4
    assert game.stamina.drain_scale == 1.4


def test_pause_rows_and_pause_settings_are_clickable_and_escape_resumes(game):
    game.state = 'playing'
    game.event(pygame.event.Event(pygame.KEYDOWN, {'key': pygame.K_ESCAPE}))
    assert game.state == 'paused'
    click(game, layout.pause_rows()[1])
    assert game.state == 'pause_settings'
    click(game, layout.pause_settings_rows()[2])
    assert game.state == 'paused'
    click(game, layout.pause_rows()[0])
    assert game.state == 'playing'


def test_settings_row_toggles_mute(game):
    game.state = 'settings'
    game.menu_index = 0
    before = game.muted
    click(game, layout.settings_rows()[0])
    assert game.muted is not before
    assert game.state == 'settings'
