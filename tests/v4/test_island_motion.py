"""Real scene pixels and mouse/keyboard behavior for the live island atlas."""

import pygame

from nur_game.art import islands
from nur_game.game.ui import layout
from nur_game.physics import NurInput


def click(game, rect):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        game.event(pygame.event.Event(kind, pos=rect.center, button=1))


def key(game, value):
    game.event(pygame.event.Event(pygame.KEYDOWN, key=value, mod=0))


def pixels(surface):
    return pygame.image.tobytes(surface, "RGBA")


def test_tree_root_stays_connected_to_rock_when_it_sways(game):
    neutral = islands.islet_sprite(0, 0, 1)
    bent = islands.islet_sprite(0, 4, 1)
    assert neutral is not None and bent is not None
    # The rotated crown changes, but the root still reaches the lip.
    assert pixels(neutral) != pixels(bent)
    for sprite in (neutral, bent):
        assert all(sprite.get_at((59, y)).a >= 200 for y in range(62, 69))
        assert sprite.get_width() <= 120 and sprite.get_height() <= 120


def test_live_background_moves_but_off_is_frame_stable(game):
    a = pygame.Surface((960, 540))
    b = a.copy()
    game.art.draw_background(a, 350, 0, 0, drift_time=0.0)
    game.art.draw_background(b, 350, 0, 2, drift_time=2.0)
    assert pixels(a) != pixels(b)
    game.art.draw_background(a, 350, 0, 0, drift_time=None)
    game.art.draw_background(b, 350, 0, 2, drift_time=None)
    assert pixels(a) == pixels(b)


def test_title_gallery_can_cycle_by_click_and_keyboard(game):
    game.state = "menu"
    game.ambient_motion = False
    before = pixels(game.draw())
    click(game, layout.preview_button())
    assert game.state == "menu" and game.preview_index == 1
    assert pixels(game.draw()) != before
    assert game.menu_index == len(layout.menu_rects("menu")) - 1
    key(game, pygame.K_RETURN)
    assert game.preview_index == 2


def test_motion_controls_and_pause_leave_colliders_untouched(game):
    game.state = "menu"
    game.ambient_motion = False
    game.update(0.1)
    assert game.motion_time is None and game.ambient_time == 0
    click(game, layout.menu_cards()[3])
    assert game.state == "settings"
    click(game, layout.settings_rows()[1])
    assert game.ambient_motion
    click(game, layout.settings_rows()[2])
    assert game.state == "menu"
    game.update(0.1)
    assert game.motion_time > 0

    game.start(0)
    space = game.world.space
    before = set(space.shapes)
    click(game, layout.motion_button())
    assert game.motion_time is None
    key(game, pygame.K_v)
    game.update(0.1, NurInput())
    now = game.motion_time
    key(game, pygame.K_ESCAPE)
    game.update(0.1)
    assert game.motion_time == now
    click(game, layout.pause_rows()[1])
    click(game, layout.pause_settings_rows()[1])
    assert game.state == "pause_settings" and game.motion_time is None
    click(game, layout.pause_settings_rows()[2])
    assert game.state == "paused"
    assert game.world.space is space and set(space.shapes) == before
