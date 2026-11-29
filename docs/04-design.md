# 04 — Design

This document describes **how Noor looks and feels**. Requirements live in `02-requirements.md`; structural limits live in `03-architecture.md`; final technical parameters live in `05-specifications.md`.

**Principle.** Design describes *shape and intent*, not *behavior contract*. How a mechanism must behave belongs to `05-specifications.md`. How the project is structurally organized belongs to `03-architecture.md`. This document covers art direction, visual layers, gameplay feel, interaction flow, and the design references used to arrive at them.

---

## 1. Design Overview & Principles

### 1.1 Core Approach

Noor uses **procedural storybook vector illustration**, not studio hand-painted assets. All main visuals are drawn with `pycairo` (per the Computer Graphics course requirement) and composited on the CPU with NumPy/Pygame. **No GPU shader is claimed.** The pipeline is deliberate: the visual identity is *generated*, not *painted*, so it stays consistent across the active 17-region route without requiring hand-painted assets for each room.

### 1.2 Design Principles

1. **Mechanics over dialogue.** Alzheimer's symptoms are conveyed through mechanics — traces the player must remember, objects correct only in one perception, stations that give ember once — not through NPC exposition. There are no NPCs, no relationship system, and no voice acting.
2. **Depth without transparency.** Visual depth comes from scale, value contrast, overlap, and parallax — **not** from making objects translucent. The dark foreground is sparse on purpose to preserve negative space. Solid interiors are opaque; antialiased contours and empty spaces still have alpha.
3. **The lantern is a commitment, not a health bar.** The player's lantern is both the light source and the protection. Carrying it grants immunity from monsters even at zero charge; placing it down and walking out of its radius exposes the player. This turns the lantern into a *choice* the player makes, not a meter they watch.
4. **One owned color.** The palette is almost monochrome; the only color "owned" by the player is the lantern's wax/ember. Nothing else in the world competes for that hue.
5. **Restraint in representation.** Alzheimer's is a serious subject. No gore, no jump-scare, no "defeat the illness" framing. The ending shows NUR and an unattended flame, without NPC artwork.

### 1.3 Art Direction References

Noor draws on **Spiritfarer: Farewell Edition** as a *reference for warmth, color, motion, and depth only* — not as a source of characters, assets, or music. The table below records what was borrowed and what was deliberately not.

| Reference aspect (Spiritfarer) | Borrowed into Noor? | How Noor adapts it |
|---|---|---|
| "Cozy" palette with pastels and bright blues | Partly | Noor stays near-monochrome (see 1.4); warmth is reserved for the lantern ember |
| Studio Ghibli and classic Western/Japanese animation feel | Conceptually | Noor channels it through vector illustration and procedural composition, not hand-drawn frames |
| Animal forms reflecting inner personality | No | No NPC characters exist in Noor; monsters are silhouettes, not personalities |
| 12 fps hand animation in Toon Boom Harmony | No | Noor uses procedural 8-frame sets (see 2.3); animation rate is governed by `05-specifications.md` |
| Watercolor textures painted in Photoshop | No | Noor uses supersampled vector illustration; no painted textures |
| "Cozy management game about dying" | Conceptually | Noor is a narrative journey, not a management loop; it borrows the tone of care, not the resource loop |
| Request → collect → fulfill → build loop | No | Noor has no NPC requests, no crafting, no ship-building |
| Hug as core mechanic | No | Noor has no relationship system; the analogous mechanic is *kindling* a wick station |
| Mood management | No | Noor tracks stamina and sanity, not NPC mood |
| Deep character research into palliative care | Ethically aligned | Noor's educational framing follows the same ethical commitment; see `02-requirements.md` USR-10, USR-11, AC-16, AC-17 |

Design references for level art and parallax that informed the v4 revision:

- Jeremy Price, *Applying the Elements of Design and Principles of Design in Level Art* — https://www.gamedeveloper.com/art/applying-the-elements-of-design-and-principles-of-design-in-level-art
- Godot documentation on 2D parallax, repetition, and common gaps — https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html

### 1.4 Palette

The palette is almost monochrome:

- `VOID` — (4, 5, 7)
- `INK` — (10, 12, 15)
- `ASH` — (25, 27, 32)
- `SLATE` — (46, 49, 56)
- `BONE` — (168, 160, 146)

The only color "owned" by the player is the lantern's wax/ember:

- Wax — (204, 174, 112)
- Ember — (214, 118, 58)

Dark red `(76, 18, 26)` appears **only as a body hint**, never as blood texture. There is no gore.

---

## 2. Component & Structure Design

### 2.1 World Structure at Design Level

The world is a single continuous strip of 17 regions (61,720 px). The opening four, 12 of the original 24 memory chapters, and the finale form the active route; the unused chapters remain authored data. Each connector adds a 720 px road, an optional lookout, and one machine. From a design perspective, the world is organized as:

- **Roads** — traversal, encounters, machine placement.
- **Lookouts** — optional climbs that reward ribbons.
- **Wick stations** — rest, glide unlock, ribbon deposit.
- **Puzzle pockets** — 26 puzzles distributed across 12 categories.
- **Boss arena** — in room 28.

Region crossing changes the **narrative address**, not the visual world. The scene does not swap, fade, or erase foreground around the player when the address changes.

### 2.2 Four Visual Layers

The layer numbering follows the **user's front-to-back visual order**, not the code's painting order.

| Layer | Contents | Camera multiplier |
|---|---|---:|
| 1 | Solid near posts, foliage, overhead lines | 1.12 |
| 2 | Terrain, puzzles, machines, crates/rope, player, monsters, wick stations | 1 |
| 3 | Small tables, chairs, pots, crates, saplings; connected silhouettes ≤120 px | .82 |
| 4 | Large houses, hills, distant trees/forest, water | .12 |

Painting runs in **reverse order** (back to front). `scenery.py` generates 960 px chunks with world-anchored identity. Large-scale hill endpoints use global coordinates to avoid tile discontinuities.

**Prop scale (current build).** Layer 3 small props (tables, chairs, pots, saplings, etc.) are kept deliberately compact — roughly 25% smaller than the previous pass — so they read as furniture and set dressing rather than as competing silhouettes. Layer 2 gameplay objects (terrain, machines, crates) are unchanged because their size is part of the physics contract.

### 2.3 Player Animation

Six **eight-frame** sets distinguish player states:

- `idle`
- `walk`
- `run`
- `jump`
- `glide`
- `focus`

Movement feel: walk at 190 px/s; sprint at 300 px/s while stamina lasts. **Sprint never drains lantern charge** — stamina and light are separate resources so the player does not have to choose between moving fast and seeing. Glide is unlocked at an unattended wick station and limited by stamina. Jump uses takeoff and landing spaces that genuinely exist in the continuous world (no artificial forgiveness).

**Character scale (current build).** The player sprite is rendered at roughly **100×100 px** (scaled from the native 104×104 frame), down from the earlier 135×135. The intent is to keep NUR's silhouette readable without dominating the foreground, and to leave more negative space for the world and machines.

### 2.4 Monsters

Eight forms open progressively at 10 / 45 / 90 / 150 / 210 / 285 / 360 / 450 seconds, or when lantern charge passes each form's threshold. An attack is preceded by a **~1.2 s warning**. Left/right animation uses **bilateral pose**, not `scale.x` flip — the silhouettes are drawn for both directions.

**Phantoms** from the hallucination system are **render-only**: they do not enter Pymunk and cannot harm the player. This keeps hallucination as a narrative and perceptual device, not a second combat system.

### 2.5 Machines

Twenty-eight machines along the main route rotate through five types:

- **Presser** — button → 0.48 s warning → 0.14 s swing → 0.55 s hold → 0.85 s retraction → 1.5 s cooldown.
- **Spikes** — fatal contact with the bed; jump must have real takeoff/landing space.
- **Steam** — 4.8 s cycle with visible warning before the lethal column.
- **Falling beam** — the same fall cycle, also triggered by a red tripwire.
- **Pendulum** — periodic circle collision at the rendered bob position.

Render and collision share the **same coordinates**. Every machine has a hazard sign, a warning, and a window to avoid — the player is expected to read the rhythm, not memorize it.

### 2.6 Puzzles

Puzzles use **twelve categories**:

- ColorLogic
- SequenceMemory
- PressurePlate
- ShadowAlignment
- SoundTrigger
- MirrorReflection
- SymbolDecoding
- TimingWindow
- SpatialReasoning
- ResourceTrade
- Environmental
- MemoryPalace

The 26 catalog entries are distributed across these categories, minimum 2 per category (see `05-specifications.md` section 1.8 for the schema contract). The 22 `COMPONENT_CLASSES` in `nur_game.puzzles` are the building blocks; a single puzzle may combine components across categories.

### 2.7 Perception Toggle

`Q` toggles perception **NYATA ↔ GAUNG** (real ↔ echo), edge-triggered, and changes **which platforms are actually standable**. The world does not visibly change shape; the collider set that the player stands on does. This is the design expression of a symptom: the player is not shown a different world, they are *granted access* to a different world.

Gates that have been opened stay open when the player backtracks. The 72 milestones in the active route are retained across retries.

### 2.8 Interface and Audio

**HUD** shows:

- Lantern charge
- Stamina
- Sanity

**Journal / atlas** (`J`) opens pages with `←` / `→`. Pause and journal stop the lantern drain. Full controls are listed in the repository `README.md`.

**Audio** consists of:

- Original music.
- Pitch-raised jump sound.
- Soft landing.
- Three stereo layers of synthetic wind, dissonance, and breath that change with the light level.

Audio expression is generated from simulation parameters, **not** from recorded files. There is no recorded speech and no downloaded game soundtrack.

---

## 3. Interaction & Experience Design

### 3.1 Core Player Loop

1. Player enters a region.
2. Player moves, sprints, jumps; stamina drains and regenerates.
3. Player carries, places, or retrieves the lantern; charge drains.
4. Monsters activate or deactivate based on proximity and unlock state.
5. Machines trigger; retry resets nearby machines without rebuilding the world.
6. Player reaches a wick station, kindles it with `E`, optionally deposits a ribbon, unlocks glide.
7. Progress saves at the next checkpoint.

### 3.2 The Lantern Decision

The lantern's design is built around **one rule**: a carried lantern protects the player at **any charge, including zero**. A placed lit lantern protects only inside its radius.

This creates a recurring decision:

- **Carry** — safe from monsters, but you cannot place light elsewhere.
- **Place** — light extends your safe zone, but leaving it exposes you.
- **Kindle** — at a wick station, `E` replenishes and unlocks glide, but you must reach the station first.

Machines remain dangerous at all times — the lantern protects against monsters, not against iron, saws, or falling. The player is expected to internalize this distinction.

### 3.3 Light as Message

Lantern capacity drops in quarter steps: **1.00 → 0.75 → 0.50 → 0.25 → 0**, with 0.00028/s passive decay and a floor of 0.045. Focus (`F`) extends range at the cost of faster battery drain.

As light decreases:

- Desaturation increases.
- Blue-purple shadow increases.

At zero charge, the composed world is **completely black**; only the UI recovery instructions remain readable. The design message is direct: *when the light goes out, the world is gone, but the player can still find their way back.*

### 3.4 Alzheimer's as Mechanic, Not Dialogue

The design expresses Alzheimer's through systems, not exposition:

- **Traces to remember** — the player is expected to recall paths and solved states.
- **Objects correct only in one perception** — NYATA ↔ GAUNG makes some objects true and some false.
- **Stations that give ember once** — the world is generous at first and stingy on return.

There are no NPCs, no relationship system, and no voice acting. The inner voice is always marked `NUR · DALAM HATI`. The narrative does not claim an illness is defeated or cured by completing a journey.

### 3.5 Experience Arc

Across a single play session, the player should move through four felt phases:

1. **Curiosity** — the world is near-monochrome, quiet, sparse. The lantern is the only warm thing.
2. **Competence** — walking, sprinting, and gliding become familiar; puzzle categories start to read as patterns.
3. **Attrition** — light drains, encounters escalate, backtracking becomes costly. The player starts *feeling* the cost of remembering.
4. **Acceptance** — the ending reveals the Alzheimer's context. The lesson lands as recognition, not as a lecture.

---

## 4. Visual & Interface Design

### 4.1 Visual Style

**Procedural storybook vector illustration.** The island art is drawn offline with Pycairo. The game caches the exported PNGs and composites them in Pygame; Pycairo is not needed at run time. Art placement is seeded and follows world coordinates. The source and PNGs are kept together in `cairo/`.

The raised platforms have layered rock undersides. Their flat rims align with the old collision tops; the continuous road has no new gaps. Distant islands, clocks, books and trees belong to the scenery, not the collision space.

The opening route sets the ornaments in context: the arch holds a lantern, low growth sits on real ground, and the stairs, broken bridge and hanging deck stay high in the skyline. The skyline is dimmer than a playable ledge and moves as one group with its rock supports. Air overlays sit behind terrain and respect the existing motion switch.

The shelf beyond Dapur's weight gate is reachable with a walking jump. The Koridor blades sweep past the low takeoff shelves, not through them. When a blade passes under a higher shelf in Koridor or Loteng, the hanging rock art stops above the sweep without reducing the solid shelf.

### 4.2 Composition Rules

- **Sparse foreground** — Layer 1 is intentionally light to preserve negative space.
- **Opaque interiors** — solid interiors stay opaque.
- **Antialiased contours** — outlines and empty spaces keep alpha.
- **Reverse painting order** — Layer 4 paints first, Layer 1 paints last.
- **Bounded cache** — scenery uses a 32-tile cache; inspection backgrounds keep 6 entries.
- **No alpha-dissolve on region change** — the world does not fade when the address changes.
- **Camera lead (current build)** — the player is kept at roughly **30% of the screen width** (was 42%), so more of the world is visible ahead during traversal. This is a tuning value, not a contract; see `05-specifications.md` for the exact constant.
- **Puzzle gates** — the live campaign gates use authored memory steps or the weight plate. The retired room overlay is not drawn; its checkpoint data can still round-trip.

### 4.3 Parallax and Depth

Camera multipliers follow the layer table in 2.2. Depth is created by:

- Scale difference across layers.
- Value contrast between near and far.
- Overlap of silhouettes.
- Parallax movement at the camera multipliers.

Scale, value, overlap and camera movement establish depth. Only the non-playable skyline groups get a haze treatment, so their bridges and stairs do not look like ledges with bright rims.

### 4.4 Color Grading

NumPy/Pygame **CPU grading** applies:

1. Desaturation.
2. Local gain.
3. A warm halo around the lantern.

Grading runs **after** the four planes are composited. At zero charge, the composed world is fully black; UI recovery instructions are drawn **afterward**, so they remain readable.

No GPU shader is claimed. Grading is CPU-side by design — it keeps the pipeline testable and deterministic.

### 4.5 Interface

The interface is an **island atlas** for desktop players. ENERGY 1 / RHYTHM 2 / MOTION 2: the right-hand title gallery presents one assembled island at a time, with a small vertical drift for depth. The controls stay in place. In play, vegetation sways around its PNG root and the whole islet moves as one object; clouds advance slowly behind the route. Decorative motion pauses with the game. The solid platforms stay fixed.

**Palette.** Slate and bone keep controls legible over bright fog and blackout. Muted sage identifies the secondary gauges and the route. Amber marks the lantern, current position and keyboard focus. The dark surround belongs to the lantern mechanic and keeps the meters visible when the world goes black.

**Type and spacing.** Alegreya gives titles a book-like voice; Carlito keeps short directions and numerals compact. The left navigation column leaves the right-hand island scene visible. Wider margins around the atlas map keep route information apart from the entries. Cut corners repeat broken-platform silhouettes without adding a shadow or glow to every button.

**Screens.** A small state machine covers `menu`, `difficulty`, `settings`, `playing`, `paused`, `pause_settings`, `journal` and `ending`:

- **Main menu:** start, continue, difficulty, settings, quit. `Pulau berikutnya` cycles the live gallery. Continue is disabled when no checkpoint exists; an invalid checkpoint gives a message and leaves the file intact. Keyboard focus and pointer hover look different.
- **Difficulty:** three still brain schematics use the same cross-section and palette so differences are visible without relying on color. The art stays unlabeled so players can interpret it themselves; the cards explain only the gameplay effects. A text label identifies the active level; the screen still warns when starting again will replace a checkpoint.
- **Settings and pause:** both routes show sound and environmental motion states in text. Windows Animation effects provide the startup default. The motion toggle affects the current session and does not change checkpoints. The paused world stays visible around the opaque panel.
- **Journal / atlas (`J`):** segmented route, triangle for Noor, dots for visited wick stations, and two entries per page. Previous, next and close work with mouse and keyboard.
- **Captions:** opaque backing separates notices and recovery instructions from both fog and blackout.

**HUD.** The region and atlas shortcut sit at the top. Separate meters, perception tools and the Gerak button stay clear of the walking lane. `V` toggles the same motion as the Gerak button and setting.

**Input and layout.** `game/ui/layout.py` shares rectangles with rendering and input. The 960×540 view keeps its aspect ratio on resize; letterbox bars ignore clicks. Tab, Shift+Tab, arrows, Enter, Space and Escape work without a mouse. Releasing outside a pressed control cancels it.

**Difficulty contract.** Easy ×0.7, medium ×1.0, hard ×1.4, applied to `LivingLantern.difficulty_multiplier` and `Stamina.drain_scale`. The selection is written to the v4 checkpoint and restored by `load_save()`.

### 4.6 Audio Design

Audio is **generated**, not sourced:

- Original music composed for the project.
- Pitch-raised jump.
- Soft landing.
- Three stereo layers — wind, dissonance, synthetic breath — that gain or lose presence with the light level.

`M` mutes continuous channels and one-shots. There is no recorded speech and no downloaded game soundtrack.

---

## 5. Models, Diagrams & Prototypes

### 5.1 Design Artifacts

The following artifacts exist or should exist to make the design verifiable:

- **Layer diagram** — four layers with camera multipliers (section 2.2).
- **Light curve** — capacity in quarter steps, decay, floor (section 3.3).
- **Encounter unlock table** — eight forms, time and charge thresholds (referenced in `05-specifications.md`).
- **Machine timing cards** — five machine types with their phase durations (section 2.5).
- **Puzzle category map** — 12 categories mapped to the 22 `COMPONENT_CLASSES` (section 2.6 and `05-specifications.md` section 4.7).
- **Player state diagram** — idle, walk, run, jump, glide, focus (section 2.3).
- **Save-state schema** — the fields listed in `05-specifications.md` section 1.11.

### 5.2 Prototypes

Where possible, design intent is validated by prototypes rather than by static mockups:

- **Grading prototype** — a standalone NumPy/Pygame script that applies desaturation, local gain, and warm halo to a test frame, to confirm the palette reads at 960×540.
- **Parallax prototype** — four layers at their multipliers, scrubbed across a 960 px chunk, to confirm no tile discontinuity at hill endpoints.
- **Machine timing prototype** — a presser and a pendulum in isolation, to confirm the warning windows feel fair.
- **Perception toggle prototype** — NYATA ↔ GAUNG on a single puzzle pocket, to confirm the player can read which colliders are active.

Prototypes are **throwaway**; their job is to answer a design question, not to ship.

### 5.3 Alternatives Considered

- **Room-based scenes vs continuous world.** Room-based (retained in `baseline_game.py` for tests) fragments narrative continuity and complicates backtracking persistence. Rejected for the player-facing build. See `03-architecture.md` D-01.
- **Hand-painted watercolor assets (Spiritfarer-like) vs procedural vector.** Hand-painted assets are the wrong fit for a 4-person team on a course deadline, and they would make 112,360 px of world unreachable. Procedural vector keeps the visual identity consistent and testable. Rejected for delivery.
- **GPU shader for grading vs CPU grading.** A GPU shader would be faster but harder to test and would break the "no GPU shader is claimed" constraint. Rejected.
- **Mood management and NPC relationship loop (Spiritfarer-like) vs lantern-and-mechanic design.** A relationship loop would dilute the educational focus and require NPC dialogue and artwork, which the team explicitly avoided. Rejected.

---

## 6. Relationship to Other Documents

| Document | Focus |
|---|---|
| `01-overview.md` | Project overview and objectives |
| `02-requirements.md` | What is required and must be satisfied |
| `03-architecture.md` | How the project is structurally organized |
| `04-design.md` | How each part of the project is designed |
| `05-specifications.md` | How each part must behave |

---

## 7. Open Notes

- **`Component & Structure Design` vs `03-architecture.md`.** The boundary is real but manageable: architecture names the modules and their responsibilities; this document names the *design shape* of player animation, monsters, machines, puzzles, and layers. If the two overlap further, the structural parts can be moved to `03-architecture.md` and this document can keep only the design-facing content.
- **`Models, Diagrams & Prototypes` vs the other groups.** This group is a *medium* for documenting the other four, not a separate design domain. It is kept as its own section because the template asks for it; if it grows, it can be folded into sections 2–4 as sub-parts.
- **The Spiritfarer reference is deliberately narrow.** Only warmth, color, motion, and depth are borrowed. Any expansion of the reference set (e.g., specific Spiritfarer mechanics, character design patterns) must be recorded in this section before being used as design input.
- **The 12 puzzle categories** in section 2.6 are the design-facing names. Their exact mapping to `schema.json` is recorded in `05-specifications.md` section 4.7 and is marked *proposed* there; if `schema.json` uses different names, `schema.json` wins and both documents must be updated.
- **The four felt phases in section 3.5** are an intent statement, not a tested fact. They should be revisited after the first playtest and either confirmed or revised in `07-testing.md`.