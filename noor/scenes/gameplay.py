"""Gameplay scene — 100% procedural world."""

import json
import os
import random
import sys

import pygame

import noor.config as C
from noor.core.clock import DiseaseClock
from noor.core.input import InputState
from noor.entities.monster import Monster
from noor.entities.player import Player
from noor.entities.platform import Platform, CrackedPlatform, BouncyPlatform, ConveyorPlatform
from noor.entities.props import Prop
from noor.gfx.terrain import create_terrain_renderer
from noor.gfx.player_sprite import PlayerSprite
from noor.gfx.world import Vista
from noor.gfx.world.vista import GROUND_LINE
from noor.systems.camera import Camera
from noor.systems.checkpoint import CheckpointSystem
from noor.systems.obstacles import (
    ObstacleManager, GenConstraints, generate_chapter_layout,
)
from noor.systems.director import SpawnDirector
from noor.systems.fragments import FragmentSystem
from noor.systems.glitch import GlitchSystem
from noor.systems.sanity import SanitySystem

try:
    from noor.entities.creature import (
        AVAILABLE as CREATURES_AVAILABLE,
        ProceduralMonster,
        choose_archetype,
        choose_body_plan,
        choose_size,
        spawn_definition,
    )
except Exception:  # noqa: BLE001 - procedural module is optional
    CREATURES_AVAILABLE = False
    ProceduralMonster = None

_SH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src", "shaders", "dynamic-lighting")
if _SH not in sys.path:
    sys.path.insert(0, _SH)
try:
    from renderer import apply as apply_lighting  # type: ignore
except Exception:  # noqa: BLE001
    apply_lighting = None

# Try prc-world integration (package path)
PW_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src")
if PW_PATH not in sys.path:
    sys.path.insert(0, PW_PATH)
try:
    from procedural_generation.prc_world import create_world_generator
    PRC_WORLD_AVAILABLE = True
except Exception:  # noqa: BLE001
    PRC_WORLD_AVAILABLE = False
    create_world_generator = None



def _terrain_to_level_dict(terrain, stage: int, level_id: str) -> dict:
    """Convert LevelTerrain to legacy level dict format."""
    platforms = []
    for p in terrain.platforms:
        platforms.append({
            "x": int(p.x),
            "y": int(p.y),
            "w": int(p.width),
            "h": int(p.height),
            "type": p.layer_type.lower(),
            "is_reached": bool(p.is_reached),
            "cracked": bool(p.cracked),
            "bouncy": bool(p.bouncy),
            "conveyor_speed": float(p.conveyor_speed),
            "island": {
                "top": p.island_top,
                "middle": p.island_middle,
                "bottom": p.island_bottom,
                "flip": p.island_flip,
            },
        })

    fragments = []
    for i, f in enumerate(terrain.fragments):
        fragments.append({
            "id": f"{terrain.zone_id}_{f.fragment_type.value.lower()}_{i}",
            "x": int(f.world_pos.x),
            "y": int(f.world_pos.y),
            "type": f.fragment_type.value.lower(),
            "sanity_reward": f.sanity_reward,
        })

    checkpoints = []
    ground_platforms = [p for p in terrain.platforms if p.layer_type == "GROUND"]
    ground_platforms.sort(key=lambda p: p.x)

    tiles = getattr(terrain, "tiles", None)
    if tiles:
        length = int(tiles["x0"] + len(tiles["surface_y"]) * tiles["tile_size"])
    else:
        length = int(terrain.biome.terrain_amplitude * 100 + 8000)

    spawn_x, spawn_y = 160, 600
    if ground_platforms:
        p0 = next((p for p in ground_platforms if p.width >= 80), ground_platforms[0])
        spawn_x = int(p0.x + min(40, p0.width * 0.5))
        spawn_y = int(p0.y - 60)

    # Checkpoint every 2800px, snapped to the nearest ground platform.
    if ground_platforms:
        cx = spawn_x + 400
        idx = 1
        while cx < length - 300 and idx <= 8:
            p = min(ground_platforms,
                    key=lambda q: abs(q.x + q.width * 0.5 - cx))
            checkpoints.append({
                "id": f"CP-{idx}",
                "x": int(p.x + p.width * 0.5),
                "y": int(p.y),
            })
            cx += 2800
            idx += 1

    exit_x = max(spawn_x + 400, length - 200)

    return {
        "stage": stage,
        "length_px": length,
        "spawn": [spawn_x, spawn_y],
        "platforms": platforms,
        "tiles": tiles,
        "fragments": fragments,
        "checkpoints": checkpoints,
        "exits": [{"x": exit_x, "to_level": "procedural"}],
        "monsters": [],
        "props": [],
        "zone_id": terrain.zone_id,
        "world_sanity": terrain.world_sanity,
        "biome": terrain.biome.id.value,
        "biome_palette": terrain.biome.decor_palette,
    }

_ANIM = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src", "procedural_generation", "prc_animation")
if _ANIM not in sys.path:
    sys.path.insert(0, _ANIM)
try:
    from creature_anim import CreatureAnimator, make_spec  # type: ignore
    SecondaryMotion = None
    try:
        from creature_draw import draw_creature  # type: ignore
    except ImportError:
        draw_creature = None
except Exception:  # noqa: BLE001
    CreatureAnimator = None
    SecondaryMotion = None
    draw_creature = None

_DEV = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src", "dev-mode")
if _DEV not in sys.path:
    sys.path.insert(0, _DEV)
try:
    from dev_mode import DevMode  # type: ignore
except Exception:  # noqa: BLE001
    DevMode = None

# ── procedural level generator (replaces JSON level files) ──────────

def _generate_level(stage=1, seed=0, level_id="procedural"):
    """Generate a full level dict — all procedural, no JSON files."""
    world_gen = create_world_generator(seed=seed) if PRC_WORLD_AVAILABLE else None
    if world_gen is not None:
        world_sanity = max(0.0, 100.0 - (stage - 1) * 25.0)
        zone = world_gen.get_current_zone(world_sanity)
        terrain = world_gen.generate_zone(zone.zone_id, world_sanity)
        return _terrain_to_level_dict(terrain, stage, level_id)

    # Absolute fallback: flat ground + a few platforms.
    return _fallback_level(stage)


def start_exploration_mode():
    """Start the exploration mode with a comprehensive 15+ minute map."""
    # This function should be called from the game instance
    # Example: game.scenes.start_exploration()
    pass


def _generate_exploration_map(stage=1, seed=0, level_id="exploration"):
    """Generate a comprehensive exploration map designed for 15+ minutes of gameplay."""
    # Create a large level with multiple zones and substantial content
    total_length = 25000  # 25k pixels for long exploration
    platforms = []
    fragments = []
    checkpoints = []
    monsters = []
    props = []
    
    # Base ground platform
    platforms.append({
        "x": 0, "y": 640, "w": total_length, "h": 20, "type": "solid"
    })
    
    # Generate multiple platform layers with increasing difficulty
    for layer in range(8):
        layer_y = 580 - layer * 80
        layer_start = 200 + layer * 3000
        
        # Create platforms for this layer
        for i in range(15):
            x = layer_start + i * 400
            w = random.randint(80, 200)
            # Add some gaps and challenges
            if i % 3 == 0 and i > 0:
                # Gap - add moving platform
                platforms.append({
                    "x": x, "y": layer_y, "w": w, "h": 15, 
                    "type": "moving", "move_range": 100, "move_speed": 50
                })
            elif i % 4 == 0:
                # Fragile platform
                platforms.append({
                    "x": x, "y": layer_y, "w": w, "h": 15, 
                    "type": "cracked", "cracked": True
                })
            else:
                # Regular platform
                platforms.append({
                    "x": x, "y": layer_y, "w": w, "h": 15, "type": "solid"
                })
            
            # Add fragments on some platforms
            if random.random() < 0.3:
                fragments.append({
                    "id": f"frag_{layer}_{i}",
                    "x": x + w // 2, "y": layer_y - 20, 
                    "type": "fragment"
                })
    
    # Add special challenge sections
    for i in range(5):
        section_x = 1000 + i * 4000
        section_y = 400
        
        # Vertical climbing section
        for j in range(8):
            platforms.append({
                "x": section_x + j * 30, "y": section_y - j * 60, 
                "w": 40, "h": 15, "type": "solid"
            })
        
        # Add checkpoint at top of climbing section
        checkpoints.append({
            "id": f"cp_climb_{i}", "x": section_x + 200, "y": section_y - 420
        })
        
        # Add powerful monster at checkpoint
        monsters.append({
            "id": f"boss_{i}", "type": "M3", "x": section_x + 250, 
            "y": section_y - 450, "stage": stage
        })
    
    # Add puzzle sections with bouncing platforms
    for i in range(3):
        puzzle_x = 2000 + i * 6000
        puzzle_y = 300
        
        # Bouncing platform sequence
        for j in range(6):
            platforms.append({
                "x": puzzle_x + j * 150, "y": puzzle_y + (j % 2) * 40, 
                "w": 60, "h": 15, "type": "bouncy", "bouncy": True
            })
        
        # Add fragments in puzzle section
        for j in range(3):
            fragments.append({
                "id": f"puzzle_frag_{i}_{j}",
                "x": puzzle_x + 100 + j * 200, "y": puzzle_y - 30, 
                "type": "fragment"
            })
    
    # Add collectible fragments throughout the level
    for i in range(50):
        x = random.randint(500, total_length - 500)
        y = random.randint(200, 500)
        fragments.append({
            "id": f"collect_{i}", "x": x, "y": y, "type": "fragment"
        })
    
    # Add regular monsters for combat challenge
    for i in range(20):
        x = random.randint(1000, total_length - 1000)
        y = random.randint(200, 500)
        monster_type = random.choice(["M1", "M2", "M3"])
        monsters.append({
            "id": f"monster_{i}", "type": monster_type, 
            "x": x, "y": y, "stage": stage
        })
    
    # Add checkpoints at strategic locations
    for i in range(10):
        x = 1000 + i * 2000
        checkpoints.append({
            "id": f"cp_{i}", "x": x, "y": 600
        })
    
    # Add decorative props
    for i in range(30):
        x = random.randint(100, total_length - 100)
        y = random.randint(100, 600)
        props.append({
            "id": f"prop_{i}", "x": x, "y": y, 
            "type": "rock", "width": 30, "height": 30
        })
    
    # Create exit at the very end
    exit_x = total_length - 500
    
    return {
        "stage": stage,
        "length_px": total_length,
        "zone_id": "exploration_zone",
        "spawn": [160, 600],
        "platforms": platforms,
        "fragments": fragments,
        "checkpoints": checkpoints,
        "exits": [{"x": exit_x, "to_level": None}],  # None triggers ending
        "monsters": monsters,
        "props": props,
    }


def _fallback_level(stage):
    pw = C.SCREEN_W * (3 + stage)
    return {
        "stage": stage,
        "length_px": pw,
        "spawn": [160, 600],
        "platforms": [
            {"x": 0, "y": 640, "w": pw, "h": 20, "type": "solid"},
        ],
        "fragments": [
            {"id": f"f{i}", "x": 400 + i * 600, "y": 580, "type": "fragment"}
            for i in range(8)
        ],
        "checkpoints": [
            {"id": f"CP-{i+1}", "x": 300 + i * 1200, "y": 600}
            for i in range(4)
        ],
        "exits": [{"x": pw - 200, "to_level": "procedural"}],
        "monsters": [],
        "props": [],
    }


# ── GameplayScene ────────────────────────────────────────────────────


class GameplayScene:
    def __init__(self, game, level_id):
        self.game = game
        self.level_id = level_id
        self.inp = InputState()
        self.reduce_motion = bool(
            self.game.state.get("accessibility", {}).get("reduce_motion", False)
        )
        # Define stage and seed for all level generation
        stage = max(1, int(self.game.state.get("stage", 1)))
        seed = int(self.game.state.get("rng_seed", 0))
        
        # Generate exploration map for "exploration" level ID
        if level_id == "exploration":
            self.level = _generate_exploration_map(
                stage=stage,
                seed=seed,
                level_id=level_id
            )
        else:
            # Always generate procedural level — no JSON files.
            self.level = _generate_level(stage, seed, level_id)
        self.platforms = []
        self.platform_reached = []
        self.floating_platforms = []
        self.floating_reached = []
        for p in self.level.get("platforms", []):
            if p.get("cracked"):
                plat = CrackedPlatform.from_worldgen(p)
            elif p.get("bouncy"):
                plat = BouncyPlatform.from_worldgen(p)
            elif p.get("conveyor_speed"):
                plat = ConveyorPlatform.from_worldgen(p)
            else:
                plat = Platform.from_worldgen(p)
            self.platforms.append(plat)
            self.platform_reached.append(plat.is_reached)
            if plat.kind == "mid":
                self.floating_platforms.append(plat)
                self.floating_reached.append(plat.is_reached)
        # Base platforms (ground tiles) are immutable; obstacles may add moving ones.
        self._base_platforms = list(self.platforms)
        self._base_reached = list(self.platform_reached)
        self.spawn = self.level.get("spawn", [160, 600])
        self.player = Player(self.spawn[0], self.spawn[1])
        self.player_sprite = PlayerSprite()
        self.camera = Camera(self.level.get("length_px", C.SCREEN_W))
        # v7.1 has no vertical camera: keep the ground line fixed and let the
        # player jump on screen instead of scrolling the whole world.
        tiles = self.level.get("tiles") or {}
        ground = float((tiles.get("surface_y")
                        or [self.platforms[0].y if self.platforms else 640])[0])
        self._camera_target_y = ground - self.player.height / 2
        self.camera.y = self._camera_target_y - C.SCREEN_H / 2
        self.audio = self.game.audio
        self.audio.load_stage(stage)
        self.sanity = SanitySystem(stage=stage, S=self.game.state["S"], cap=self.game.state["cap"], fragments=None)
        self.fragments = FragmentSystem(stage=stage, sanity=self.sanity)
        self.clock = DiseaseClock(stage=stage, active_time=self.game.state["clock_seconds"], paused=False)
        self.glitch = GlitchSystem(stage=stage, intensity=0.0, accessibility=self.game.state["accessibility"])
        self.director = SpawnDirector(stage=stage, sanity=self.sanity, seed=self.game.state["rng_seed"])
        self.checkpoint = CheckpointSystem()
        cps = self.level.get("checkpoints", [])
        self.checkpoint.load(cps)
        if cps:
            self.checkpoint.activate(cps[0]["id"], (cps[0]["x"], cps[0]["y"]))
        # monsters
        self.monsters = []
        for m in self.level.get("monsters", []):
            self.monsters.append(Monster(m.get("id", "m"), m.get("type", "M1"), m["x"], m["y"], stage=stage))
        self.monster_anims = {}
        if CreatureAnimator is not None:
            kinds = {"M1": "biped", "M2": "quadruped", "M3": "floating"}
            for i, m in enumerate(self.monsters):
                kind = kinds.get(m.type, "biped")
                anchor = m.y + (40.0 if kind == "floating" else 80.0)
                spec = make_spec(kind, scale=0.9)
                self.monster_anims[m.id] = (
                    CreatureAnimator(spec, m.x + 20, anchor, seed=i * 5 + 1),
                    kind,
                )
        self.collected_fragments = set(self.game.state.get("fragments_collected", []))
        self._forgotten = 0
        self.transitioning = False
        self.card_timer = 2.0
        # props
        self.props = []
        for pr in self.level.get("props", []):
            self.props.append(Prop(pr.get("id", "p"), pr.get("type", "prop"), pr["x"], pr["y"], pr.get("spots")))
        self.font = pygame.font.SysFont(None, 24)
        self._card_font = pygame.font.SysFont(None, 40)
        self.dev = DevMode() if DevMode is not None else None
        self.player_motion = SecondaryMotion() if SecondaryMotion else None
        self.terrain_renderer = create_terrain_renderer(rng_seed=int(self.game.state.get("rng_seed", 0)))
        # Ported v7.1 world vista (authored 960x540, tiles scaled to v7).
        palette = str(self.level.get("biome_palette", ""))
        self.vista = Vista(
            seed=int(self.game.state.get("rng_seed", 0)),
            forest=palette in ("taiga", "mire", "labyrinth_taiga",
                               "labyrinth_mire", "fractured_grove"),
            size=(C.SCREEN_W, C.SCREEN_H),
        )
        # Ported obstacle system from v7.1 (moving platforms, traps, enemies, blocks).
        self.obstacles = ObstacleManager()
        try:
            stage = max(1, int(self.level.get("stage", 1)))
            constraints = GenConstraints(
                level_width=float(self.level.get("length_px", C.SCREEN_W)),
                level_height=float(C.SCREEN_H),
                spawn_x=float(self.spawn[0]),
                spawn_y=float(self.spawn[1]),
                floor_y=640.0,
                static_platforms=list(self.platforms),
            )
            generate_chapter_layout(self.obstacles, stage - 1, constraints)
            # Activate enemies so they can threaten the player (v7.1 leaves them idle).
            from noor.systems.obstacles import EnemyObstacle
            for obs in self.obstacles.obstacles:
                if isinstance(obs, EnemyObstacle):
                    obs.activate()
        except Exception:  # noqa: BLE001 - never let obstacles break the level
            self.obstacles = ObstacleManager()
        self.ambient = []
        if level_id == "procedural":
            self._spawn_ambient()
        self._spawn_creatures()

    def _spawn_creatures(self):
        """Place 3-6 deterministic generated creatures on platforms ahead."""
        if not CREATURES_AVAILABLE or ProceduralMonster is None:
            return
        stage = int(self.level.get("stage", 1))
        base = int(self.game.state.get("rng_seed", 0))
        rng = random.Random(
            base * 7919 + stage * 104729 + sum(ord(c) for c in self.level_id)
        )
        free = C.GLOBAL_ENTITY_CAP - len(self.monsters)
        count = min(rng.randint(3, 6), max(0, free))
        length = float(self.level.get("length_px", C.SCREEN_W))
        candidates = []
        for px, py, pw, _ph in self.platforms:
            if pw < 120:
                continue
            for frac in (0.25, 0.5, 0.75):
                x = px + pw * frac
                if self.spawn[0] + 300 < x < length - 100:
                    candidates.append((x, py))
        candidates.sort()
        if count <= 0 or not candidates:
            return
        picks = rng.sample(candidates, min(count, len(candidates)))
        for i, (x, py) in enumerate(picks):
            archetype = choose_archetype(stage, rng)
            plan = choose_body_plan(archetype, rng)
            size = choose_size(stage, rng)
            definition = spawn_definition(
                archetype, stage, 42 + base + i * 977, plan, size
            )
            monster = ProceduralMonster(
                f"proc{stage}_{i}", definition, x, py, stage
            )
            monster.y = py - monster.height
            self.monsters.append(monster)

    def _ground_at(self, x, anchor):
        tops = [py for px, py, pw, _ph in self.platforms if px <= x <= px + pw]
        if not tops:
            return None
        return min(tops, key=lambda ty: abs(ty - anchor))

    def _monster_state(self, monster):
        if monster.stun_timer > 0:
            return "hit"
        if monster.state == "chase":
            return "run"
        if monster.state == "patrol":
            return "walk"
        return "idle"

    def _spawn_ambient(self):
        """Three visual-only creatures so the procedural level shows the rigs."""
        if CreatureAnimator is None or draw_creature is None:
            return
        candidates = [p for p in self.platforms if p.w >= 220 and p.x > 500]
        if not candidates:
            return
        kinds = ("biped", "quadruped", "floating")
        colors = ((208, 198, 176), (188, 196, 170), (200, 214, 235))
        for i, kind in enumerate(kinds):
            frac = (0.25, 0.5, 0.75)[i]
            px, py, pw, _ph = candidates[min(int(len(candidates) * frac), len(candidates) - 1)]
            cx = px + pw * frac
            anchor_y = py - 110.0 if kind == "floating" else py
            spec = make_spec(kind, scale=0.9, color=colors[i])
            anim = CreatureAnimator(spec, cx, anchor_y, seed=i * 7 + 3)
            self.ambient.append({
                "kind": kind,
                "x": cx,
                "y": anchor_y,
                "vx": 26.0 + i * 4.0,
                "min_x": px + 40,
                "max_x": px + pw - 40,
                "ground": (lambda _x, gy=anchor_y: gy),
                "anim": anim,
            })

    def _update_ambient(self, dt):
        target = (self.player.x + self.player.width / 2, self.player.y + 20)
        for c in self.ambient:
            c["x"] += c["vx"] * dt
            if c["x"] < c["min_x"]:
                c["x"] = c["min_x"]
                c["vx"] = abs(c["vx"])
            elif c["x"] > c["max_x"]:
                c["x"] = c["max_x"]
                c["vx"] = -abs(c["vx"])
            grounded = c["kind"] != "floating"
            c["anim"].update(
                dt,
                x=c["x"],
                y=c["y"],
                vx=c["vx"],
                facing=1 if c["vx"] >= 0 else -1,
                state="walk",
                on_ground=grounded,
                ground_height=c["ground"] if grounded else None,
                head_target=target,
                reduce_motion=self.reduce_motion,
            )

    def handle_event(self, event):
        if self.dev is not None and self.dev.handle_event(event, self):
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a or event.key == pygame.K_LEFT:
                self.inp.left = True
            if event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                self.inp.right = True
            if event.key == pygame.K_SPACE:
                self.inp.jump_pressed = True
                self.inp.jump_held = True
            if event.key == pygame.K_e:
                self.inp.interact = True
            if event.key == pygame.K_f:
                self.inp.flare = True
            if event.key == pygame.K_c:
                self.inp.cover = True
                self.player.covering = True
            if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                self.inp.run = True
            if event.key == pygame.K_ESCAPE:
                from noor.scenes.pause import PauseScene
                self.game.scenes.push(PauseScene(self.game, self))
        if event.type == pygame.KEYUP:
            if event.key in (pygame.K_a, pygame.K_LEFT):
                self.inp.left = False
            if event.key in (pygame.K_d, pygame.K_RIGHT):
                self.inp.right = False
            if event.key == pygame.K_SPACE:
                self.inp.jump_held = False
            if event.key == pygame.K_c:
                self.inp.cover = False
                self.player.covering = False
            if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                self.inp.run = False

    def update(self, dt):
        if self.dev is not None:
            self.dev.update(dt, self)
        if self.card_timer > 0:
            self.card_timer -= dt
        stage = C.stage_index(self.level.get("stage", 1))
        speed_mult = C.SPEED_MULT[stage - 1]
        was_ground = self.player.on_ground
        # Update ported obstacles (moving platforms, traps, enemies) and feed
        # their current rects into the platform list used by player physics.
        try:
            self.obstacles.update(dt, (self.player.x + self.player.width / 2,
                                       self.player.y + self.player.height / 2))
        except Exception:  # noqa: BLE001
            pass
        base_rects = [pygame.Rect(int(p.x), int(p.y), int(p.w), int(p.h))
                      for p in self._base_platforms]
        moving_rects = []
        for r in self.obstacles.blocking_rects():
            # Moving platforms must not become impassable walls when they
            # overlap static geometry: drop them from collision so the player
            # can pass through instead of getting stuck.
            if any(r.colliderect(br) for br in base_rects):
                continue
            moving_rects.append(r)
        self.platforms = list(self._base_platforms) + [
            Platform(r.x, r.y, r.w, r.h) for r in moving_rects
        ]
        self.platform_reached = list(self._base_reached) + [
            True for _ in moving_rects
        ]
        for p in self.platforms:
            p.update(dt)
        self.player.update(dt, self.inp, self.platforms, speed_mult=speed_mult)
        # Contact damage from traps/enemies.
        try:
            pr = pygame.Rect(int(self.player.x), int(self.player.y),
                             self.player.width, self.player.height)
            for obs in self.obstacles.damaging():
                if obs.rect.colliderect(pr) and self.player.invuln <= 0:
                    self.sanity.apply("contact")
                    self.player.invuln = C.INVULN
                    self.audio.cue("contact")
                    kx, ky = getattr(obs, "knockback", (0.0, 0.0))
                    self.player.x += -60 if obs.rect.centerx < self.player.x else 60
                    self.player.vy = ky if ky else -120.0
                    break
        except Exception:  # noqa: BLE001
            pass
        if self.player_sprite.available():
            if self.player.covering:
                anim_state = "focus"
            elif not self.player.on_ground:
                anim_state = "jump"
            elif abs(self.player.vx) > 1.0:
                anim_state = "run" if self.player.running else "walk"
            else:
                anim_state = "idle"
            self.player_sprite.update(dt, anim_state, self.player.facing)
        if self.player_motion is not None:
            if self.reduce_motion:
                self.player_motion.x = 0.0
                self.player_motion.y = 0.0
                self.player_motion.vx = 0.0
                self.player_motion.vy = 0.0
            else:
                self.player_motion.update(dt, self.player.vx, self.player.vy, self.player.on_ground)
        self._update_ambient(dt)
        if was_ground and not self.player.on_ground and self.player.vy < 0:
            self.audio.cue("jump")
        elif not was_ground and self.player.on_ground:
            self.audio.cue("land")
        # interact fragments (once per id) — world objects sit on the surface,
        # so measure from the player's feet.
        feet_y = self.player.y + self.player.height
        if self.inp.interact:
            for fr in self.level.get("fragments", []):
                if fr["id"] in self.collected_fragments:
                    continue
                if abs(fr["x"] - self.player.x) < C.INTERACT_RANGE and abs(fr["y"] - feet_y) < C.INTERACT_RANGE:
                    self.fragments.collect(fr["id"])
                    self.collected_fragments.add(fr["id"])
                    self.game.state["fragments_collected"] = sorted(self.collected_fragments)
                    self.audio.cue("fragment")
                    break
        # checkpoint activation
        for cp in self.level.get("checkpoints", []):
            if (abs(cp["x"] - self.player.x) < C.INTERACT_RANGE
                    and abs(cp["y"] - feet_y) < C.INTERACT_RANGE
                    and self.checkpoint.active_id != cp["id"]):
                self.checkpoint.activate(cp["id"], (cp["x"], cp["y"]))
                self.game.state["checkpoint_id"] = cp["id"]
                self.audio.cue("checkpoint")
        # sanity update
        stage_progress = self.player.x / max(1, self.level.get("length_px", 1))
        self.sanity.update(dt, stage_progress=stage_progress, fragments=self.fragments)
        self.fragments.update(dt, sanity=self.sanity)
        if self.fragments.forgotten_count > self._forgotten:
            self._forgotten = self.fragments.forgotten_count
            self.audio.cue("forget")
        # clock
        self.clock.update(dt)
        forced = self.clock.forced_stage()
        if not self.transitioning and forced > stage:
            # Stage advance: regenerate level at next stage.
            self.game.state["stage"] = forced
            self._go_to_level("procedural")
            return
        if not self.transitioning and self.clock.is_final():
            self._go_to_level(None)
            return
        # glitch
        intensity = self.sanity.intensity()
        self.glitch.update(dt, stage=stage, intensity=intensity)
        # ambience follows sanity + stage
        self.audio.set_intensity(intensity, stage=stage)
        self.audio.update(dt)
        # director
        self.director.update(dt, player=self.player, camera=self.camera)
        fallen = [m.id for m in self.monsters if m.y > C.SCREEN_H + 400]
        dead = [m for m in self.monsters if getattr(m, "alive", True) is False and m.id not in fallen]
        fallen.extend([m.id for m in dead])
        if fallen:
            for mid in fallen:
                self.monster_anims.pop(mid, None)
            self.monsters = [m for m in self.monsters if m.id not in fallen]
        # Reproduction
        newborns = []
        for m in self.monsters:
            if hasattr(m, "should_reproduce") and m.should_reproduce(dt, self):
                rng = random.Random(m.definition.seed + len(self.monsters) * 1009)
                definition = spawn_definition(
                    m.archetype, stage, m.definition.seed + len(self.monsters) * 47,
                    m.body_plan, m.definition.size_class,
                )
                x = m.x + rng.uniform(-80, 80)
                child = ProceduralMonster(
                    f"proc{stage}_{len(self.monsters) + len(newborns)}",
                    definition, x, m.y, stage,
                )
                # Spawn child above parent to avoid visual overlap and falling
                # Find a safe y position that's not inside platforms
                safe_y = m.y - child.height * 0.8
                for p in self.platforms:
                    px, py, pw, ph = p
                    if (px < x + child.width and px + pw > x and 
                        py < safe_y + child.height and py + ph > safe_y):
                        # Child would spawn inside platform, move it above
                        safe_y = py - child.height
                        break
                child.y = safe_y
                newborns.append(child)
        if newborns:
            cap = C.GLOBAL_ENTITY_CAP - len(self.monsters)
            self.monsters.extend(newborns[:max(0, cap)])
        for m in self.monsters:
            stolen = m.update(dt, self.player, self.sanity, self.platforms, world=self)
            if stolen and hasattr(m, "archetype_name") and m.archetype_name == "scavenger":
                self.collected_fragments.add(stolen)
                self.game.state["fragments_collected"] = sorted(self.collected_fragments)
            # contact check
            mx, my, mw, mh = m.rect()
            px, py, pw, ph = self.player.rect()
            if (px < mx + mw and px + pw > mx and py < my + mh and py + ph > my
                    and self.player.invuln <= 0
                    and not (self.dev is not None and self.dev.god)):
                harmful = True
                heal_amount = 0.0
                if hasattr(m, "contact_damage"):
                    harmful = m.contact_damage(self.player)
                if hasattr(m, "contact_heal"):
                    heal_amount = m.contact_heal(self.player)
                if harmful:
                    # Trigger attack animation when creature damages player
                    if hasattr(m, "state"):
                        m.state = "attack"
                    self.sanity.apply("contact")
                    self.player.invuln = C.INVULN
                    self.audio.cue("contact")
                    # Knock the player away from the monster (horizontal +
                    # small vertical pop) instead of a fixed leftward shift.
                    mx_c = mx + mw / 2
                    px_c = px + pw / 2
                    knock = 80.0 if mx_c < px_c else -80.0
                    self.player.x += knock
                    self.player.vy = -150.0
                    self.player.on_ground = False
                    self.sanity.apply("heal", heal_amount)
                    self.player.invuln = C.INVULN * 0.5
                    self.audio.cue("checkpoint")
            entry = self.monster_anims.get(m.id)
            if entry is not None:
                anim, kind = entry
                anchor = m.y + (40.0 if kind == "floating" else 80.0)
                ground = None
                if kind != "floating":
                    ground = lambda x, a=anchor: self._ground_at(x, a)
                anim.update(
                    dt,
                    x=m.x + 20,
                    y=anchor,
                    vx=m.vx,
                    vy=m.vy,
                    facing=1 if m.vx > 0 else (-1 if m.vx < 0 else None),
                    state=self._monster_state(m),
                    on_ground=kind == "floating" or m.on_ground,
                    ground_height=ground,
                    head_target=(self.player.x + self.player.width / 2, self.player.y + 20),
                    reduce_motion=self.reduce_motion,
                )
            vocal = getattr(m, "pending_vocal", None)
            if vocal and hasattr(self.audio, "play_array"):
                self.audio.play_array(m.vocal(vocal), volume=0.45)
            footstep = getattr(m, "pending_footstep", None)
            if footstep and hasattr(self.audio, "cue"):
                self.audio.cue("land")
            if hasattr(m, "pending_footstep"):
                m.pending_footstep = None
        # camera
        self.camera.update(dt, (self.player.x + self.player.width / 2, self._camera_target_y))
        # reset frame inputs
        self.inp.reset_frame()
        # save state
        self.game.state["S"] = self.sanity.S
        self.game.state["cap"] = self.sanity.cap
        self.game.state["clock_seconds"] = self.clock.active_time
        # fall / death
        if self.player.y > C.SCREEN_H + 400:
            self._respawn()
            return
        # exit check — progression through zones or ending
        if not self.transitioning:
            for ex in self.level.get("exits", []):
                if self.player.x >= ex["x"]:
                    # If to_level is None, it's the final exit - trigger ending
                    if ex.get("to_level") is None:
                        self._go_to_level(None)  # Ending scene
                    else:
                        self._go_to_level(ex.get("to_level"))
                    return

    def _respawn(self):
        pos = self.checkpoint.respawn()
        self.player.x, self.player.y = pos
        self.player.vy = 0
        self.sanity.apply("death")
        self.audio.cue("death")
        self.game.state["deaths"] = self.game.state.get("deaths", 0) + 1
        self.game.state["S"] = self.sanity.S

    def _go_to_level(self, next_level):
        self.transitioning = True
        self.audio.cue("stage")
        self.game.state["level_id"] = next_level or "ending"
        self.game.save.save_progress(self.game.state)
        if next_level:
            self.game.scenes.replace(GameplayScene(self.game, next_level))
        else:
            from noor.scenes.ending import EndingScene
            self.game.scenes.replace(EndingScene(self.game))

    def start_exploration_mode(self):
        """Start the exploration mode with a comprehensive 15+ minute map."""
        # Update game state for exploration mode
        self.game.state["exploration_mode"] = True
        self.game.state["stage"] = 1
        self.game.state["seed"] = 42
        
        # Replace current scene with exploration scene
        exploration_scene = GameplayScene(self.game, "exploration")
        self.game.scenes.replace(exploration_scene)

    def _draw_vista(self, surface, foreground=False):
        """Blit the ported v7.1 vista; only the world moves with the camera."""
        t = pygame.time.get_ticks() / 1000.0
        if foreground:
            self.vista.draw_foreground(surface, self.camera.x)
            return
        # The backdrop is vertically fixed. The camera rests with the ground at
        # SCREEN_H/2 + half the player, so align the authored 445/540 horizon
        # once and never follow the vertical camera (that made the sky jump).
        rest_surface = C.SCREEN_H / 2 + self.player.height / 2
        y_offset = round(rest_surface - GROUND_LINE)
        self.vista.draw_background(surface, self.camera.x, t, y_offset)

    def draw(self, surface):
        stage = C.stage_index(self.level.get("stage", 1))
        pal = [(43, 42, 61), (31, 35, 48), (18, 20, 28), (7, 7, 10)]
        t = pygame.time.get_ticks() / 1000.0
        self._draw_vista(surface)
        overlay = pygame.Surface((C.SCREEN_W, C.SCREEN_H), pygame.SRCALPHA)
        overlay.fill((*pal[stage - 1], 40))
        surface.blit(overlay, (0, 0))
        self._draw_platforms(surface)
        self._draw_decorations(surface)

    def _draw_decorations(self, surface):
        """Draw decorative terrain elements (floating islands, rocks, etc.)."""
        if not hasattr(self, 'terrain_renderer'):
            return
        # Ported obstacles (moving platforms, traps, enemies, blocks).
        try:
            self.obstacles.draw(surface, self.camera.x, self.camera.y)
        except Exception:  # noqa: BLE001
            pass
        stage = C.stage_index(self.level.get("stage", 1))
        sanity = self.sanity.s_eff if hasattr(self.sanity, "s_eff") else 0
        visual_stage = 3 if sanity >= 75 else (2 if sanity >= 50 else (1 if sanity >= 25 else 0))
        
        # Draw platform-based decorations (fragments, props, monsters)
        for fr in self.level.get("fragments", []):
            if fr["id"] in self.collected_fragments:
                continue
            rx, ry = self.camera.apply((fr["x"], fr["y"]))
            pygame.draw.circle(surface, (255, 230, 170), (int(rx), int(ry)), 9)
        for pr in self.props:
            rx, ry = self.camera.apply((pr.x, pr.y))
            pygame.draw.circle(surface, (200, 180, 120), (int(rx), int(ry)), 8)
        for m in self.monsters:
            if hasattr(m, "renderer"):
                m.draw(surface, self.camera)
                continue
            entry = self.monster_anims.get(m.id)
            if entry is not None and draw_creature is not None:
                draw_creature(surface, entry[0], (-self.camera.x, -self.camera.y))
            else:
                rx, ry = self.camera.apply((m.x, m.y))
                pygame.draw.rect(surface, (60, 40, 50), (rx, ry, 40, 80))
        for c in self.ambient:
            draw_creature(surface, c["anim"], (-self.camera.x, -self.camera.y))
        
        # Player rendering
        mx, my = self.player_motion.offset() if self.player_motion else (0.0, 0.0)
        if self.player_sprite.available():
            frame, pivot = self.player_sprite.get_frame()
            feet_x = self.player.x + self.player.width / 2 + mx
            feet_y = self.player.y + self.player.height + my
            bx = feet_x - pivot[0]
            by = feet_y - frame.get_height()
            rx, ry = self.camera.apply((bx, by))
            surface.blit(frame, (rx, ry))
        else:
            rx, ry = self.camera.apply((self.player.x + mx, self.player.y + my))
            pygame.draw.rect(surface, (237, 227, 208), (rx, ry, self.player.width, self.player.height))
        self._draw_vista(surface, foreground=True)
        r = self.sanity.radius()
        cx, cy = self.camera.apply((self.player.x + self.player.width / 2, self.player.y + 20))
        # Rebuild the sanity vignette only when its radius changes; otherwise reuse.
        r_int = int(r)
        if getattr(self, "_sanity_r", None) != r_int:
            self._sanity_r = r_int
            self._sanity_surf = pygame.Surface((r_int * 2, r_int * 2), pygame.SRCALPHA)
            pygame.draw.circle(self._sanity_surf, (255, 210, 122, 30), (r_int, r_int), r_int)
        surface.blit(self._sanity_surf, (cx - r_int, cy - r_int))
        t = self.font.render(f"S:{self.sanity.s_eff:.0f} R:{r:.0f} stage:{stage}", True, (230, 220, 200))
        surface.blit(t, (10, 10))
        bar_w, bar_h = 180, 10
        bx, by = 10, 50
        pygame.draw.rect(surface, (40, 40, 50), (bx, by, bar_w, bar_h))
        pygame.draw.rect(surface, (255, 210, 122), (bx, by, int(bar_w * (self.sanity.s_eff / 100.0)), bar_h))
        by2 = by + bar_h + 6
        pygame.draw.rect(surface, (40, 40, 50), (bx, by2, bar_w, bar_h))
        pygame.draw.rect(surface, (120, 200, 120), (bx, by2, int(bar_w * (self.player.stamina / Player.STAMINA_MAX)), bar_h))
        x = 10
        for sl in self.fragments.slots:
            pygame.draw.rect(surface, (200, 180, 120), (x, 30, 12, 12))
            x += 16
        if self.card_timer > 0:
            name = self.game.i18n.t(f"level.{self.level_id}")
            t = self._card_font.render(name, True, (235, 225, 205))
            surface.blit(t, (C.SCREEN_W // 2 - t.get_width() // 2, 120))
        if apply_lighting is not None:
            apply_lighting(surface, pygame.time.get_ticks() / 1000.0)
        if self.dev is not None:
            self.dev.draw(surface, self)

    def _draw_platforms(self, surface):
        """Draw all platforms using terrain assets."""
        stage = C.stage_index(self.level.get("stage", 1))
        sanity = self.sanity.s_eff if hasattr(self.sanity, "s_eff") else 0
        tiles = self.level.get("tiles")
        if tiles:
            from noor.gfx.materials import biome_material
            self.terrain_renderer.material = biome_material(
                str(self.level.get("biome_palette", "")))
            self.terrain_renderer.draw_world_terrain(surface, self.camera, tiles)
            # Floating ledges (platformer platforms) drawn on top of the ground.
            from noor.gfx.world import islands
            for i, p in enumerate(self.floating_platforms):
                rx, ry = self.camera.apply((p.x, p.y))
                if rx > C.SCREEN_W or rx + p.w < 0:
                    continue
                if not getattr(p, "is_solid", True):
                    # broken: draw a faint ghost
                    ghost = pygame.Surface((int(p.w), int(p.h)), pygame.SRCALPHA)
                    ghost.fill((80, 60, 50, 60))
                    surface.blit(ghost, (rx, ry))
                    continue
                art = islands.ledge_sprite(int(p.w), int(p.h), int(p.x) // 80 % 2)
                if art is not None:
                    pygame.draw.rect(surface, islands.ROCK, (rx, ry, p.w, p.h))
                    surface.blit(art, (rx, ry))
                pygame.draw.line(surface, islands.RIM, (rx, ry), (rx + p.w - 1, ry), 3)
                # crack indicator
                cp = getattr(p, "crack_progress", 0.0)
                if cp > 0:
                    # draw crack lines proportional to progress
                    for k in range(1, int(cp * 4) + 1):
                        cx = rx + int(p.w * k / 5)
                        pygame.draw.line(surface, (220, 180, 120), (cx, ry), (cx + 4, ry + int(p.h)), 1)
                reached = self.floating_reached[i] if i < len(self.floating_reached) else True
                marker = (80, 200, 120) if reached else (220, 80, 80)
                pygame.draw.rect(surface, marker, (rx + 4, ry + 4, 6, 6))
                # Type indicator: bouncy (blue) / conveyor (amber).
                if getattr(p, "bouncy", False):
                    pygame.draw.rect(surface, (100, 160, 230), (rx + 12, ry + 4, 6, 6))
                if getattr(p, "conveyor_speed", 0.0):
                    pygame.draw.rect(surface, (230, 180, 80), (rx + 20, ry + 4, 6, 6))
            return
        for (x, y, w, h) in self.platforms:
            # Need to get platform type and island variant from level data
            ptype = "solid"
            island = None
            for p in self.level.get("platforms", []):
                if p["x"] == x and p["y"] == y and p["w"] == w:
                    ptype = p.get("type", "solid")
                    island = p.get("island")
                    break
            self.terrain_renderer.draw_platform(
                surface, self.camera, x, y, w, h, ptype, stage, sanity, island
            )
