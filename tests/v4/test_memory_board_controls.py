"""The Rumah board uses the same input and viewport as the rest of the game."""

from random import Random

import pygame

from nur_game.game.ui import layout
from nur_game.memory_puzzle import MemoryPuzzle, STATION_X, STATION_Y
from nur_game.physics import NurInput


def click_edge(game, kind, point):
    game.event(pygame.event.Event(kind, button=1, pos=point))


def test_walk_to_board_then_ignore_a_pointer_press_until_a_new_press(game):
    for _ in range(180):
        if game.world.player.position.x >= STATION_X - 24:
            break
        game.update(1 / 60, NurInput(move=1))
    game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
    game.update(1 / 60)
    assert game.state == "memory"

    game.display = pygame.display.set_mode((1000, 720), pygame.RESIZABLE)
    try:
        puzzle = game.memory_puzzle
        area = layout.viewport(game.display.get_size())
        tile = layout.memory_buttons()[puzzle.sequence[0]]
        point = (area.left + tile.centerx * area.width // layout.SCREEN[0],
                 area.top + tile.centery * area.height // layout.SCREEN[1])
        click_edge(game, pygame.MOUSEBUTTONDOWN, point)
        for _ in range(45):
            game.update(0.1)
        assert puzzle.phase == "input"
        click_edge(game, pygame.MOUSEBUTTONUP, point)
        assert puzzle.entered == 0

        for target, entered in [(point, 1), ((point[0], 0), 1)]:
            click_edge(game, pygame.MOUSEBUTTONDOWN, target)
            click_edge(game, pygame.MOUSEBUTTONUP, target)
            assert puzzle.entered == entered
    finally:
        game.display = pygame.display.set_mode(layout.SCREEN, pygame.RESIZABLE)


def test_next_round_cannot_repeat_the_previous_order():
    puzzle = MemoryPuzzle(Random(37))
    previous = puzzle.sequence
    puzzle.update(5)
    for cell in previous:
        puzzle.choose(cell)
    assert puzzle.round_number == 2
    assert puzzle.sequence != previous
    assert sorted(puzzle.sequence) == [0, 1, 2, 3]


def test_board_cannot_interrupt_respawn_when_noor_dies_at_the_station(game):
    game.world.player.position = (STATION_X, STATION_Y)
    game.world.kill("Uji pemulihan di Rumah.")
    game.update(0.05, NurInput(action=True))
    assert game.world.dead and game.state == "playing"
    assert game.memory_puzzle is None
