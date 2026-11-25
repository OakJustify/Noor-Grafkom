# 06 — Planning

This document explains **how the Noor project is executed**: the approach, the phases, the breakdown of work, the milestones, the resources and dependencies, and the risks. It is a **plan**, not a progress log. Actual day-to-day progress belongs in `docs/PROJECT-STATUS.md`; notable changes belong in `docs/CHANGELOG.md`.

**Source discipline.** The Freebuff task list ("Freebuff task list — core systems") is the historical development contract for F1–F4 and O1–O3. Its Unity output paths are preserved here only for traceability. Per the Freebuff list's own note: *do not create fake Unity files; see `docs/PROJECT-STATUS.md` for direction decisions.* The authoritative direction is the Python/Pygame/Pymunk implementation described in `03-architecture.md` and `05-specifications.md`.

---

## 1. Project Approach & Methodology

### 1.1 Iterative, feature-branched development

The team works in short iterations with a feature branch per task (`feature/monster-bilateral-ai`, `feature/dynamic-spawn-manager`, `feature/hallucination-sanity`, `feature/puzzle-framework`). Each iteration:

1. Locks the task contract (API, acceptance checklist, missing inputs).
2. Implements in the Python stack.
3. Validates with automated scripts (`generate_content.py`, `validate_content.py`, `pytest -q`).
4. Runs a manual playtest.
5. Merges and updates `PROJECT-STATUS.md`.

### 1.2 Python adaptation strategy

The original contracts (F1–F4, O1–O3) were written against a Unity spec. Rather than build a parallel Unity codebase, the team **adapted each contract to the Python/Pygame/Pymunk stack**, preserving the *behavior* (state machines, spawn rules, sanity drains, puzzle registry) and **discarding the Unity-specific artifacts** (prefabs, ScriptableObjects, `.cs` files, shaders). This is the reason every Freebuff task is marked `done (Python adaptation)`.

**Consequence.** The acceptance checklists in the Freebuff list that reference Unity artifacts (e.g., `Walk_Right`/`Walk_Left` sprite selection, `AnimatorController`, `Shader`, `Physics2D`) are **historical**. The Python-equivalent acceptance criteria live in `05-specifications.md` (sections 1.10, 3.5, 3.6, 3.7) and are the ones that must pass.

### 1.3 Documentation-first

The `docs/` tree is treated as a deliverable, not as an afterthought. Every feature is expected to be traceable from `01-overview.md` → `02-requirements.md` → `03-architecture.md` → `04-design.md` → `05-specifications.md` → `07-testing.md`. The `08-ai-guidelines.md` and `09-decisions.md` files carry context that would otherwise be lost between iterations.

### 1.4 Validation-driven

Three checks gate every merge:

- `src/scripts/generate_content.py` — regenerates JSON content.
- `src/scripts/validate_content.py` — exits non-zero on any schema or reference failure.
- `pytest -q` — runs the test suite with temporary save paths.

A task is not "done" until all three pass and `PROJECT-STATUS.md` reflects the change.

### 1.5 Playtest-driven balancing

The F3 and F4 acceptance criteria include numeric balance targets (skilled player > 10 minutes; hallucination spam < 2 minutes; 20-puzzle playtest 15–45 seconds each, no softlock). These are treated as design obligations, not nice-to-haves, and are tracked as open milestones until the data exists.

---

## 2. Project Phases

The project moves through five phases. Each phase has exit criteria; the phase is not closed until they are met.

### 2.1 Phase 1 — Foundation (complete)

**Goal:** Lock scope, requirements, architecture, and design.

**Activities:** requirements drafting, architecture adaptation from the Unity spec, design principle selection, doc scaffolding (`01`–`09`).

**Exit criteria:** `01-overview.md`, `02-requirements.md`, `03-architecture.md`, `04-design.md` drafted and internally reviewed. **Status: complete.**

### 2.2 Phase 2 — Core Systems (complete)

**Goal:** Implement F1–F4 in the Python stack.

**Activities:** monster bilateral animation and flee AI (F1); dynamic spawn manager (F2); sanity and hallucination system (F3); puzzle framework and 22 components (F4).

**Exit criteria:** all four systems runnable, integrated in `src/play_nur.py`, covered by the acceptance criteria in `05-specifications.md`. **Status: complete (Python adaptation).**

### 2.3 Phase 3 — Content & Integration (mostly complete)

**Goal:** Generate O1–O3 content, wire it into F1–F4, and make `play_nur.py` the single player-facing entry point.

**Activities:** platform and obstacle generation (33 platforms, 32 obstacles, 10 categories each); puzzle catalog (26 puzzles, 12 categories); save system (`saves/nur-v4.json`); validation scripts; `play_nur.py` integration; `--headless --frames N --no-save --mute --report` smoke path.

**Exit criteria:** `generate_content.py` and `validate_content.py` pass; smoke run produces `docs/verification/smoke.json`. **Status: mostly complete — balance and playtest data still open (see Phase 4).**

### 2.4 Phase 4 — Testing & Balance (open)

**Goal:** Validate the numeric balance targets from F3 and F4, close softlocks, and produce evidence.

**Activities:** 20-puzzle playtest (15–45 s each, no softlock); skilled-player run > 10 minutes; hallucination-spam run < 2 minutes; 10-minute integration test; layer/tag/prefab validation; balance spreadsheet/CSV.

**Exit criteria:** the playtest data exists in `docs/verification/`; no softlock is open; balance targets are either met or explicitly waived in `09-decisions.md`. **Status: open.**

### 2.5 Phase 5 — Documentation & Demo (open)

**Goal:** Close the documentation set and produce a demo build.

**Activities:** finalize `01`–`09`, `CHANGELOG.md`, `PROJECT-STATUS.md`, `README.md`; produce the demo build (runnable locally, offline, single-player); prepare the presentation.

**Exit criteria:** `AC-13` (documentation complete), `AC-14` (course criteria met), `AC-15` (demo can be demonstrated) from `02-requirements.md` are satisfied. **Status: open.**

---

## 3. Tasks & Work Breakdown

The Freebuff contract names four core tasks (F1–F4) and one content contract (O1–O3). The Python adaptation status, the remaining work, and the acceptance references are recorded below. Unity-specific artifacts are explicitly marked **N/A (traceability only)**.

### 3.1 F1 — Monster bilateral animation & flee AI

**Priority:** high. **Branch:** `feature/monster-bilateral-ai`. **Status:** done (Python adaptation).

**Goal.** Monsters choose left/right animation **without** `scale.x` flip, and use a Patrol → Detect → Flee → Return state machine that reacts to the lantern.

**Unity artifacts (N/A — traceability only):** `MonsterAnimator.cs`, `MonsterAI.cs`, `MonsterFleeBehavior.cs`, `MonsterAnimatorController.controller`.

**Python equivalent.** `monsters.py`, `encounters.py` per `05-specifications.md` section 1.10 (F1). Bilateral animation and Patrol → Detect → Flee → Return are implemented. Animator parameters (`Speed`, `IsFleeing`, `FacingRight`) are represented in the Python state; `FacingRight` is derived from `directionToTarget.x > 0`, not from movement direction.

**Remaining work.**
- Confirm the 5-minute playtest with 10 monsters produced zero console errors (evidence in `docs/verification/`).
- Confirm flee path collision uses the same collision layer as the player (per `05-specifications.md` section 3.6).

**Acceptance references.** `05-specifications.md` sections 1.6 and 3.3; `02-requirements.md` FR-12, AC-08.

**Missing inputs (historical, Unity-specific).** `BaseMonster.prefab`, `Walk_*`/`Run_*`/`Idle_*` animations, Animator Controller, `LanternController.instance.currentBrightness`, `PatrolPath`, 30-second video/GIF, git branch. **N/A for the Python adaptation.**

### 3.2 F2 — Dynamic spawn manager

**Priority:** high. **Branch:** `feature/dynamic-spawn-manager`. **Status:** done (Python adaptation).

**Goal.** Spawn monsters based on brightness, time, level, and variation caps, with pooling and zero per-frame GC allocation.

**Unity artifacts (N/A — traceability only):** `MonsterSpawnManager.cs`, `MonsterPrefabLibrary` ScriptableObject, `MonsterLibrary.asset`.

**Python equivalent.** `spawn_manager/` per `05-specifications.md` section 1.10 (F2). Maximum **8 candidates per region** (per `05-specifications.md` section 1.6). Spawn rate is driven by elapsed gameplay and fading charge, not by Unity's `Mathf.Evaluate` formula.

**Remaining work.**
- Confirm 60 FPS at 100 concurrent monsters on a mid-tier device (evidence in `docs/verification/`).
- Confirm no `MonsterController` leak under sustained play.

**Acceptance references.** `05-specifications.md` section 1.6; `02-requirements.md` NFR-01, NFR-05.

**Missing inputs (historical, Unity-specific).** 20+ prefab variants, 8+ types under `Assets/Prefabs/Monsters/Variants/`, `GameManager.currentLevel`, `timeSurvived`, layer setup, profiler run, `MonsterPrefabLibrary` asset. **N/A for the Python adaptation.**

### 3.3 F3 — Hallucination & sanity system

**Priority:** high. **Branch:** `feature/hallucination-sanity`. **Status:** done (Python adaptation).

**Goal.** Q → hallucination → sanity drain + faster lantern drain → death, with staged visual/audio and a 3-second cooldown.

**Unity artifacts (N/A — traceability only):** `SanityManager.cs`, `HallucinationVisuals.cs`, `HallucinationAudio.cs`, `HallucinationEffect.shader`.

**Python equivalent.** `sanity/`, `hallucinations/` per `05-specifications.md` section 1.10 (F3). Q is edge-triggered with a **3-second cooldown**; hallucinations add to lantern drain; sanity at zero kills the player with no downed state; breakpoints at 75/50/25/0 drive visual and audio intensity.

**Remaining work.**
- Produce the balance spreadsheet/CSV from playtest (skilled player > 10 min; hallucination spam < 2 min).
- Confirm phantoms are render-only (no collider, no AI) and fade within 2 seconds.
- Confirm hallucination objects are pooled (no memory leak).

**Acceptance references.** `05-specifications.md` sections 1.6, 3.2, 3.3; `02-requirements.md` NFR-01, NFR-05, NFR-08.

**Missing inputs (historical, Unity-specific).** `InputManager`, `LanternController`, `PlayerController.Die()`, `SanityPickup`, AudioMixer snapshots, shader/post-process pipeline, layer `Phantom`, tag `SanityPickup`. **N/A for the Python adaptation.**

### 3.4 F4 — Puzzle framework & 22 components

**Priority:** very high. **Branch:** `feature/puzzle-framework`. **Status:** done (Python adaptation).

**Goal.** An extensible puzzle framework driven by the 26-spec O3 catalog, with save/load and runtime generation.

**Unity artifacts (N/A — traceability only):** `PuzzleComponent.cs`, `PuzzleManager.cs`, `IPuzzleComponent.cs`, `PuzzleSaveData.cs`, `Components/` (20+), `PuzzleTestBed.unity`.

**Python equivalent.** `puzzles/` per `05-specifications.md` section 1.10 (F4). Registry `nur_game.puzzles.COMPONENT_CLASSES` has **22 components**; catalog `assets/content/puzzles/puzzle_catalog.json` has **26 puzzles** across **12 categories**; `PuzzleManager.generate_from_spec()` builds every entry; state persists across reload and region crossing.

**Remaining work.**
- Complete the 20-puzzle playtest (15–45 s each, no softlock) and record data.
- Confirm no component file exceeds 200 lines (component decomposition discipline).
- Confirm `PuzzleManager.generate_from_spec()` has been exercised against **all 26 catalog entries** (not just 20).

**Acceptance references.** `05-specifications.md` sections 1.8, 3.5; `02-requirements.md` FR-04, FR-07, AC-04.

**Missing inputs (historical, Unity-specific).** Puzzle prefabs (`Sigil_Gate`, `ColorPedestal`, `Plate_Pair`, etc.), `Interactable`, `Gate`/`Door`, `Lockable`, `PlayerController`, `LanternController`, layer `Puzzle`, tag `PuzzleElement`/`Gate`. **N/A for the Python adaptation.**

### 3.5 O1–O3 — Content contracts

**Priority:** high. **Status:** done.

**Goal.** Provide the JSON content that F1–F4 and the player-facing game consume.

- **O1 — Platforms.** 33 platforms, 10 categories. Generated by `src/scripts/generate_content.py` into `assets/content/platforms/generated/Platform_X_Y.json`. Contract per `05-specifications.md` section 1.9.
- **O2 — Obstacles.** 32 obstacles, 10 categories. Generated into `assets/content/obstacles/generated/Obstacle_X_Y.json`. Contract per `05-specifications.md` section 1.9.
- **O3 — Puzzles.** 26 puzzles, 12 categories. Source `assets/content/puzzles/puzzle_catalog.json`; schema `assets/content/puzzles/schema.json`; index `assets/content/puzzles/puzzle_index.md`. Contract per `05-specifications.md` section 1.8.

**Remaining work.** Ensure `validate_content.py` covers every rule in `05-specifications.md` section 5.2 and exits non-zero on any failure.

### 3.6 Integration & validation

**Priority:** high. **Status:** in progress.

**Work items.**
- Keep `src/play_nur.py` as the single player-facing entry point.
- Maintain `pytest.ini` (`pythonpath = src`, `testpaths = tests`).
- Keep `generate_content.py`, `validate_content.py`, `pytest -q`, and the smoke run green.
- Maintain `docs/verification/smoke.json` as evidence.

### 3.7 Documentation

**Priority:** high. **Status:** open.

**Work items.** Finalize `01`–`09`, `CHANGELOG.md`, `PROJECT-STATUS.md`, `README.md`. Every requirement in `02-requirements.md` should be traceable to a section in `05-specifications.md` and a test in `07-testing.md`.

### 3.8 Testing & balance

**Priority:** high. **Status:** open.

**Work items.**
- 20-puzzle playtest with timing data.
- Skilled-player run > 10 minutes.
- Hallucination-spam run < 2 minutes.
- 10-minute integration test (layer/tag/prefab validation).
- Produce the balance spreadsheet/CSV for F3.

### 3.9 Recommended work order (historical)

The Freebuff list proposed this order, and it was followed during development:

1. F1 — animation + flee (foundation for monster behavior).
2. F2 — spawn + pooling (depends on F1 prefabs/variants).
3. F3 — sanity + hallucination (depends on F1/F2 for phantom and spawn pressure).
4. F4 — puzzle framework (independent; can run in parallel after F1).
5. Integration test 10 minutes + layer/tag/prefab validation.

This order is recorded here as **historical context**, not as a forward-looking instruction. Remaining work is Phase 4 and Phase 5 above.

---

## 4. Timeline & Milestones

Actual calendar dates are recorded in `docs/PROJECT-STATUS.md`. This section tracks **phase-relative milestones** so the plan is readable without a calendar.

### 4.1 Milestones

| Milestone | Description | Exit evidence | Status |
|---|---|---|---|
| M1 | Requirements & Architecture locked | `01`–`03` drafted and reviewed | ✓ complete |
| M2 | Design locked | `04-design.md` drafted | ✓ complete |
| M3 | Core systems complete (F1–F4) in Python | `05-specifications.md` sections 1.3–1.10 implemented | ✓ complete |
| M4 | Content generated and validated (O1–O3) | `generate_content.py`, `validate_content.py` green | ✓ complete |
| M5 | Smoke test passing | `docs/verification/smoke.json` produced by `play_nur.py --headless --frames 120 --no-save --mute --report ...` | ✓ complete |
| M6 | 20-puzzle playtest complete (no softlock) | Playtest data in `docs/verification/` | ◐ open |
| M7 | Balance targets met (10 min / 2 min) | Balance CSV in `docs/verification/` | ◐ open |
| M8 | All documentation complete | `01`–`09`, `CHANGELOG`, `PROJECT-STATUS`, `README` finalized | ○ open |
| M9 | Demo build ready | Runnable local build; offline; single-player | ○ open |

Legend: ✓ complete · ◐ in progress · ○ open.

### 4.2 Dependencies and critical path

- M6 and M7 depend on M3, M4, M5.
- M8 depends on M6 and M7 (the docs need the playtest data).
- M9 depends on M8.

The critical path is **M6 → M7 → M8 → M9**. Any slippage in M6 propagates directly to the demo.

### 4.3 Deadline

The hard deadline is the Computer Graphics course submission date. Internal targets should be set **two weeks before** the hard deadline to leave room for M8 and M9. If the two-week buffer is not available, M6 and M7 are the first to be trimmed (see `09-decisions.md` for the waiver process), never M8 or M9.

---

## 5. Resources & Dependencies

### 5.1 Team

| Name | Role | Primary tasks |
|---|---|---|
| David Dwi Wahyudi (3005) | Project manager, coder, illustrator, story writer, tester | F2, F4, integration, docs |
| Natasya Zulaikha Zahra (3007) | Illustrator | O1, O2, art assets |
| Rafael Ababil Ainur Hadi (3027) | Coder | F1, F3, F4 |
| Ahmad Sandi Fahman (3098) | Audio & music artist | F3 audio, `Soundscape` layers |

### 5.2 Software

- Python 3.14 (tested: 3.14.9).
- `pygame-ce` ≥2.5, <3 (tested: 2.5.8, SDL 2.32.10).
- `pymunk` ≥7, <8.
- `numpy` ≥2.2, <3.
- `scipy` ≥1.15, <2.
- `pytest` ≥8, <10.
- `pycairo` for asset generation.
- Virtual environment at `.venv-nur`.

### 5.3 Hardware

- Desktop with display and audio for development and playtest.
- Mid-tier device for the F2 100-monster performance test.
- Profiler access for F2 and F3 evidence.

### 5.4 Assets and content

- Fonts in `assets/fonts/`.
- Audio in `assets/nur/` (original music and foley; no downloaded soundtrack).
- Sprites in `assets/nur/`.
- Generated content in `assets/content/` (`platforms/generated/`, `obstacles/generated/`, `puzzles/`).
- Save files at `saves/nur-v4.json`.

### 5.5 Cross-task dependencies

- F2 depends on F1 prefabs/variants (in the Python adaptation, on the monster state machine).
- F3 depends on F1 and F2 for phantom rendering and spawn pressure.
- F4 depends on F1 only loosely; it can run in parallel.
- Integration (section 3.6) depends on all of F1–F4 and O1–O3.
- M6 and M7 depend on integration.

### 5.6 What is intentionally out of scope

- Unity artifacts (`.cs`, `.prefab`, `.controller`, `.shader`, ScriptableObjects) — traceability only; not created.
- External services, APIs, backend, cloud save, analytics — per `02-requirements.md` CON-05.
- Mobile, multi-language, multiplayer, clinical validation — per `02-requirements.md` CON-04, CON-10, and OVR-033.

---

## 6. Risks & Mitigation

### 6.1 Risk register

**R1 — Unity-to-Python divergence causes confusion.**
The Freebuff list references Unity paths that do not exist in the Python checkout. A new contributor could waste time searching for them.
**Likelihood:** high. **Impact:** medium.
**Mitigation:** This document and `PROJECT-STATUS.md` explicitly mark Unity artifacts as *traceability only*. The Freebuff list's own warning ("do not create fake Unity files") is preserved in section 0.
**Fallback:** Delete the Unity-path references entirely if they still cause confusion after the deadline.

**R2 — Missing assets (fonts, audio, sprites).**
`05-specifications.md` section 5.7 requires the game to fail with a clear error when a required asset is missing; it does not permit silent fallbacks.
**Likelihood:** medium. **Impact:** high.
**Mitigation:** procedural asset generation where possible (pycairo for visuals; simulation-driven audio for `Soundscape`); placeholder assets tracked in `PROJECT-STATUS.md`.
**Fallback:** ship with placeholders and document them in `09-decisions.md`.

**R3 — Playtest balance fails (M6, M7).**
20-puzzle playtest could expose softlocks; skilled-player run might fall short of 10 minutes; hallucination spam might exceed 2 minutes.
**Likelihood:** medium. **Impact:** high (blocks M8, M9).
**Mitigation:** tune thresholds (puzzle `timeLimit`, encounter unlock times, lantern drain) and re-run; the Freebuff acceptance criteria are the target, not a hard constraint if the tuning is documented.
**Fallback:** waive the numeric target in `09-decisions.md` with the rationale and the actual measured value.

**R4 — Save corruption.**
`05-specifications.md` section 5.3 requires atomic save and validation before live-world replacement.
**Likelihood:** low. **Impact:** high.
**Mitigation:** atomic save is already designed; tests use temporary save paths; `--no-save` for demos.
**Fallback:** the player returns to the last known good state or the last wick station; puzzle progress is not erased.

**R5 — Performance at 100 concurrent monsters.**
F2 requires 60 FPS at 100 monsters on a mid-tier device.
**Likelihood:** medium. **Impact:** medium.
**Mitigation:** bounded pool (max 8 candidates per region; max 3 per typeId); profiler evidence required before M5 is closed.
**Fallback:** lower the concurrent cap and record the new value in `09-decisions.md`.

**R6 — Deadline pressure.**
The course deadline is fixed.
**Likelihood:** medium. **Impact:** high.
**Mitigation:** internal target two weeks before the hard deadline (section 4.3); freeze scope after M5.
**Fallback:** trim M6/M7 evidence depth (keep at least one playtest run); never trim M8/M9.

**R7 — Team member unavailable.**
The team is small (4 people) with overlapping roles.
**Likelihood:** low to medium. **Impact:** medium.
**Mitigation:** documentation-first (`01`–`09`); cross-training on F1–F4 acceptance criteria; `PROJECT-STATUS.md` reflects current ownership.
**Fallback:** reduce scope to the critical path (M5 → M8 → M9).

**R8 — Content validation failure.**
A generated platform, obstacle, or puzzle could violate `05-specifications.md` section 5.2.
**Likelihood:** medium. **Impact:** medium.
**Mitigation:** `validate_content.py` must exit non-zero on any failure; run it before every merge; keep it in the merge gate.
**Fallback:** exclude the offending entry and record the exclusion in `09-decisions.md`.

**R9 — Spiritfarer reference overreach.**
`04-design.md` section 1.3 limits the Spiritfarer reference to warmth, color, motion, and depth. A contributor could introduce Spiritfarer mechanics (hug, mood management, NPC requests) that Noor does not have.
**Likelihood:** low. **Impact:** medium (scope creep, tone drift).
**Mitigation:** the reference table in `04-design.md` section 1.3 is authoritative; any expansion must be recorded there first.
**Fallback:** revert the change and record the decision in `09-decisions.md`.

### 6.2 Risk review cadence

The risk register is reviewed at each milestone (section 4.1). A risk that stays open across two milestones is escalated to `09-decisions.md`.

---

## 7. What This Document Does Not Cover

- **Actual progress** → `docs/PROJECT-STATUS.md`.
- **Notable changes** → `docs/CHANGELOG.md`.
- **Design decisions and rationale** → `09-decisions.md`.
- **Test scenarios and methods** → `07-testing.md`.
- **Behavior contracts** → `05-specifications.md`.
- **Structural organization** → `03-architecture.md`.

---

## 8. Open Notes

- **Timeline dates are intentionally not written here.** The Freebuff list carries no dates, and the course calendar is the authoritative source. If the team wants a dated plan, it belongs in `PROJECT-STATUS.md` or a dedicated calendar artifact, not in this document.
- **The Freebuff list's Unity acceptance checklists are historical.** They are preserved as traceability. The Python-equivalent criteria in `05-specifications.md` are the ones that gate M3 and M6.
- **The recommended work order in section 3.9 is historical.** It records the order followed, not a forward plan. Phase 4 and Phase 5 are the remaining work.
- **The "recommended work order" originally said "setelah arah disetujui" (after direction approved).** The direction is now settled: Python/Pygame/Pymunk, continuous world, no Unity artifacts.
- **The `Component & Structure Design` vs `03-architecture.md` overlap** flagged in `04-design.md` is not a planning risk; it is a documentation-boundary question tracked in `04-design.md` section 7.