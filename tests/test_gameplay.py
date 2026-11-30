import pygame

import noor.config as C
from noor.core.i18n import I18n
from noor.scenes.gameplay import GameplayScene


class FakeAudio:
    def __init__(self):
        self.cues = []

    def load_stage(self, stage):
        pass

    def fade_out(self):
        pass

    def cue(self, name, volume=1.0):
        self.cues.append(name)
        return True

    def set_intensity(self, intensity, stage=None):
        pass

    def update(self, dt):
        pass


class FakeSave:
    def save_progress(self, data):
        pass


class FakeScenes:
    def __init__(self):
        self.replaced = None

    def replace(self, scene):
        self.replaced = scene


class FakeGame:
    def __init__(self):
        self.audio = FakeAudio()
        self.i18n = I18n(lang="id")
        self.save = FakeSave()
        self.scenes = FakeScenes()
        self.state = {
            "S": 100.0,
            "cap": 100.0,
            "clock_seconds": 0.0,
            "fragments_collected": [],
            "checkpoint_id": None,
            "deaths": 0,
            "rng_seed": 0,
            "accessibility": {},
        }


def test_fragment_collected_once():
    pygame.init()
    game = FakeGame()
    scene = GameplayScene(game, "procedural")
    fr = scene.level["fragments"][0]
    # Set player close enough to fragment
    scene.player.x, scene.player.y = fr["x"], fr["y"] - 10
    scene.inp.interact = True
    scene.update(1 / 60)
    # At least one fragment should be collected
    assert len(scene.fragments.slots) >= 1
    # Audio cue should play
    assert any(cue == "fragment" for cue in game.audio.cues)


def test_exit_advances_level():
    pygame.init()
    game = FakeGame()
    scene = GameplayScene(game, "procedural")
    scene.player.x = scene.level["exits"][0]["x"] + 1
    scene.update(1 / 60)
    assert isinstance(game.scenes.replaced, GameplayScene)
    assert game.scenes.replaced.level_id == "procedural"


def test_final_exit_goes_to_ending():
    pygame.init()
    game = FakeGame()
    game.state["stage"] = 4
    game.state["clock_seconds"] = 99999.0  # past C.CLOCK_FINAL
    scene = GameplayScene(game, "procedural")
    scene.update(1 / 60)
    assert type(game.scenes.replaced).__name__ == "EndingScene"


def test_draw_not_washed_out():
    pygame.init()
    pygame.display.set_mode((C.SCREEN_W, C.SCREEN_H))
    game = FakeGame()
    scene = GameplayScene(game, "procedural")
    surface = pygame.Surface((C.SCREEN_W, C.SCREEN_H))
    scene.draw(surface)
    assert pygame.surfarray.array3d(surface).astype(float).mean() < 200


def test_procedural_has_ambient_creatures():
    pygame.init()
    game = FakeGame()
    scene = GameplayScene(game, "procedural")
    assert len(scene.ambient) == 3
    assert {c["kind"] for c in scene.ambient} == {"biped", "quadruped", "floating"}
    before = scene.ambient[0]["x"]
    scene.update(1 / 60)
    assert scene.ambient[0]["x"] != before
    surface = pygame.Surface((C.SCREEN_W, C.SCREEN_H))
    scene.draw(surface)


def test_monster_uses_procedural_animator():
    import os
    import sys

    sys.path.insert(0, os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "src", "procedural-generation", "prc-animation",
    ))
    from creature_anim import CreatureAnimator, make_spec

    from noor.entities.monster import Monster

    pygame.init()
    scene = GameplayScene(FakeGame(), "procedural")
    monster = Monster("test", "M1", scene.player.x + 200, 576, stage=1)
    scene.monsters.append(monster)
    scene.monster_anims[monster.id] = (
        CreatureAnimator(make_spec("biped"), monster.x + 20, monster.y + 80),
        "biped",
    )
    scene.update(1 / 60)
    surface = pygame.Surface((C.SCREEN_W, C.SCREEN_H))
    scene.draw(surface)
    assert monster.id in scene.monster_anims


def test_fallen_monster_is_culled_with_animator():
    from noor.entities.monster import Monster

    pygame.init()
    scene = GameplayScene(FakeGame(), "procedural")
    monster = Monster("fallen", "M1", 100, C.SCREEN_H + 500, stage=1)
    scene.monsters.append(monster)
    scene.monster_anims[monster.id] = (None, "biped")
    scene.update(1 / 60)
    assert monster.id not in [m.id for m in scene.monsters]
    assert monster.id not in scene.monster_anims


def test_vista_does_not_follow_vertical_camera(monkeypatch):
    monkeypatch.setattr(pygame.time, "get_ticks", lambda: 1000)
    pygame.init()
    scene = GameplayScene(FakeGame(), "procedural")
    top = pygame.Surface((C.SCREEN_W, C.SCREEN_H))
    low = pygame.Surface((C.SCREEN_W, C.SCREEN_H))
    scene.camera.y = 248
    scene._draw_vista(top)
    scene.camera.y = 150
    scene._draw_vista(low)
    assert pygame.image.tobytes(top, "RGB") == pygame.image.tobytes(low, "RGB")


def test_jump_does_not_scroll_camera_vertically():
    pygame.init()
    scene = GameplayScene(FakeGame(), "procedural")
    scene.update(1 / 60)
    rest_y = scene.camera.y
    scene.player.vy = -700
    scene.player.on_ground = False
    for _ in range(30):
        scene.update(1 / 60)
    assert abs(scene.camera.y - rest_y) < 0.001
