"""Island artwork and interface behavior exercised through the live game."""

import pygame

from nur_game import config
from nur_game.game.ui import layout
from nur_game.geometry import Rect


def key(game, value, mod=0):
    game.event(pygame.event.Event(pygame.KEYDOWN, key=value, mod=mod))


def click(game, pos):
    for event_type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        game.event(pygame.event.Event(event_type, pos=pos, button=1))


def test_non_widescreen_window_maps_clicks_to_the_atlas_menu(game, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SAVE_PATH", tmp_path / "absent.json")
    game.state = "menu"
    game.display = pygame.display.set_mode((640, 480), pygame.RESIZABLE)
    # A 960 x 540 frame is fitted to 640 x 360 and centered vertically.
    x, y = layout.menu_cards()[0].center
    click(game, (int(x * 640 / 960), 60 + int(y * 360 / 540)))
    assert game.state == "difficulty"
    key(game, pygame.K_ESCAPE)
    click(game, (500, 40))
    assert game.state == "menu"


def test_tab_skips_empty_checkpoint_and_shift_tab_returns(game, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SAVE_PATH", tmp_path / "absent.json")
    game.state = "menu"
    game.menu_index = 0
    key(game, pygame.K_TAB)
    assert game.menu_index == 2
    key(game, pygame.K_TAB, pygame.KMOD_SHIFT)
    assert game.menu_index == 0
    key(game, pygame.K_c)
    assert game.state == "menu" and "Belum ada" in game.notice


def test_dragging_off_a_menu_control_cancels_activation(game):
    game.state = "menu"
    start = layout.menu_cards()[0].center
    game.event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=start, button=1))
    assert game.state == "menu"
    game.event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(0, 0), button=1))
    assert game.state == "menu"
    click(game, start)
    assert game.state == "difficulty"


def test_atlas_page_controls_and_empty_state(game):
    game.state = "playing"
    game.journal.clear()
    key(game, pygame.K_j)
    assert game.state == "journal" and game.journal_page == 0
    prev, following, back = layout.journal_buttons()
    click(game, following.center)
    assert game.journal_page == 0
    click(game, back.center)
    assert game.state == "playing"

    game.journal.update({"sumbu:0": "Tanda pertama", "memory:key": "Kunci", "memory:letter": "Surat"})
    key(game, pygame.K_j)
    assert game.journal_page == 1
    click(game, prev.center)
    assert game.journal_page == 0
    click(game, following.center)
    assert game.journal_page == 1
    key(game, pygame.K_ESCAPE)
    assert game.state == "playing"


def test_live_sky_uses_cairo_asset_and_ledge_respects_collision(game):
    pack = config.ROOT / "cairo/assets/floating_islands"
    sky = pygame.image.load(str(pack / "background/dreamlike_sky.png"))
    assert pygame.image.tobytes(game.art.sky, "RGB") == pygame.image.tobytes(sky, "RGB")
    rect = Rect(90, 70, 160, 18)
    canvas = pygame.Surface((320, 240), pygame.SRCALPHA)
    ledge = pygame.Rect(rect.x, rect.y, rect.w, rect.h)
    assert game.art.draw_island_terrain(canvas, rect, ledge.x)
    assert all(canvas.get_at((x, ledge.y - 1)).a == 0 for x in range(ledge.x, ledge.right))
    assert all(canvas.get_at((x, ledge.y)).a == 255 for x in range(ledge.x, ledge.right))
    assert canvas.get_at((ledge.x - 1, ledge.y)).a == canvas.get_at((ledge.right, ledge.y)).a == 0
    assert canvas.get_at((ledge.centerx, ledge.bottom + 6)).a > 0
