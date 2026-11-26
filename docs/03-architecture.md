# 03 — Architecture

This document explains how the **Noor** project is structured, how its parts relate to one another, and how the project works at the structural level. It describes the structural approach used to satisfy the requirements in `02-requirements.md`. It does **not** describe implementation details of individual features (see `05-specifications.md`), visual design (see `04-design.md`), scheduling (see `06-planning.md`), or testing strategy (see `07-testing.md`).

This document adapts the retained NUR v4 architecture notes into the six-section template. Technical specifics (timings, thresholds, multipliers) are preserved from the v4 notes and should be treated as structural constraints unless superseded in `05-specifications.md`.

---

## 1. Architecture Overview

**Approach.** Noor v4 is a **standalone, persistent world** built on a continuous controller. The game is not organized as discrete rooms that swap in and out. Instead, `src/nur_game/engine/` and `src/nur_game/geometry.py` provide the required Pymunk controller and geometry, and `src/play_nur.py` launches the revised continuous controller in `game/`. The old room-based reference (`baseline_game.py`) is retained only for `tests/nur/`. The other game's package, tests, assets, requirements, and dedicated scripts have been removed from **v4 only**; `v3` remains separate.

**Module strategy.** Modules with several responsibilities are organized as packages with one file per concern: `engine/`, `game/`, `puzzles/`, `art/`, `audio/`, `spawn_manager/`, `sanity/`, `hallucinations/`. Each package keeps its public API at `nur_game.<name>`. Data-heavy single-purpose modules (`levels.py`, `story.py`, `scripts/generate_content.py`) remain intact.

**World structure.** `continuum.py` translates 29 authored regions and their puzzle plans into **one 112,360 px world**. Each connector adds a 720 px road, an optional ribbon lookout, and a lethal machine. Player, crates, rope, gates, and phantom surfaces share **one Pymunk space**. Region crossing updates a **narrative address**, not the physics identity. Opened gates and solved milestones remain open/solved on backtracking and retry. Q is edge-triggered and changes collision-backed perception platforms **globally**. The lookout's underside leaves ground clearance; its last shelf ends before the machine's run-up rather than forcing a descent onto spikes. Glide is unlocked at an unattended wick station and limited by stamina.

**Why this approach.** The persistent-world approach supports the narrative theme (a continuous journey rather than disconnected rooms), matches the requirement that progress persists on backtracking (FR-05, FR-06), and keeps the game single-player and offline (NFR-06). A room-based alternative was retained only as a test reference (`baseline_game.py`) and was rejected for the player-facing build because it fragments narrative continuity and complicates state persistence.

---

## 2. System Components

### 2.1 Entry and Bootstrap

- **`src/play_nur.py`** — entry point. Launches the revised continuous controller in `game/`.
- **`src/nur_game/engine/`** — Pymunk controller and shared physics space.
- **`src/nur_game/geometry.py`** — geometry primitives and helpers used by engine and game.

### 2.2 Game Orchestration

- **`src/nur_game/game/`** — top-level game loop, scene orchestration, and glue between subsystems. Owns the continuous controller.
- **`src/nur_game/game/ui/`** — the warm-paper interface package:
  - `layout.py` holds every clickable rectangle so drawing and hit-testing cannot drift apart;
  - `theme.py` holds the palette; `ink.py` the type; `texture.py` grain, shadows and glow; `chrome.py` stitched cards, panels and rules; `icons.py` line icons and toggles; `paper.py` re-exports them as one `PaperMixin`;
  - `menu.py` draws the main menu and difficulty cards;
  - `panels.py` draws the settings and pause screens;
  - `overlay.py` draws the HUD, atlas journal and paper captions.
  `presentation.py` only orchestrates the world; menu state and mouse/keyboard input stay in `controller.py`.

### 2.3 Content and World Data

- **`continuum.py`** — translates the 29 authored regions and their puzzle plans into the single 112,360 px world; owns connectors, roads, ribbon lookouts, and lethal machine placement.
- **`levels.py`, `story.py`, `scripts/generate_content.py`** — data-heavy single-purpose modules that remain intact.

### 2.4 Puzzle and Perception

- **`src/nur_game/puzzles/`** — puzzle definitions and their state. `Game` loads
  `PuzzleManager` with all 26 catalog entries at start and distributes them across
  the 29 regions (`region_puzzle`). Each frame calls `puzzle.update(dt)` for the
  active region's puzzle; `E` near its gate solves it and unlocks the gate;
  `puzzle_progress` is saved and restored with the v4 checkpoint.
- **`src/nur_game/sanity/`** — internal "sanity"/state logic that gates perception.
- **`src/nur_game/hallucinations/`** — hallucination behaviors layered on top of perception.

### 2.5 Art and Rendering

- **`src/nur_game/art/`** — four-plane renderer; painting order; asset composition.
- **`scenery.py`** — generates 960 px chunks with world-anchored identity; handles depth planes, silhouettes, and cache.
- **NumPy/Pygame CPU grading** — applies desaturation, local gain, and a warm halo after the four planes are painted.

### 2.6 Audio

- **`src/nur_game/audio/`** — `Soundscape`, which mixes original music/foley and synthetic wind/drone/breath layers at light-dependent gains.
- **`M`** — mutes continuous channels and one-shots.

### 2.7 Encounters and Hazards

- **`src/nur_game/spawn_manager/`** — `EncounterDirector`; places eight potential kinds in each region (232 total across 29 regions) and controls progressive unlocks.
- **`hazards.py`** — authors 28 machines along the playable road, rotating five types (Presser, Spikes, Steam, Falling beam, Pendulum).

### 2.8 Persistence and Narrative

- **`RefugeBook`** — visited wick stations, collected ribbons, deposits. No characters or dialogue.
- **`LivingLantern`** — lantern charge and drain. Milestones lower capacity over time.
- **`LocalFinale`** — adapts the retained NUR final encounter to global coordinates.
- **Version-4 checkpoints** — atomic save and load of game state.

### 2.9 Legacy Reference

- **`baseline_game.py`** — retained NUR room-based reference for `tests/nur/`. Not launched by the player-facing build.

---

## 3. Data Architecture

**No external data.** The project does not require a database, API, or online service. All content is local and static. There is no user data collection (see DR-11, DR-12, CON-05).

**Region data.** `continuum.py` holds the 29 authored regions and their puzzle plans; each connector adds a 720 px road, an optional ribbon lookout, and a lethal machine. This is the primary structured data in the project.

**Runtime state.** The live game state includes: player physics body (position, velocity, contacts, jump state), carried lantern placement, opened gates, solved milestones, triggered machinery, active encounters, station inventory, and current narrative address.

**Save data (Version-4 checkpoints).** Checkpoints **atomically save** global position, all quests, phase, light, stamina, station inventory, monster unlocks, crates, lantern placement, and finale state. **Validation precedes live-world replacement** — a failed validation must not replace the live world. Old v4 ribbon inventory is read from its **legacy save key**; new saves do not contain character state. V1–V3 saves remain with v3.

**Save handling in tests and pilots.** Tests use temporary save paths. Pilots use `persist=False`.

**Retry semantics.** Retry moves only the existing player body to the last refuge, clears its contact/jump state, and resets nearby triggered machinery. It does **not** rebuild the world or remove puzzle progress. Hazard deaths and button trips are recorded.

---

## 4. Technology Stack

- **Language:** Python.
- **Physics:** Pymunk — provides the shared physics space used by player, crates, rope, gates, and phantom surfaces. Choice of Pymunk forces the persistent-world architecture (one space, one world) rather than per-room physics.
- **Rendering and input:** pygame — window, game loop, input, frame synchronization, and audio playback.
- **Vector asset rendering:** pycairo — required by the course; used for drawing game assets.
- **CPU grading:** NumPy — applies desaturation, local gain, and a warm halo after the four planes are painted.
- **No GPU shader is claimed.** Grading is CPU-side.
- **Packaging:** local build; no installer requirement (see CON-04, AC-15).

Detailed library versions and exact usage patterns belong to `05-specifications.md`. Rationale for choosing these libraries over alternatives is consolidated in section 6.

---

## 5. External Integrations & Interfaces

**No external services.** No backend, no API, no payment gateway, no authentication service, no third-party data source.

**Local file interface.** The only external interface is the local save file used by Version-4 checkpoints. The save format is validated before live-world replacement (see section 3).

**Platform interface.** The game interacts with the desktop OS through pygame (window, input, audio) and through the filesystem (save files, assets, fonts).

**Network.** None. The game is fully offline (NFR-06, CON-05).

**Hardware.** A desktop with display and audio is required (DR-10). No sensors, no IoT, no controllers beyond keyboard/mouse.

---

## 6. Architecture Decisions

Each decision below records the chosen approach, the alternative(s) considered, the rationale, and the impact on development and maintenance. Detailed discussion of any decision can be moved to `09-decisions.md` if it grows.

### D-01 — Persistent world instead of room-based

**Chosen:** A single continuous Pymunk world assembled from 29 authored regions and their connectors.

**Alternative:** The retained room-based model (`baseline_game.py`).

**Rationale:** Narrative continuity, persistent puzzle progress across backtracking, and simpler state model. Room-based swapping fragments narrative identity and complicates "opened gates and solved milestones remain open/solved".

**Impact:** World building happens in `continuum.py`, not per-room scene files. Debugging requires reasoning about global state, but retry semantics are simpler because there is only one world.

### D-02 — Shared physics space with narrative address

**Chosen:** One Pymunk space shared by player, crates, rope, gates, and phantom surfaces. Region crossing updates a **narrative address**, not the physics identity.

**Alternative:** Recreating the physics space per region, or per-room physics.

**Rationale:** Prevents duplicate bodies, supports seamless traversal, and decouples "where the player is in the story" from "where the player's body is in space".

**Impact:** Systems that need story context read the narrative address; systems that need physics read the shared space. Q's global edge-triggered effect on perception platforms relies on this separation.

### D-03 — Four-plane parallax with CPU grading

**Chosen:** Four depth layers with camera multipliers: Layer 1 (solid near posts, foliage, overhead lines) = 1.12; Layer 2 (terrain, puzzles, machines, crates/rope, player, monsters, wick stations) = 1; Layer 3 (small tables, chairs, pots, crates, saplings; connected silhouettes ≤120 px) = .82; Layer 4 (large houses, hills, distant trees/forest, water) = .12. Painting runs in **reverse order**. `scenery.py` generates 960 px chunks with world-anchored identity. NumPy/Pygame **CPU grading** applies desaturation, local gain, and a warm halo after the four planes.

**Alternatives considered:** Alpha-dissolve or erasing foreground around the player when the region address changes; GPU shaders for grading; a single flat plane.

**Rationale:** Visual depth comes from scale, value contrast, overlap, and parallax — not from making objects translucent. The dark foreground is sparse to preserve negative space. The art is **supersampled vector illustration**, not studio hand-painted assets, so a GPU shader is unnecessary. At zero charge the composed world is **completely black**; UI recovery instructions are drawn afterward.

**Impact:** The scene does **not** swap, alpha-dissolve, or erase foreground around the player when its region address changes. Solid interiors are opaque; antialiased contours and empty spaces still have alpha. Large-scale hill endpoints use global coordinates to avoid tile discontinuities.

### D-04 — Bounded caching and chunked world identity

**Chosen:** Scenery uses a **bounded 32-tile cache**; inspection backgrounds keep **six entries**.

**Alternative:** Unbounded caching; per-frame regeneration.

**Rationale:** Keeps memory bounded while preserving world-anchored identity. Tiles are regenerated deterministically from world coordinates, so a bounded cache is safe.

**Impact:** Rendering cost is predictable; cache eviction does not change appearance.

### D-05 — Shared-coordinate lethal machinery

**Chosen:** `hazards.py` authors 28 machines along the playable road, rotating five types (Presser, Spikes, Steam, Falling beam, Pendulum). Render and collision share machine coordinates and poses. Falling slabs use **swept collision** to prevent tunnelling.

**Alternatives considered:** Separate render and collision hierarchies; non-swept collision for falling objects.

**Rationale:** Shared coordinates prevent visual/collision misalignment. Swept collision prevents fast-falling slabs from passing through the player or floor.

**Specific timings preserved from v4:** Presser — .48 s warning, .14 s downward sweep, .55 s hold, .85 s retraction, 1.5 s cooldown. Steam — 4.8 s cycle with a visible warning before its lethal column. Machines kill while the lantern is carried; possession protects against monsters, not physical iron, saws, or falling.

**Impact:** Retry must reset nearby triggered machinery without rebuilding the world or removing puzzle progress (see section 3).

### D-06 — Progressive encounters with dual unlock

**Chosen:** `EncounterDirector` places eight potential kinds in each region (232 total). Kinds unlock cumulatively by **elapsed gameplay OR fading charge**: PENYAPU (20 s, ≤.85), PELANGKAH (90 s, ≤.72), LONCENG KOSONG (180 s, ≤.60), SERIBU KAKI (300 s, ≤.48), SAYAP RETAK (420 s, ≤.36), PEMBURU (570 s, ≤.26), AKAR BERGERAK (720 s, ≤.18), RODA MATA (900 s, ≤.10).

**Alternative:** Fixed spawn by region; single-axis unlock (time only or charge only).

**Rationale:** Dual unlock ties encounter pressure to both play duration and light state, matching the narrative theme. Distinct opaque silhouettes, frame cycles, scales, and attack speeds distinguish ground, aerial, lunging, and rooted forms.

**Impact:** Only nearby encounters update/draw; inactive remote creatures clear attack state. Refilling does not erase unlocks. Save data retains unlocks and elapsed play time. **Carried-lantern immunity holds at any charge, including zero.** A placed lit lantern additionally protects inside its radius. Outside protection, creatures telegraph for 1.2 s before a short pursuit. Retrieving the lantern cancels attacks.

### D-07 — Narrative focus over NPC artwork

**Chosen:** `LocalFinale` adapts the retained NUR final encounter to global coordinates. The ending shows **NUR and an unattended flame**, without NPC artwork.

**Alternative:** NPC dialogue and illustrated characters in the ending.

**Rationale:** The narrative does not claim an illness is defeated or cured by completing a journey. Keeping the ending minimal preserves that claim. No recorded speech or downloaded game soundtrack is used.

**Impact:** Audio is original music/foley plus synthetic wind/drone/breath layers at light-dependent gains. Six eight-frame player sets distinguish idle, walk, run, jump, glide, and focus. Inward lines are labelled `NUR · DALAM HATI`.

### D-08 — Atomic Version-4 checkpoints

**Chosen:** Version-4 checkpoints atomically save global position, all quests, phase, light, stamina, station inventory, monster unlocks, crates, lantern placement, and finale state. Validation precedes live-world replacement. Old v4 ribbon inventory is read from its legacy save key. New saves do not contain character state.

**Alternative:** Incremental saves; per-system save files.

**Rationale:** Atomic save prevents partially written state. Validation before replacement prevents a corrupted checkpoint from destroying a live session. Excluding character state keeps the save focused on world and progress.

**Impact:** V1–V3 saves remain with v3. Tests use temporary save paths; pilots use `persist=False`.

---

## 7. What Is Not Included in This Document

To avoid overlap with other documents:

- **Implementation details of individual features** → `05-specifications.md`
- **Visual design, asset layout, UX** → `04-design.md`
- **Schedule and work division** → `06-planning.md`
- **Testing scenarios and methods** → `07-testing.md`
- **Full design-decision history** → `09-decisions.md`

---

## 8. Open Notes

- Exact camera multipliers, timings, and unlock thresholds are preserved from the NUR v4 notes and are treated as structural constraints. If `05-specifications.md` supersedes any of them, this document should be updated or cross-referenced.
- The design references used during the v4 revision are: Jeremy Price, *Applying the Elements of Design and Principles of Design in Level Art* (https://www.gamedeveloper.com/art/applying-the-elements-of-design-and-principles-of-design-in-level-art), and Godot documentation on parallax, repetition, and common gaps (https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html).
- Whether `sanity/` and `hallucinations/` remain separate packages or merge in a later revision is open; the current split is preserved from v4.