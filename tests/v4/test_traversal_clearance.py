"""Regressions for the level geometry, saw silhouettes, and obsolete overlays."""

import json
import math

import numpy as np
import pygame

from nur_game import config
from nur_game.continuum import REGIONS, ContinuousWorld
from nur_game.engine import DT
from nur_game.physics import NurInput


def test_dapur_platform_lands_with_a_normal_walking_jump():
    region = REGIONS[2]
    world = ContinuousWorld(region.index)
    crate = next(c for c in world.crates if region.start < c.body.position.x < region.end)
    plate = region.source.level.plate
    crate.body.position = region.start + plate.x + plate.w / 2, 431
    world.space.reindex_shapes_for_body(crate.body)
    world.player.position = region.start + 1052, 435
    world.space.reindex_shapes_for_body(world.player)
    platform = next(r for r in region.terrain if r.x == region.start + 1180)
    jumped = False
    for _ in range(160):
        takeoff = not jumped and world.player.position.x >= region.start + 1108
        world.step(NurInput(move=1, jump=takeoff), DT)
        jumped |= takeoff
        if world.grounded and world.support.position == (platform.x + platform.w / 2, platform.y + platform.h / 2):
            assert jumped and not world.dead and world.gates[region.index]['open']
            return
    assert False, 'Walking and jumping from the opened gate did not land on the Dapur shelf'


def test_saw_sweeps_stay_clear_of_solid_ledges():
    world = ContinuousWorld()
    for x, y, radius, travel, _ in world.level.saws:
        for rect in world.terrain_rects():
            if rect.h >= 30:
                continue
            dx = max(0, rect.x - (x + travel), x - travel - rect.x - rect.w)
            dy = max(0, rect.y - y, y - rect.y - rect.h)
            assert math.hypot(dx, dy) >= radius, (x, y, rect)


def test_visible_rock_stays_out_of_the_blades(game, monkeypatch):
    examined = 0

    def draw_shelves(_screen, view, _camera, _light, *, terrain_skin):
        nonlocal examined
        for ox, oy, radius, travel, _ in view.level.saws:
            for r in view.terrain_rects():
                if r.h >= 30 or r.x + r.w <= ox - travel - radius or r.x >= ox + travel + radius:
                    continue
                surface = pygame.Surface((round(r.w), config.SIZE[1]), pygame.SRCALPHA)
                assert terrain_skin(surface, r, 0)
                x, y = np.nonzero(pygame.surfarray.array_alpha(surface) >= 128)
                dx = np.maximum(0, np.maximum(ox - travel - (x + r.x), x + r.x - ox - travel))
                assert np.all(dx * dx + (y - oy) ** 2 >= radius * radius), (view.chapter, r)
                examined += 1

    monkeypatch.setattr(game.art, 'draw_terrain', draw_shelves)
    for region in (REGIONS[1], REGIONS[3]):
        game.art.draw_world_terrain(game.canvas, game.world, region.start + 520, 1)
    assert examined >= 3


def test_pressing_e_at_the_old_marker_does_not_fake_a_puzzle_solution(game):
    game.world.player.position = REGIONS[0].start + 420, 435
    assert not game._care(NurInput(action=True))
    assert 'puzzle:0' not in game.journal


def test_v4_does_not_generate_the_unsimulated_room_overlay(game):
    assert game.puzzle_manager is None
    assert game.world.hazards.machines


def test_saved_legacy_puzzle_data_roundtrips_without_running_the_overlay(game, monkeypatch, tmp_path):
    save = tmp_path / 'checkpoint.json'
    monkeypatch.setattr(config, 'SAVE_PATH', save)
    game.persist = True
    game._save()
    saved = json.loads(save.read_text(encoding='utf-8'))
    archived = {'retired-puzzle': {'solved': True, 'components': {}}}
    saved['puzzle_progress'] = archived
    save.write_text(json.dumps(saved), encoding='utf-8')
    assert game.load_save()
    game._save()
    assert json.loads(save.read_text(encoding='utf-8'))['puzzle_progress'] == archived
