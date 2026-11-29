# 05 — Specifications

This document specifies, in detail, how each part, feature, or capability of the **Noor** project must behave. It bridges the requirements in `02-requirements.md` with the architecture in `03-architecture.md` and the design in `04-design.md`.

**Principle.** This document describes *behavior*, not *implementation*. It does not explain how the programmer should write code. Detailed code architecture belongs to `03-architecture.md`; visual and UX design belongs to `04-design.md`; test scenarios belong to `07-testing.md`.

**Sources merged into this document.**
- The NUR v4 technical specification (`# NUR v4 · revised architecture` notes and the `05 — Spesifikasi teknis` contract) provides all concrete values, thresholds, and contracts.
- The puzzle mechanics reference (`⚙️ Interaksi Fisik & Mekanisme`) provides the vocabulary and taxonomy used to describe the puzzle catalog.
- The `05-specifications.md` template provides the five-section structure.

Where the NUR v4 notes and the technical contract disagree, the technical contract (`05 — Spesifikasi teknis`) wins. Values marked *proposed* are inferred from the puzzle mechanics reference and must be confirmed against `assets/content/puzzles/schema.json`.

---

## 1. Functional Specifications

### 1.1 Environment and Dependencies

Official versions live in `requirements-nur.txt`. Recommended Python is **3.14**.

| Package | Range |
|---|---|
| `pygame-ce` | ≥2.5, <3 |
| `pymunk` | ≥7, <8 |
| `numpy` | ≥2.2, <3 |
| `scipy` | ≥1.15, <2 |
| `pytest` | ≥8, <10 |

`pycairo` is used to draw main vector assets during the generation process. The tested development environment uses `pygame-ce 2.5.8`, SDL 2.32.10, Python 3.14.9. Stable target is **60 FPS** at **960×540** (`config.SIZE`, `config.FPS`).

### 1.2 Structure and Paths

```text
v4/
├── assets/          # fonts, nur (audio/cutscene/sprites, CREDITS), content (JSON)
├── docs/            # documentation and verification evidence
├── src/
│   ├── nur_game/    # game package; config.ROOT = parents[2]
│   ├── scripts/     # generators, validators, playtest, capture
│   └── play_nur.py  # launcher
└── tests/
    ├── nur/         # room-based v3 contract (baseline_game)
    └── v4/          # continuous controller + content catalog
```

All paths originate from `src/nur_game/config.py` (`ROOT`, `CONTENT_DIR`, `AUDIO_DIR`, `CUTSCENE_DIR`, `FONT_DIR`, `SAVE_PATH`). Modules must not use paths relative to the working directory. `pytest.ini` sets `pythonpath = src` and `testpaths = tests`.

### 1.3 World and Simulation

- 17 regions, total **61,720 px**, assembled by `continuum.py` into one Pymunk space.
- Each connector adds a **720 px road**, an optional lookout, and one machine.
- Player, crates, rope, gates, and perception platforms share one space; region crossing only changes the **narrative address**.
- Perception **Q** is edge-triggered and global; platform colliders follow the active perception.
- Motion parameters: `WALK_SPEED 190`, `RUN_SPEED 300`, `STAMINA_DRAIN 0.26`, walking recovery 0.08/s, idle recovery 0.16/s, delay 0.9 s, restart 0.30.
- Light: `LIGHT_STEP 0.25`, `LIGHT_DECAY_PER_SECOND 0.00028`, `LIGHT_FLOOR 0.045`.
- `THREAT_TELEGRAPH 1.0`; boss arena at `BOSS_ARENA_ROOM` (the last region); seed `0x4E00` ("NÜ").

### 1.4 Four Depth Layers

| Layer | Contents | Camera multiplier |
|---|---|---:|
| **1** | Solid near posts, foliage, overhead lines | 1.12 |
| **2** | Terrain, puzzles, machines, crates/rope, player, monsters, wick stations | 1 |
| **3** | Small tables, chairs, pots, crates, saplings; connected silhouettes ≤120 px | .82 |
| **4** | Large houses, hills, distant trees/forest, water | .12 |

Painting runs in **reverse order**. Visual depth comes from scale, value contrast, overlap, and parallax — not from making objects translucent. Solid interiors are opaque; antialiased contours and empty spaces still have alpha. Large-scale hill endpoints use global coordinates to avoid tile discontinuities.

### 1.5 Lethal Environmental Machinery

`hazards.py` authors **16 machines** along the playable road, rotating **five types**.

- **Presser** — ground button triggers .48 s warning, .14 s downward sweep, .55 s hold, .85 s retraction, 1.5 s cooldown.
- **Spikes** — fatal contact with the bed; jump with actual takeoff/landing space.
- **Steam** — 4.8 s cycle with a visible warning before its lethal column.
- **Falling beam** — same fall cycle, also triggered by a red tripwire.
- **Pendulum** — periodic circle collision at the rendered bob position.

Render and collision share machine coordinates and poses. Falling slabs use **swept collision** to prevent tunnelling. Machines kill while the lantern is carried: possession protects against monsters, not physical iron, saws, or falling.

### 1.6 Progressive Encounters

`EncounterDirector` places **eight potential kinds** in each region (**136 total**). Kinds unlock cumulatively by **elapsed gameplay OR fading charge**.

| Form | Time | Charge |
|---|---:|---:|
| PENYAPU | 10 s | ≤.85 |
| PELANGKAH | 45 s | ≤.72 |
| LONCENG KOSONG | 90 s | ≤.60 |
| SERIBU KAKI | 150 s | ≤.48 |
| SAYAP RETAK | 210 s | ≤.36 |
| PEMBURU | 285 s | ≤.26 |
| AKAR BERGERAK | 360 s | ≤.18 |
| RODA MATA | 450 s | ≤.10 |

Different opaque silhouettes, frame cycles, scales, and attack speeds distinguish ground, aerial, lunging, and rooted forms. Only nearby encounters update or draw; inactive remote creatures clear attack state. Refilling does not erase unlocks. Save data retains unlocks and elapsed play time.

**Carried-lantern immunity holds at any charge, including zero.** A placed lit lantern additionally protects inside its radius. Outside protection, creatures telegraph for **1.2 s** before a short pursuit. Retrieving the lantern cancels attacks.

### 1.7 Wick Stations, Darkness, Audio, and Saving

`RefugeBook` contains visited stations, collected ribbons, and deposits — **no characters or dialogue**. `E` immediately kindles a station once, replenishes a portion of stamina, unlocks glide, and optionally deposits a ribbon. Inward lines are labelled `NUR · DALAM HATI`. Ribbons require actually climbing the lookout.

`LivingLantern` drains **.00065 charge/s**, plus **.018/s** during focus. Milestones lower capacity toward **.16** over 72 steps; capacity is not a current-charge floor. Pause and journal stop gameplay and drain. At zero, `E` obtains reserve kindling and returns to the last station inside the same world. No memory test is required to recover.

Six eight-frame player sets distinguish idle, walk, run, jump, glide, and focus. `Soundscape` mixes original music/foley and synthetic wind/drone/breath layers at light-dependent gains; `M` mutes continuous channels and one-shots. There is no recorded speech or downloaded game soundtrack.

`LocalFinale` adapts the retained NUR final encounter to global coordinates. The ending shows **NUR and an unattended flame**, without NPC artwork. This narrative does not claim an illness is defeated or cured by completing a journey.

### 1.8 Puzzle Framework

`assets/content/puzzles/puzzle_catalog.json` contains **26 puzzles** in **12 categories**, minimum 2 per category. The schema `schema.json` uses JSON Schema 2020-12 (a subset checkable with stdlib).

Each entry has these mandatory fields and rules:

| Field | Rule |
|---|---|
| `id` | `^puzzle_[0-9]{3}$` |
| `name` | ≥3 characters |
| `category` | one of the 12 categories |
| `difficulty` | integer 1–5 |
| `description` | ≥20 characters |
| `requiredComponents` | ≥1 unique name; must exist in registry F4 |
| `prefabDependencies` | ≥1 reference; `Platform_*` / `Obstacle_*` must exist in the library |
| `variantParams` | object, ≥2 keys |
| `unlockCondition`, `failureState` | ≥5 characters |
| `timeLimit` | 0 (no limit) or ≤60 seconds |

The implementation registry is `nur_game.puzzles.COMPONENT_CLASSES` with **22 components**: GateLock, ColorCycler, SigilDetector, SequenceMemory, PressurePlate, PatternMatch, WeightBalance, TimeEcho, ShadowAligner, TimingWindow, SoundTrigger, MirrorReflector, SymbolDecoder, RoomRotator, FuelTrade, WaterLevel, WindCurrent, MemoryPalace, LaserGrid, PerspectiveShift, SoundMemory, EnvironmentalCombo. `PuzzleManager.generate_from_spec()` must be able to build every catalog entry.

### 1.9 Content Generation (Platforms and Obstacles)

Source of truth is `src/scripts/generate_content.py`. Output lives in `assets/content/`; do not edit generated files directly.

| Unity contract | JSON field |
|---|---|
| `Platform_X_Y.prefab` | `assets/content/platforms/generated/Platform_X_Y.json` |
| `Obstacle_X_Y.prefab` | `assets/content/obstacles/generated/Obstacle_X_Y.json` |
| `BoxCollider2D` | `collider` / `colliders[]` containing `type`, `rect [x,y,w,h]`, `isTrigger: false` |
| Tags & layers | `tag`, `layer {name, index}` — 7 `Standable`, 8 `Obstacle` |
| `PlatformData` | `platformData {id, platformType, maxStandAngle: 45, isStable: true, creakSound}` |
| `ObstacleData` | `obstacleData {obstacleType, trippingChance, noiseLevel, canBeCleared, clearTime}` |
| Visual bounds | `visual.bounds`, `silhouette`, `palette`, `details` |

Rect coordinates are local to the prefab's bottom-left corner, in meter-like units. Platform colliders must match `visual.standableSurface` exactly. Obstacle colliders are adjacent and must not overlap. Counts: **33 platforms** (10 categories) and **32 obstacles** (10 categories). Names are listed in `PLATFORM_LIBRARY.md` and `OBSTACLE_LIBRARY.md`.

### 1.10 Systems F1–F4

| ID | Module | Contract |
|---|---|---|
| F1 | `monsters.py`, `encounters.py` | Bilateral animation and Patrol → Detect → Flee → Return state |
| F2 | `spawn_manager/` | Dynamic spawn/pool, maximum 8 candidates per region |
| F3 | `sanity/`, `hallucinations/` | Sanity, render-only hallucinations, H key, HUD, save/load |
| F4 | `puzzles/` | Framework and 22 components for the authored catalog. The current campaign uses the memory plans in `journey.py`; retired puzzle progress is preserved as checkpoint data without running the retired overlay. |

Modules F2–F4 are packages with one file per responsibility; all public names are still imported from `nur_game.<name>` (e.g. `from nur_game.puzzles import COMPONENT_CLASSES`). Old aliases `puzzle_components.py` and `puzzle_manager.py` are removed because they are unused.

### 1.11 Checkpoint

`SAVE_PATH = saves/nur-v4-short.json`, separate from the long v4 route. State saved: the campaign identifier, global position, difficulty, puzzles, perception, moved crates, upkeep, ribbons, stamina, lantern placement, sanity, and finale progress. `--no-save` disables all writes.

### 1.12 Interface and Menus

The interface is a warm-paper system (Alegreya/Carlito, cream sheets, ink, brass) with the following states: `menu`, `difficulty`, `settings`, `playing`, `paused`, `pause_settings`, `journal`, `ending`.

- **Main menu** — Mulai perjalanan, Lanjutkan, Kesulitan, Pengaturan, Keluar. Mouse hover and click work; `↑`/`↓` and `Enter` work; `Esc` quits from the menu.
- **New journey** — choosing Mulai opens the difficulty screen, then starts at region 1 with the chosen difficulty. Choosing Kesulitan from the menu only changes the setting and returns to the menu.
- **Difficulty** — mudah / sedang / sulit, selected with `←`/`→` or the mouse, applied immediately. Factors: 0.7 / 1.0 / 1.4 on `LivingLantern.difficulty_multiplier` and `Stamina.drain_scale`.
- **Settings** — sound toggle (Nyala/Mati) and Kembali, reachable from the main menu and from pause. Sound is global: `M` toggles it in any screen.
- **Pause** — `Esc` opens it; Lanjutkan, Pengaturan, Ulangi ruangan, Menu utama. `R` retries, `S` opens pause settings, `Q` returns to the menu. Gameplay, lantern drain and stamina drain are suspended.
- **Journal** — `J` opens the paper atlas; `←`/`→` pages; `J` or `Esc` closes.
- **Layout contract** — clickable rectangles are defined once in `game/ui/layout.py` and shared by rendering and input, so mouse and keyboard always target the same rows.
- **Checkpoint** — the selected difficulty is saved with the v4 checkpoint and applied after `load_save()`.

---

## 2. Input & Output Specifications

### 2.1 Player Input

| Input | Behavior |
|---|---|
| Directional movement | Move player at `WALK_SPEED` (190) or `RUN_SPEED` (300) |
| Run | Drains stamina at `STAMINA_DRAIN` (0.26) |
| Jump | Jump if contact state permits |
| `E` | Kindle a wick station once; retrieve reserve kindling at zero charge |
| `Q` | Edge-triggered toggle of global perception |
| `H` | Toggle hallucinations (F3) |
| `J` | Open/close the atlas journal; `←`/`→` pages while open |
| `M` | Mute continuous audio channels and one-shots |
| `Esc` / pause | Pause gameplay and drain; from the menu it quits, from the journal it closes |
| Mouse | Hover highlights a menu row; left click activates it (menu, difficulty, settings, pause, pause settings) |
| `↑`/`↓` or `←`/`→` + `Enter` | Keyboard menu navigation and activation |
| `--no-save` (CLI) | Disable all save writes |
| `--headless`, `--frames N`, `--mute`, `--report PATH` (CLI) | Headless run controls (see 2.4) |

### 2.2 Content JSON

Platform and obstacle entries follow the field mapping in section 1.9. All `rect` values are `[x, y, w, h]`, `isTrigger` is always `false`, and `tag` and `layer.name` / `layer.index` must come from the layer contract in section 3.6.

### 2.3 Puzzle Entry

Puzzle entries follow the schema in section 1.8. Every `prefabDependencies` reference must resolve to an existing `Platform_*` or `Obstacle_*` entry in the libraries. Every `requiredComponents` name must resolve to a `COMPONENT_CLASSES` key.

### 2.4 Command-Line Input and Output

Validation commands and their outputs:

```bash
.venv-nur/bin/python src/scripts/generate_content.py
.venv-nur/bin/python src/scripts/validate_content.py
.venv-nur/bin/python -m pytest -q
.venv-nur/bin/python src/play_nur.py --headless --frames 120 --no-save --mute --report docs/verification/smoke.json
```

- `generate_content.py` writes JSON to `assets/content/`.
- `validate_content.py` exits non-zero on any schema or reference failure.
- `pytest -q` runs the test suite; tests use temporary save paths.
- `play_nur.py` with `--report PATH` writes a smoke report to the given path.

### 2.5 Save File

`SAVE_PATH` is `saves/nur-v4-short.json`. The short route requires `campaign: "short"` because region IDs and global coordinates differ from the old route. `saves/nur-v4.json` remains intact and is not loaded or migrated. Difficulty is `easy`, `medium`, or `hard`. Pilots use `persist=False`.

---

## 3. Rules & Validation

### 3.1 Movement and Stamina

- Player moves at `WALK_SPEED` or `RUN_SPEED`; running drains stamina at `STAMINA_DRAIN`.
- Stamina regenerates at 0.08/s while walking, 0.16/s while idle, with a **0.9 s delay** before regeneration starts and a **0.30 s restart** after regeneration stops.
- Jump is only permitted when contact state allows it. Retry clears contact and jump state.

### 3.2 Light

- `LIGHT_STEP` is 0.25; each step is discrete.
- Charge decays at `LIGHT_DECAY_PER_SECOND` (0.00028) plus focus drain (0.018/s during focus).
- `LIGHT_FLOOR` is 0.045; capacity cannot fall below this floor.
- At zero charge, the composed world is **completely black**; UI recovery instructions are drawn afterward.
- `E` at zero charge returns the player to the last wick station inside the same world.

### 3.3 Encounters

- Unlock is cumulative by elapsed time **or** fading charge, using the thresholds in section 1.6.
- Refilling does not erase unlocks.
- Carried-lantern immunity holds at any charge, including zero.
- A placed lit lantern protects inside its radius only.
- Outside protection, telegraph is **1.2 s** before a short pursuit; retrieving the lantern cancels the attack.
- Inactive remote creatures must clear attack state.

### 3.4 Machines

- Machine timings are fixed as listed in section 1.5.
- Render and collision share machine coordinates and poses.
- Falling slabs must use swept collision.
- Retry resets nearby triggered machinery but does **not** rebuild the world or remove puzzle progress.
- Hazard deaths and button trips are recorded.

### 3.5 Puzzle Catalog Validation

Every puzzle entry must satisfy the rules in section 1.8. Entries failing `id`, `name`, `category`, `difficulty`, `description`, `requiredComponents`, `prefabDependencies`, `variantParams`, `unlockCondition`, `failureState`, or `timeLimit` rules must be rejected by `validate_content.py`. `PuzzleManager.generate_from_spec()` must be able to build every accepted entry.

### 3.6 Layers and Tags

Layers: `0 Default`, `7 Standable`, `8 Obstacle`, `9 Monster`, `10 Player`, `11 LanternLight`, `12 Puzzle`, `13 Phantom`.
Tags: `Platform`, `Obstacle`, `Monster`, `Player`, `Lantern`, `PuzzleElement`, `SanityPickup`, `Gate`, `PatrolPoint`.
Animator parameters: `Speed` (float), `IsFleeing` (bool), `FacingRight` (bool), `SanityIntensity` (float).

### 3.7 Collider Rules

- Platform collider must exactly equal `visual.standableSurface`.
- Obstacle colliders are adjacent and must not overlap.
- Platform `maxStandAngle` is 45; `isStable` is `true`.
- Collider `isTrigger` is always `false`.

### 3.8 World Coordinate Rules

- Large-scale hill endpoints use global coordinates to avoid tile discontinuities.
- Scenery generates 960 px chunks with world-anchored identity.
- Region crossing updates the narrative address only, not the physics identity.
- Q is edge-triggered and applies **globally** to perception platforms.

---

## 4. Interaction & Workflow

### 4.1 Core Player Loop

1. Player enters a region.
2. Player moves, runs, or jumps; stamina drains or regenerates per section 3.1.
3. Player carries, places, or retrieves the lantern; charge drains per section 3.2.
4. Encounters activate or deactivate based on proximity and unlock state (section 3.3).
5. Machines trigger on contact or via buttons; retry resets nearby triggered machinery (section 3.4).
6. Player reaches a wick station, kindles it with `E`, optionally deposits a ribbon, and unlocks glide.
7. Progress saves at the next checkpoint.

### 4.2 Perception Toggle

`Q` is edge-triggered. Pressing `Q` toggles the global perception state. All perception platforms with `type` colliders follow the active state. Releasing `Q` does not toggle; only the edge does.

### 4.3 Lantern Handling

- Carry, place, and retrieve the lantern.
- Retrieving cancels attacks.
- Placing a lit lantern creates a protection radius.
- Carrying the lantern grants immunity at any charge, including zero.
- At zero charge, `E` obtains reserve kindling and returns the player to the last station in the same world.

### 4.4 Death and Retry

Retry moves only the existing player body to the last refuge, clears its contact and jump state, and resets nearby triggered machinery. Retry does **not** rebuild the world or remove puzzle progress. Opened gates and solved milestones remain open or solved on backtracking and retry.

### 4.5 Puzzle Solving Flow

1. Player enters a region containing a puzzle.
2. The puzzle's `requiredComponents` must be present in `COMPONENT_CLASSES`.
3. The puzzle's `prefabDependencies` must resolve in the platform or obstacle library.
4. `PuzzleManager.generate_from_spec()` builds the puzzle from its `variantParams`.
5. The puzzle resolves according to `unlockCondition`; `failureState` describes the failure condition.
6. `timeLimit` is 0 (no limit) or ≤60 seconds.
7. Solved puzzles persist across region crossing and retry.

### 4.6 Save and Load Flow

1. Version-4 checkpoints atomically save global position, all quests, phase, light, stamina, station inventory, monster unlocks, crates, lantern placement, and finale state.
2. Validation precedes live-world replacement.
3. Old v4 ribbon inventory is read from its legacy save key.
4. New saves do not contain character state.
5. V1–V3 saves remain with v3.
6. Tests use temporary save paths; pilots use `persist=False`.
7. `--no-save` disables all writes.

### 4.7 Puzzle Category Taxonomy

The puzzle mechanics reference (`⚙️ Interaksi Fisik & Mekanisme`) defines a general vocabulary for puzzle types. The NUR v4 catalog has **12 categories** defined in `schema.json`. The mapping below is **proposed** and must be confirmed against `schema.json`.

| Proposed category | Reference group | Representative `COMPONENT_CLASSES` |
|---|---|---|
| Physical Interaction | Physical Interaction & Mechanisms | GateLock, PressurePlate |
| Sequence & Pattern | Logic, Patterns & Sequences | ColorCycler, PatternMatch |
| Symbol & Cipher | Logic, Patterns & Sequences | SigilDetector, SymbolDecoder |
| Timing & Precision | Timing, Memory & Action | TimingWindow, TimeEcho |
| Memory | Timing, Memory & Action | SequenceMemory, MemoryPalace |
| Audio & Rhythm | Timing, Memory & Action | SoundTrigger, SoundMemory |
| Light & Optics | Environment & Exploration | MirrorReflector, LaserGrid |
| Perspective & Shadow | Environment & Exploration | ShadowAligner, PerspectiveShift |
| Environmental Manipulation | Environment & Exploration | RoomRotator, WindCurrent |
| Physics & Balance | Environment & Exploration | WeightBalance, WaterLevel |
| Resource & Trade | Assembly, Inventory & Combination | FuelTrade |
| Meta & Combination | Other | EnvironmentalCombo |

Categories marked with a single representative component can still contain multiple puzzles; a puzzle may combine components across categories, and multiple puzzles may reuse the same component. The **canonical** list of 12 categories is the one in `schema.json`; if it differs from the mapping above, `schema.json` wins and this table must be updated.

---

## 5. Error & Exception Handling

### 5.1 Content Generation Errors

`generate_content.py` must fail loudly if a platform or obstacle entry cannot be produced. Failed generation must not silently overwrite existing files in `assets/content/`. Partial outputs must be discarded.

### 5.2 Validation Failures

`validate_content.py` must exit non-zero on any failure and report the offending `id` or file path. Failures include:

- Invalid `id` (does not match `^puzzle_[0-9]{3}$`).
- `name` shorter than 3 characters.
- `category` outside the 12 categories.
- `difficulty` outside 1–5.
- `description` shorter than 20 characters.
- Empty or duplicate `requiredComponents`.
- `requiredComponents` name not found in `COMPONENT_CLASSES`.
- Empty `prefabDependencies`, or `Platform_*` / `Obstacle_*` not found in the library.
- `variantParams` with fewer than 2 keys.
- `unlockCondition` or `failureState` shorter than 5 characters.
- `timeLimit` not 0 and greater than 60.
- Platform collider not matching `visual.standableSurface`.
- Overlapping obstacle colliders.

### 5.3 Save Corruption

Version-4 checkpoints must validate before replacing the live world. A checkpoint that fails validation must **not** be used to replace the live world. The player must be returned to the last known good state, or to the last wick station, without erasing puzzle progress.

### 5.4 Physics Failures

Falling slabs must use swept collision to prevent tunnelling. If a collider is found misaligned with its rendered pose, the machine must be disabled rather than allowed to mislead the player.

### 5.5 Puzzle Spec Mismatch

If `PuzzleManager.generate_from_spec()` cannot build a catalog entry (missing component, missing prefab, invalid variant), the puzzle must not appear in the world. The failure must be logged and surfaced by `validate_content.py` before play.

### 5.6 Offline and No-Save Modes

When `--no-save` is set, no save writes occur. When `persist=False` is used in tests and pilots, the same rule applies. In both cases, gameplay must continue normally; only persistence is suppressed.

### 5.7 Missing Assets

If a font, audio file, cutscene, or content JSON is missing at load time, the game must fail with a clear error identifying the missing path. Silent fallbacks are not permitted for required assets.

---

## 6. Relationship to Other Documents

| Document | Focus |
|---|---|
| `01-overview.md` | Project overview and objectives |
| `02-requirements.md` | What is required and must be satisfied |
| `03-architecture.md` | How the project is structurally organized |
| `04-design.md` | How the project is designed visually and experientially |
| `05-specifications.md` | How each function and process must behave |

---

## 7. Open Notes

- The **12 puzzle categories** are defined in `assets/content/puzzles/schema.json`. The mapping in section 4.7 is **proposed** from the puzzle mechanics reference and must be confirmed or replaced against `schema.json`.
- The exact Unity-to-JSON mapping in section 1.9 is preserved from the technical contract; if the generator or schema changes, this table must be updated.
- Whether `sanity/` and `hallucinations/` remain separate packages or merge is open; the current split is preserved from v4.
- The "proposed" mapping uses the puzzle mechanics reference vocabulary only. No NUR-specific category names are invented; if `schema.json` uses different names, those names take precedence.