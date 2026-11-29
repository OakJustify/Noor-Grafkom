"""Prove each Cairo sprite affects pixels drawn by Game.draw outside the menus."""

import json
import sys

import numpy as np
import pygame

from nur_game import config
from nur_game.art import islands
from nur_game.continuum import REGIONS
from nur_game.vistas import Vistas


def clear_bakes():
    for module in (islands, sys.modules.get("nur_game.art.island_landmarks")):
        if module is None:
            continue
        for value in vars(module).values():
            if getattr(value, "__module__", None) == module.__name__ and hasattr(value, "cache_clear"):
                value.cache_clear()


def opening_frames(game):
    game.state = "playing"
    game.ambient_motion = False
    game.notice_timer = 0
    for region in REGIONS[:4]:
        game.room = game.world.chapter = region.index
        game.world.quest = game.world.quests.get(region.index)
        game.world.player.position = region.refuge
        game.camera = max(0, region.start - 158)
        game.canvas.fill((0, 0, 0))
        yield pygame.surfarray.array3d(game.draw())


def test_every_pack_png_is_visible_in_the_first_four_regions(game, monkeypatch, record_property):
    names = json.loads((islands.PACK / "manifest.json").read_text(encoding="utf-8"))
    assert names
    game.seed = config.SEED
    original = islands.image
    clear_bakes()
    game.art = Vistas(seed=game.seed)
    expected = list(opening_frames(game))
    missing = []
    try:
        for file in names:
            asset = file.removesuffix(".png")
            sprite = original(asset)
            assert sprite is not None, file
            empty = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
            with monkeypatch.context() as override:
                # Keep sizes, placement and selection the same. Only these pixels are absent.
                override.setattr(islands, "image", lambda name: empty if name == asset else original(name))
                clear_bakes()
                game.art = Vistas(seed=game.seed)
                for room, (normal, masked) in enumerate(zip(expected, opening_frames(game)), 1):
                    changed = int(np.count_nonzero(np.any(normal != masked, axis=2)))
                    if changed >= 12:
                        record_property(file, f"room {room}: {changed} visible pixels")
                        break
                else:
                    missing.append(file)
    finally:
        clear_bakes()
    assert not missing, "No visible gameplay pixels changed for: " + ", ".join(missing)
