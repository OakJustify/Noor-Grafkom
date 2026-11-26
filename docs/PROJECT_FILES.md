# NÜR Project — File & Module Documentation

> **Generated for presentation: FR-08 (pycairo asset generation) + full project map**

---

## 1. Project Root & Configuration

| File | Purpose | Library |
|------|---------|---------|
| `requirements-nur.txt` | Python dependencies (runtime + dev) | — |
| `README.md` | Project overview, run instructions | — |
| `pytest.ini` | Test configuration | pytest |
| `.gitignore` | Git exclusions | — |
| `docs/02-requirement.md` | Functional requirements (FR-01..FR-13) | — |
| `docs/04-design.md` | Architectural design, module diagram | — |
| `docs/06-test-plan.md` | Test strategy & acceptance criteria | — |

---

## 2. Entry Points

| File | Purpose | Library |
|------|---------|---------|
| `src/play_nur.py` | **Main entry point** — `python -m nur_game` or `python src/play_nur.py` | pygame-ce, pymunk |
| `src/nur_game/__main__.py` | Package entry (`python -m nur_game`) | — |

---

## 3. Core Game (`src/nur_game/`)

### 3.1 Configuration & Constants

| File | Purpose | Library |
|------|---------|---------|
| `config.py` | Global constants: `SIZE=(960,540)`, `SEED=42`, paths, colors, physics params | — |
| `engine/constants.py` | Engine-specific constants (layers, z-indices, tags) | — |

### 3.2 Game State & Controllers

| File | Purpose | Library |
|------|---------|---------|
| `state.py` | `GameState` enum, global flags, save/load keys | — |
| `game/controller.py` | Main game loop, state machine, system orchestration | pygame-ce |
| `game/persistence.py` | Save/load JSON (player progress, flags, inventory) | json |
| `game/presentation.py` | Frame composition, layer ordering, transition effects | pygame-ce |
| `game/cli.py` | CLI args (`--skip-intro`, `--debug`, `--benchmark`) | argparse |

### 3.3 Physics & World

| File | Purpose | Library |
|------|---------|---------|
| `physics.py` | Pymunk space setup, collision types, collision handlers | pymunk |
| `engine/world.py` | World bounds, camera, coordinate transforms | pymunk, pygame-ce |
| `geometry.py` | Vector math helpers, AABB, raycast, shape utilities | math, pymunk |

### 3.4 Player & Movement

| File | Purpose | Library |
|------|---------|---------|
| `player.py` *(not found — likely in `engine/world.py` or `game/controller.py`)* | Player entity, input handling, movement physics | pymunk |
| `engine/controls.py` | Input mapping, key bindings, action buffer | pygame-ce |

### 3.5 Level & Progression

| File | Purpose | Library |
|------|---------|---------|
| `levels.py` | Level definitions, spawn points, exit conditions | — |
| `journey.py` | Journey/act structure, phase transitions, narrative beats | — |
| `continuum.py` | Continuum mode (endless), difficulty scaling | — |
| `spawn/director.py` | Spawn director — waves, threat budget, pacing | random |
| `spawn/spawner.py` | Entity spawning logic, pool management | — |
| `spawn/threats.py` | Threat definitions (enemy types, weights) | — |
| `spawn/config.py` | Spawn parameters per level/phase | — |
| `spawn_manager/manager.py` | Runtime spawn manager, active entity tracking | — |
| `spawn_manager/types.py` | Spawn type enums, data classes | — |

### 3.6 Entities: Monsters, Bosses, Hazards

| File | Purpose | Library |
|------|---------|---------|
| `monsters/monsters.py` | Monster AI, behaviors, state machines | pymunk, random |
| `monsters/designs.py` | Monster visual/data specs (HP, speed, attack patterns) | — |
| `boss.py` | Boss encounter logic, phases, arena | pymunk |
| `hazards.py` | Environmental hazards (spikes, fire, void zones) | pymunk |
| `obstacles/__init__.py` | Obstacle base classes, collision filtering | pymunk |
| `platforms/__init__.py` | Moving/breaking platforms, one-ways | pymunk |
| `refuges.py` | Safe zones, save points, healing areas | pymunk |
| `scenery.py` | Decorative non-collision scenery | — |
| `environments.py` | Environment themes, palette per zone | — |
| `vistas.py` | Background vistas, parallax layers (data) | — |
| `materials.py` | Surface materials (friction, restitution, sound) | — |

### 3.7 Puzzles & Quests

| File | Purpose | Library |
|------|---------|---------|
| `puzzles/base.py` | Puzzle base class, state, validation | — |
| `puzzles/catalog.py` | Puzzle registry, factory | — |
| `puzzles/manager.py` | Active puzzle tracking, progress | — |
| `puzzles/registry.py` | Puzzle type registration | — |
| `puzzles/specs/catalog.py` | Puzzle spec definitions (data-driven) | — |
| `puzzles/components/components.py` | Reusable puzzle components (switches, pressure plates) | pymunk |
| `quests.py` | Quest log, objectives, rewards | — |

### 3.8 Sanity & Narrative Systems

| File | Purpose | Library |
|------|---------|---------|
| `sanity/state.py` | Sanity meter, thresholds, effects | — |
| `sanity/core.py` | Sanity mechanics, drain/recovery | — |
| `sanity/effects.py` | Visual/audio sanity effects (hallucinations) | pygame-ce |
| `sanity/phantoms.py` | Phantom enemies spawned by low sanity | pymunk |
| `sanity/projection.py` | Memory projection system (flashbacks) | — |
| `story.py` | Cutscene data, dialogue, ending keys | — |
| `illustration.py` | Legacy illustration rendering (pygame) | pygame-ce |

### 3.9 Wisp & Light

| File | Purpose | Library |
|------|---------|---------|
| `wisp.py` | Wisp companion entity, AI, light source | pymunk |
| `generate_wisp.py` | Procedural wisp sprite generation | pygame-ce |
| `light.py` | Dynamic light system (2D), shadow casting | pygame-ce, math |

### 3.10 Audio & Soundscape

| File | Purpose | Library |
|------|---------|---------|
| `audio/synthesis.py` | Procedural sound synthesis (oscillators, envelopes) | numpy, scipy |
| `audio/player.py` | Audio playback, channels, spatial audio | pygame-ce.mixer |
| `audio/__init__.py` | Audio system init, global mixer | pygame-ce.mixer |
| `foley.py` | Footstep/material sound mapping | — |
| `music.py` | Adaptive music layers, crossfade | pygame-ce.mixer |
| `soundscape.py` | Ambient layers, reverb zones | pygame-ce.mixer |

### 3.11 UI (Game/UI)

| File | Purpose | Library |
|------|---------|---------|
| `game/ui/theme.py` | Color palette, fonts, spacing tokens | pygame-ce |
| `game/ui/layout.py` | Layout engine (flex/grid), responsive | pygame-ce |
| `game/ui/panels.py` | Panel containers (inventory, map, journal) | pygame-ce |
| `game/ui/menu.py` | Menu screens (pause, settings, main) | pygame-ce |
| `game/ui/overlay.py` | HUD overlay (sanity, health, wisp meter) | pygame-ce |
| `game/ui/chrome.py` | Window chrome, borders, transitions | pygame-ce |
| `game/ui/icons.py` | Icon registry, procedural icons | pygame-ce |
| `game/ui/ink.py` | Ink-style drawing helpers (brush strokes) | pygame-ce |
| `game/ui/paper.py` | Paper texture, vignette, scanlines | pygame-ce |
| `game/ui/texture.py` | Procedural texture generation (UI) | pygame-ce |
| `game/finale.py` | Ending sequence playback, credits | pygame-ce |

### 3.12 Asset Generation (FR-08: **pycairo**)

| File | Purpose | Library |
|------|---------|---------|
| `generate_assets.py` | **Entry point** — generates 4 ending illustrations | — |
| `art/cairo_renderer.py` | **FR-08 implementation** — deterministic vector illustrations via pycairo | **pycairo** |
| `art/core.py` | Shared art utilities, color palette, draw helpers | pygame-ce |
| `art/legacy.py` | Legacy pygame-based asset generators (kept for reference) | pygame-ce |

#### `art/cairo_renderer.py` — Detail
| Function/Class | Description |
|----------------|-------------|
| `RenderContext` | Wraps `cairo.ImageSurface` + `cairo.Context` with helpers: `fill_background`, `draw_rect`, `draw_circle`, `draw_ellipse`, `draw_line`, `draw_radial_glow`, `draw_linear_gradient`, `noise_texture`, `vignette` |
| `render_frame_warmth` | Ending 1: Hearth scene — paper rectangle, chair, ember glow (radial gradient) |
| `render_frame_fractured` | Ending 2: Three fractured frames, central lens, shadow figures |
| `render_frame_labyrinth` | Ending 3: Corridor maze, memory beacons |
| `render_frame_end` | Ending 4: Book cover, fading spine glow, final ember |
| `RENDERERS` | Registry: `{key: renderer_fn}` for `"warmth"`, `"fractured"`, `"labyrinth"`, `"end"` |
| `generate_all(output_dir)` | Renders all 4 frames → PNG via `surface.write_to_png()` |

**Output:** `assets/nur/cutscene/{warmth,fractured,labyrinth,end}.png` (960×540)

---

## 4. Shader System (`src/shaders/`) — OpenGL/GLSL (not pycairo)

| File | Purpose | Library |
|------|---------|---------|
| `core.py` | `ShaderProgram`, `ShaderRegistry`, `UniformSpec` — base infrastructure | **PyOpenGL** |
| `lighting.py` | `PointLight`, `LightingSystem` — deferred 2D lighting, normal maps | PyOpenGL, GLSL |
| `parallax.py` | `ParallaxLayer`, `ParallaxSystem` — multi-layer depth, camera offset | PyOpenGL, GLSL |
| `effects.py` | `EffectChain` — bloom, CRT, vignette, color grading (post-process) | PyOpenGL, GLSL |
| `particles.py` | `ParticleSystem`, `ParticleEmitterConfig` — GPU instanced particles | PyOpenGL, GLSL |
| `__init__.py` | Unified exports for all shader modules | — |

> **Note:** Shaders use **PyOpenGL + GLSL** (GPU). They are separate from pycairo (CPU vector graphics).

---

## 5. Scripts (`src/scripts/`)

| File | Purpose | Library |
|------|---------|---------|
| `generate_content.py` | Bulk asset/content generation runner | pygame-ce, pycairo |
| `validate_content.py` | Asset validation (dimensions, format, naming) | PIL/pillow |
| `capture_*.py` | Screenshot/video capture for docs/trailers | pygame-ce |
| `playtest_*.py` | Automated playtest runners | pytest, pygame-ce |
| `verify_v4.py` | Version 4 verification checklist | — |

---

## 6. Tests (`tests/`)

| File | Purpose | Library |
|------|---------|---------|
| `test_*.py` | Unit/integration tests per module | pytest |

---

## 7. Assets (`assets/`)

| Path | Content | Generated By |
|------|---------|--------------|
| `assets/nur/cutscene/*.png` | 4 ending illustrations (960×540) | `art/cairo_renderer.py` (pycairo) |
| `assets/nur/audio/*.wav` | Procedural SFX/music stems | `audio/synthesis.py` |
| `assets/nur/sprites/` | Sprite sheets (legacy pygame) | `art/legacy.py` / `generate_wisp.py` |

---

## 8. Library Summary

| Library | Role | Where Used |
|---------|------|------------|
| **pycairo** | **FR-08** — deterministic vector illustration rendering (CPU) | `art/cairo_renderer.py`, `generate_assets.py` |
| **pygame-ce** | Main game loop, rendering, input, audio playback | Entire game runtime (`game/`, `engine/`, `audio/player.py`, UI) |
| **pymunk** | 2D physics (rigid bodies, collisions, constraints) | `physics.py`, entities, puzzles, platforms |
| **numpy** | Audio synthesis (waveforms, FFT), procedural math | `audio/synthesis.py` |
| **scipy** | Signal processing (filters, envelopes) | `audio/synthesis.py` |
| **PyOpenGL** | GPU shader pipeline (lighting, parallax, effects, particles) | `src/shaders/` |
| **pytest** | Testing framework | `tests/`, `scripts/playtest_*.py` |
| **PIL/pillow** | Asset validation, image inspection | `scripts/validate_content.py` |

---

## 9. FR-08 Compliance Checklist

| Requirement | Status | File |
|-------------|--------|------|
| Game assets rendered with pycairo | ✅ **Done** | `art/cairo_renderer.py` |
| Deterministic output (fixed seed) | ✅ **Done** | `config.SEED=42` + `random.Random(seed)` |
| 4 ending illustrations generated | ✅ **Done** | `warmth.png`, `fractured.png`, `labyrinth.png`, `end.png` |
| Resolution-independent vector approach | ✅ **Done** | cairo paths, gradients, patterns |
| Output as PNG via `surface.write_to_png()` | ✅ **Done** | `RenderContext.save_png()` |
| pycairo in requirements | ✅ **Done** | `requirements-nur.txt` line 6 |

---

## 10. Quick Run Commands

```bash
# Install deps (includes pycairo)
pip install -r requirements-nur.txt

# Generate ending illustrations (FR-08)
python -m nur_game.generate_assets
# → assets/nur/cutscene/{warmth,fractured,labyrinth,end}.png

# Run game
python -m nur_game
# or
python src/play_nur.py

# Run tests
pytest
```

---

*Document generated from source inspection — reflects v4 state.*