from random import Random

import pygame
import pytest

from nur_game.game.ui import layout
from nur_game.memory_puzzle import MemoryPuzzle, STATION_X
from nur_game.physics import NurInput


def click(game, rect):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        game.event(pygame.event.Event(kind, button=1, pos=rect.center))


def wait_for_input(game):
    for _ in range(45):
        game.update(.1)
        if game.memory_puzzle.phase == 'input':
            return
    pytest.fail('The board did not finish showing its sequence')


def test_all_four_cells_light_up_in_order_before_input():
    puzzle = MemoryPuzzle(Random(1))
    assert sorted(puzzle.sequence) == [0, 1, 2, 3]
    assert puzzle.highlighted is None
    puzzle.choose(puzzle.sequence[0])
    assert puzzle.entered == 0
    observed = []
    last = None
    for _ in range(220):
        puzzle.update(.02)
        if puzzle.highlighted is not None and puzzle.highlighted != last:
            observed.append(puzzle.highlighted)
        last = puzzle.highlighted
        if puzzle.phase != 'show':
            break
    assert tuple(observed) == puzzle.sequence
    assert puzzle.phase == 'input' and puzzle.highlighted is None


@pytest.mark.parametrize('seed,rounds', [(1, 2), (0, 3)])
def test_boards_finish_after_the_drawn_number_of_rounds(seed, rounds):
    puzzle = MemoryPuzzle(Random(seed))
    assert puzzle.round_total == rounds
    for number in range(1, rounds + 1):
        assert puzzle.round_number == number and puzzle.phase == 'show'
        puzzle.update(5)
        sequence = puzzle.sequence
        assert sorted(sequence) == [0, 1, 2, 3]
        for cell in sequence:
            puzzle.choose(cell)
    assert puzzle.round_number == rounds and puzzle.phase == 'won'
    puzzle.choose(0)
    assert puzzle.phase == 'won'


def test_wrong_answer_replays_same_round():
    puzzle = MemoryPuzzle(Random(1))
    puzzle.update(5)
    original = puzzle.sequence
    puzzle.choose(original[0])
    puzzle.choose(original[0])
    assert puzzle.phase == 'retry' and puzzle.round_number == 1
    puzzle.replay()
    assert puzzle.phase == 'show' and puzzle.entered == 0 and puzzle.sequence == original


def test_rumah_board_can_be_played_with_keys_clicks_and_exit(game):
    assert game.room == 0
    game.world.player.position = (STATION_X, 438)
    game.update(.05, NurInput(action=True))
    assert game.state == 'memory'
    puzzle = game.memory_puzzle
    controls = layout.memory_buttons()
    cells = controls[:4]
    assert [(r.x, r.y) for r in cells] == [(cells[0].x, cells[0].y), (cells[1].x, cells[0].y), (cells[0].x, cells[2].y), (cells[1].x, cells[2].y)]
    assert cells[0].x < cells[1].x and cells[0].y < cells[2].y
    assert game.draw().get_rect().contains(cells[3])
    world_time, charge = game.world.time, game.lantern.charge
    click(game, cells[puzzle.sequence[0]])
    assert puzzle.entered == 0
    wait_for_input(game)
    original = puzzle.sequence
    click(game, cells[original[1]])
    assert puzzle.phase == 'retry'
    click(game, controls[layout.MEMORY_REPLAY])
    assert puzzle.phase == 'show' and puzzle.sequence == original

    for _ in range(puzzle.round_total):
        wait_for_input(game)
        order = puzzle.sequence
        game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1 + order[0]))
        for cell in order[1:]:
            click(game, cells[cell])
    assert puzzle.phase == 'won' and 'Papan Ingatan' in game.journal
    assert game.world.time == world_time and game.lantern.charge == charge
    click(game, controls[layout.MEMORY_LEAVE])
    assert game.state == 'playing' and game.memory_puzzle is None

    game.update(.05, NurInput())
    game.update(.05, NurInput(action=True))
    assert game.state == 'memory'
    game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert game.state == 'playing' and game.memory_puzzle is None
