import json
from collections import defaultdict

import pygame
import pytest

from nur_game import config
from nur_game.game import Game, main
from nur_game.game.debug import PUZZLE_WAYPOINTS, PuzzleWaypoint
from nur_game.game.ui import layout
from nur_game.geometry import Rect
from nur_game.memory_puzzle import STATION_X
from nur_game.physics import NurInput
from nur_game.story import FRAGMENTS


class ArrivalGame(Game):
    def __init__(self, **kwargs):
        self.arrivals = []
        super().__init__(**kwargs)

    def on_teleport_to_puzzle(self, waypoint):
        self.arrivals.append((waypoint, self.room, self.world.quest, self.camera))


@pytest.fixture
def make_debug_game(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "SAVE_PATH", tmp_path / "checkpoint.json")
    games = []

    def make(**kwargs):
        game = ArrivalGame(seed=1234, muted=True, debug=True, **kwargs)
        games.append(game)
        return game

    yield make
    for game in games:
        game.audio.close()


def press(game, *keys):
    for key in keys:
        game.event(pygame.event.Event(pygame.KEYDOWN, key=key))


@pytest.fixture
def held_keys(monkeypatch):
    keys = defaultdict(bool)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: keys)
    return keys


def write_checkpoint(game):
    game.journal["uji"] = "Catatan dari checkpoint"
    game._save()
    # An otherwise identical save would still discard this valid JSON whitespace.
    original = config.SAVE_PATH.read_bytes() + b"\n"
    config.SAVE_PATH.write_bytes(original)
    return original


def test_f1_and_escape_only_control_debug_panel_during_play(game, make_debug_game):
    regular_frame = pygame.image.tobytes(game.draw(), "RGB")
    press(game, pygame.K_F1, pygame.K_PAGEDOWN, pygame.K_RETURN)
    assert game.state == "playing"
    assert pygame.image.tobytes(game.draw(), "RGB") == regular_frame
    press(game, pygame.K_ESCAPE)
    assert game.state == "paused"

    debug = make_debug_game(start=False)
    press(debug, pygame.K_F1)
    assert debug.state == "menu" and not debug.debug_mode.is_open
    debug.start()
    press(debug, pygame.K_e, pygame.K_F1)
    assert debug.state == "playing" and debug.debug_mode.is_open
    snapshot = debug.snapshot()
    clocks = (debug.world.time, debug.visual_time, debug.ambient_time, debug.notice_timer)
    motion = debug.ambient_motion
    point = layout.motion_button().center
    debug.event(pygame.event.Event(pygame.MOUSEMOTION, pos=point))
    for event_type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        debug.event(pygame.event.Event(event_type, pos=point, button=1))
    press(debug, pygame.K_j, pygame.K_e, pygame.K_q, pygame.K_g)
    debug.update(0.1, NurInput(move=1, jump=True, action=True, shift=True))
    assert debug.snapshot() == snapshot
    assert (debug.world.time, debug.visual_time, debug.ambient_time, debug.notice_timer) == clocks
    assert debug.ambient_motion == motion and debug.menu_hover is None and debug.menu_press is None
    assert not debug.pending_action and not debug.pending_shift and debug.planted is None

    press(debug, pygame.K_ESCAPE)
    assert debug.state == "playing" and not debug.debug_mode.is_open
    press(debug, pygame.K_F1, pygame.K_F1)
    assert debug.state == "playing" and not debug.debug_mode.is_open
    press(debug, pygame.K_ESCAPE, pygame.K_F1, pygame.K_PAGEUP, pygame.K_PAGEDOWN)
    assert debug.state == "paused" and not debug.debug_mode.is_open and debug.debug_mode.index == 0
    press(debug, pygame.K_ESCAPE)
    debug.journal.update({"satu": "1", "dua": "2", "tiga": "3"})
    press(debug, pygame.K_j, pygame.K_F1, pygame.K_PAGEUP)
    assert debug.state == "journal" and debug.journal_page == 0 and not debug.debug_mode.is_open
    press(debug, pygame.K_PAGEDOWN)
    assert debug.journal_page == 1 and debug.debug_mode.index == 0
    press(debug, pygame.K_ESCAPE)
    assert debug.state == "playing"


def test_page_keys_wrap_and_enter_arrives_once(make_debug_game):
    game = make_debug_game()
    world = game.world
    world.set_phase(1)
    world.quests[4].stage = 6
    world._gate(1 / 120)
    world.quests[15].inspected.add(2)
    world.quests[15].pressed = True
    game.memory.add(FRAGMENTS[0].key, false=False)
    game.refuges.threads.add(3)
    game.journal["catatan"] = "Tetap ada"
    before = (world.progress(), game.refuges.snapshot(), game.memory.snapshot(), dict(game.journal),
              game.lantern.snapshot())
    space, player = world.space, world.player
    world.kill("Keadaan lama")
    game.death_timer = 1
    game.accumulator = 0.005
    game.player_animation.pose, game.player_animation.frame = "glide", 4

    press(game, pygame.K_F1, pygame.K_PAGEUP)
    assert game.debug_mode.index == len(PUZZLE_WAYPOINTS) - 1
    press(game, pygame.K_PAGEDOWN)
    assert game.debug_mode.index == 0 and game.debug_mode.selected.id == "region-01"
    press(game, pygame.K_PAGEUP)
    destination = game.debug_mode.selected
    assert destination.id == "region-16"
    game.pending_action = game.pending_shift = True
    game.interaction_held = game.plant_held = game.free_shift_held = game.phase_held = True
    press(game, pygame.K_RETURN, pygame.K_RETURN)

    expected_camera = destination.position[0] - config.SIZE[0] * 0.42
    assert game.arrivals == [(destination, 15, world.quests[15], pytest.approx(expected_camera))]
    assert not game.debug_mode.is_open and game.state == "playing"
    assert game.world is world and world.space is space and world.player is player
    assert world.chapter == game.room == 15 and player.position == destination.position
    assert not world.dead and not world.death_reason and not world.drain_events()
    assert game.death_timer == game.accumulator == 0
    assert game.player_animation.snapshot() == {"pose": "idle", "frame": 0}
    assert not any((game.pending_action, game.pending_shift, game.interaction_held, game.plant_held,
                    game.free_shift_held, game.phase_held, world.quest.pressed))
    assert world.phase == 1 and world.gates[4]["open"]
    assert (world.progress(), game.refuges.snapshot(), game.memory.snapshot(), dict(game.journal),
            game.lantern.snapshot()) == before


@pytest.mark.parametrize("blocked", [False, True], ids=["invalid-coordinate", "solid-wall"])
def test_invalid_waypoint_shows_error_without_calling_hook(make_debug_game, blocked):
    from nur_game.game.debug import DebugMode

    game = make_debug_game()
    x, y = next(w.position for w in PUZZLE_WAYPOINTS if w.id == "region-03")
    if blocked:
        game.world._static_rect(Rect(x - 80, y - 35, 160, 60))
    bad = PuzzleWaypoint("invalid", "Tujuan uji", (x if blocked else -1, y))
    game.debug_mode = DebugMode((bad, PUZZLE_WAYPOINTS[0]))
    before = (game._player_xy(), game.room, game.world.quest, game.camera)
    press(game, pygame.K_F1, pygame.K_RETURN)
    assert game.debug_mode.is_open and game.debug_mode.error and not game.arrivals
    assert (game._player_xy(), game.room, game.world.quest, game.camera) == before
    press(game, pygame.K_PAGEDOWN)
    assert game.debug_mode.selected is PUZZLE_WAYPOINTS[0] and not game.debug_mode.error


def test_empty_registry_draws_without_an_enter_action(make_debug_game, monkeypatch):
    from nur_game.game.debug import DebugMode

    game = make_debug_game()
    game.debug_mode = DebugMode(())
    monkeypatch.setattr(game, "teleport_to_puzzle", lambda _: pytest.fail("Empty panel attempted teleport"))
    before = pygame.image.tobytes(game.draw(), "RGB")
    press(game, pygame.K_F1, pygame.K_PAGEUP, pygame.K_PAGEDOWN, pygame.K_RETURN, pygame.K_KP_ENTER)
    assert game.debug_mode.is_open and game.debug_mode.selected is None and not game.debug_mode.error
    canvas = game.draw()
    assert canvas.get_size() == config.SIZE and pygame.image.tobytes(canvas, "RGB") != before


def test_debug_session_never_writes_checkpoint(game, make_debug_game):
    game.persist = True
    checkpoint = config.SAVE_PATH
    original = write_checkpoint(game)

    debug = make_debug_game(start=False, persist=True)
    assert checkpoint.read_bytes() == original
    press(debug, pygame.K_c)
    assert debug.state == "playing" and debug.journal == {"uji": "Catatan dari checkpoint"}
    press(debug, pygame.K_F1, pygame.K_PAGEDOWN, pygame.K_RETURN)
    assert debug.room == 2 and checkpoint.read_bytes() == original
    press(debug, pygame.K_ESCAPE, pygame.K_ESCAPE)
    assert checkpoint.read_bytes() == original
    debug.start(room=1)
    assert debug.room == 1 and checkpoint.read_bytes() == original
    debug.event(pygame.event.Event(pygame.QUIT))
    assert not debug.running and checkpoint.read_bytes() == original
    assert not checkpoint.with_suffix(".tmp").exists()


def test_debug_rumah_arrival_leaves_memory_board_keys_alone(make_debug_game):
    game = make_debug_game(room=2)
    press(game, pygame.K_F1, pygame.K_KP_ENTER)
    assert game.room == 0 and game._player_xy() == (STATION_X, 430) and game.camera == 0
    press(game, pygame.K_e)
    game.update(1 / 60)
    assert game.state == "memory"
    board = game.memory_puzzle
    for _ in range(45):
        game.update(0.1)
    assert board.phase == "input"
    press(game, pygame.K_F1, pygame.K_PAGEUP, pygame.K_PAGEDOWN, pygame.K_1 + board.sequence[0])
    assert game.state == "memory" and game.memory_puzzle is board and board.entered == 1
    assert not game.debug_mode.is_open and game.debug_mode.index == 0 and len(game.arrivals) == 1
    press(game, pygame.K_ESCAPE)
    assert game.state == "playing" and game.memory_puzzle is None
    press(game, pygame.K_F1)
    assert game.debug_mode.is_open


@pytest.mark.parametrize("key", [pygame.K_e, pygame.K_LCTRL], ids=["e", "left-ctrl"])
def test_held_debug_interact_waits_for_release_after_arrival(make_debug_game, held_keys, key):
    game = make_debug_game(room=2)
    press(game, pygame.K_F1)
    held_keys[key] = True
    press(game, key, pygame.K_RETURN)
    assert not game.debug_mode.is_open and game._player_xy() == (STATION_X, 430)

    game.update(1 / 60)
    assert game.state == "playing" and game.memory_puzzle is None
    press(game, key)  # Another KEYDOWN without a release must not leak either.
    game.update(1 / 60)
    assert game.state == "playing" and not game._control().grab

    held_keys[key] = False
    game.event(pygame.event.Event(pygame.KEYUP, key=key))
    held_keys[key] = True
    press(game, key)
    game.update(1 / 60)
    assert game.state == "memory"


@pytest.mark.parametrize("close_key", [pygame.K_RETURN, pygame.K_F1, pygame.K_ESCAPE],
                         ids=["enter", "f1", "escape"])
def test_held_debug_q_waits_for_release_after_dismissal(make_debug_game, held_keys, close_key):
    game = make_debug_game(room=2)
    game.world.set_phase(1)
    press(game, pygame.K_F1)
    held_keys[pygame.K_q] = True
    press(game, pygame.K_q, close_key)
    assert game.state == "playing" and not game.debug_mode.is_open
    assert game.room == (0 if close_key == pygame.K_RETURN else 2)

    game.update(1 / 60)
    assert game.world.phase == 1
    press(game, pygame.K_q)
    game.update(1 / 60)
    assert game.world.phase == 1

    held_keys[pygame.K_q] = False
    game.update(1 / 60)  # Polling also notices a release if no KEYUP arrives.
    held_keys[pygame.K_q] = True
    press(game, pygame.K_q)
    game.update(1 / 60)
    assert game.world.phase == 0


def test_fresh_e_tap_works_while_debug_held_ctrl_is_blocked(make_debug_game, held_keys):
    game = make_debug_game()
    press(game, pygame.K_F1)
    held_keys[pygame.K_LCTRL] = True
    press(game, pygame.K_LCTRL, pygame.K_RETURN)
    game.update(1 / 60)
    assert game.state == "playing"

    press(game, pygame.K_e)
    game.event(pygame.event.Event(pygame.KEYUP, key=pygame.K_e))
    game.update(1 / 60)
    assert game.state == "memory"


def test_q_release_and_repress_between_ticks_rearms_after_debug_cancel(make_debug_game, held_keys):
    game = make_debug_game()
    held_keys[pygame.K_q] = True
    press(game, pygame.K_q)
    game.update(1 / 60)
    assert game.world.phase == 1
    press(game, pygame.K_F1, pygame.K_ESCAPE)

    held_keys[pygame.K_q] = False
    game.event(pygame.event.Event(pygame.KEYUP, key=pygame.K_q))
    held_keys[pygame.K_q] = True
    press(game, pygame.K_q)
    game.update(1 / 60)
    assert game.world.phase == 0


def test_ignored_f1_does_not_suppress_held_q_in_normal_play(game, held_keys):
    held_keys[pygame.K_q] = True
    press(game, pygame.K_F1)
    game.update(1 / 60)
    assert game.state == "playing" and game.world.phase == 1


@pytest.mark.parametrize("key", [pygame.K_e, pygame.K_LCTRL], ids=["e", "left-ctrl"])
def test_fresh_interact_after_teleport_works_in_the_same_event_batch(make_debug_game, held_keys, key):
    game = make_debug_game(room=2)
    press(game, pygame.K_F1)
    held_keys[key] = True  # SDL has pumped both events before this batch is dispatched.
    press(game, pygame.K_RETURN, key)
    game.update(1 / 60)
    assert not game.debug_mode.is_open and game.state == "memory"


@pytest.mark.parametrize("close_key", [pygame.K_RETURN, pygame.K_F1, pygame.K_ESCAPE],
                         ids=["enter", "f1", "escape"])
def test_fresh_q_after_debug_dismissal_works_in_the_same_event_batch(make_debug_game, held_keys, close_key):
    game = make_debug_game(room=2)
    game.world.set_phase(1)
    press(game, pygame.K_F1)
    held_keys[pygame.K_q] = True
    press(game, close_key, pygame.K_q)
    game.update(1 / 60)
    assert not game.debug_mode.is_open and game.world.phase == 0


def test_debug_arrival_clears_stale_sanity_death_after_refuge_care(make_debug_game, monkeypatch):
    game = make_debug_game()
    sanity = game.sanity
    sanity.current_sanity = 0.001
    press(game, pygame.K_h, pygame.K_e)
    game.update(1 / 60)  # Exhaustion followed by refuge care in the same frame.
    assert game.world.dead and sanity.dead and sanity.current_sanity == 20
    assert sanity.hallucinating and sanity.hallucination_count == 1 and sanity.cooldown > 0
    cooldown, deaths = sanity.cooldown, game.lantern.deaths
    arrivals = []

    def observe(waypoint):
        arrivals.append((waypoint.id, sanity.dead, sanity.current_sanity,
                         sanity.hallucinating, sanity.hallucination_count, sanity.cooldown))

    monkeypatch.setattr(game, "on_teleport_to_puzzle", observe)
    press(game, pygame.K_F1, pygame.K_PAGEDOWN, pygame.K_RETURN)
    assert game.room == 2 and not game.world.dead
    x = game.world.player.position.x
    for _ in range(12):
        game.update(0.1)
    assert game.room == 2 and game.world.player.position.x == pytest.approx(x) and not game.world.dead
    assert game.lantern.deaths == deaths and 0 < sanity.current_sanity < 20
    assert arrivals == [("region-03", False, 20, True, 1, cooldown)]


def test_debug_arrival_does_not_hide_zero_sanity_exhaustion(make_debug_game):
    game = make_debug_game()
    game.sanity.current_sanity = 0.001
    game.update(0.1)
    assert game.world.dead and game.sanity.dead and game.sanity.current_sanity == 0

    press(game, pygame.K_F1, pygame.K_PAGEDOWN, pygame.K_RETURN)
    assert game.room == 2 and game.sanity.dead and game.sanity.current_sanity == 0
    game.update(1 / 60)
    assert game.world.dead


def test_cli_debug_can_continue_without_writing_checkpoint(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SAVE_PATH", tmp_path / "checkpoint.json")
    game = Game(seed=1234, muted=True)
    try:
        original = write_checkpoint(game)
    finally:
        game.audio.close()  # The CLI owns pygame.quit() and will tear down the mixer.
    report = tmp_path / "launch.json"
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    try:
        assert main(["--debug", "--continue", "--headless", "--frames", "2", "--mute", "--report", str(report)]) == 0
    finally:
        if pygame.get_init():
            pygame.event.clear(pygame.QUIT)
    simulation = json.loads(report.read_bytes())["simulation"]
    assert simulation["state"] == "playing" and simulation["journal_entries"] == 1
    assert config.SAVE_PATH.read_bytes() == original
