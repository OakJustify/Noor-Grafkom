# 07 — Testing

## Active short route

The same input-only pilot reached the ending in 1,204.833 seconds on the previous route and 590.700 seconds on the short route. The short run completed 72 milestones, visited all 17 stations, and recorded no deaths or reserve-ember recoveries. Tests use disposable checkpoints. The 29-region runs documented below are historical results, not the current route.

This document explains **how the Noor project is verified** — how we prove that the requirements in `02-requirements.md` and the behavior contracts in `05-specifications.md` are actually satisfied. Requirements set the targets; this document provides the evidence.

**Source discipline.** The evidence in this document comes from the NUR v4 verification report ("NUR v4 · verification after the visual/hazard revision"). That report explicitly supersedes the earlier NPC/dissolving-scenery delivery; its 50/437-test figures and old campaign screenshots are **not** evidence for this revision. The numbers below are for the standalone, NPC-free controller.

**Caveat that governs the whole document.** The campaign routes are **accelerated known-solution simulations**, not real-time human playtests or speedrun proofs. They verify that a feasible route exists and that the technical duration is reached. They do **not** verify enjoyment, intuitive puzzle solutions, or optimal completion time. Any claim in this document that reads like "the game is good" is out of scope; the claim here is only "the game meets this contract."

---

## 1. Testing Overview

### 1.1 Purpose

Testing has three goals:

1. **Prove the contracts.** Every section of `05-specifications.md` should be traceable to at least one automated test or one inspected capture.
2. **Prove a feasible route.** A full input-only campaign must reach the ending within the duration bound, on the real controller, with no staged positions.
3. **Prove the visuals at full size.** The four-plane renderer, foreground occlusion, opacity of solid interiors, and grading thresholds must be inspected in full-size captures, not thumbnails.

### 1.2 What is tested

- **Puzzle system** — translated puzzle plans intact, persistent gates, backtracking, Q edge-triggered behavior.
- **Rendering** — stable foreground without player cutout, unchanged scenery across address boundaries, layer-3 silhouettes ≤120 px, opaque interiors.
- **Machines** — all five lethal types, warning before slam, real spike-clearing jump, quiet steam window, rendered pendulum position, persistent progress on retry.
- **Monsters** — eight cumulative forms, one tested warning/attack cycle per form, carried-lantern cancellation, zero-charge immunity, placed-radius protection.
- **Lantern and stations** — one-use wick stations, actual ribbon inventory, stamina/glide, gradual darkness, complete world blackout, non-softlocking recovery.
- **Persistence** — save/load round trips, monster unlock persistence, finite/range/type checks, `--no-save` launcher behavior.
- **Endgame and audio** — final encounter, audio/mute, six action sets.
- **Campaign** — a complete input-only campaign, all eight forms observed, ≥15 active minutes.
- **Smoke and runtime** — 120 headless launcher frames; bright/dim cached update/draw timings; cold generation.

### 1.3 Approach

Testing combines four layers, all of which must pass:

1. **Automated pytest** (`pytest -q` from the v4 root).
2. **Content validation** (`generate_content.py` then `validate_content.py`).
3. **Input-only campaign simulations** (`playtest_continuum.py`, sprint and walk).
4. **Full-size visual capture review** (`capture_v4.py`, fourteen images inspected at full size).

A fifth, non-blocking layer exists:

5. **Runtime probe and offline audio mix inspection** — timing fixtures and sound excerpts; evidence of behavior, not of cross-hardware performance or subjective audio quality.

### 1.4 When testing happens

- **On every merge** — pytest, validation scripts, and a headless smoke run.
- **At Phase 4** — full campaign simulations and visual capture review, per `06-planning.md`.
- **At Phase 5** — final documentation of evidence and demo build.

### 1.5 What testing does not claim

- Not a human playtest.
- Not a speedrun proof.
- Not a cross-hardware performance guarantee.
- Not a subjective quality claim about art or audio.
- Not proof that the game is "artistically finished." The revision fixes specific contracts and documents inspected gameplay evidence.

---

## 2. Testing Strategy & Methods

### 2.1 Automated test suite (pytest)

- Run command: `.venv-nur/bin/python -m pytest -q` from the v4 root.
- Two test trees are active: `tests/v4/` (continuous controller and content catalog) and `tests/nur/` (retained room-based contract via `baseline_game`).
- **Latest run: 260 passed** with both trees. The **earlier reported figure was 228 passed** at the time `verification/tests.txt` was captured, before the folder cleanup and modularization; both numbers are for the standalone, NPC-free controller.
- Tests use pytest temporary save paths. **They never touch the player's actual `saves/nur-v4.json`.**

Coverage areas (from the verification report, mapped to `05-specifications.md` sections):

| Area | Test coverage | Spec reference |
|---|---|---|
| Puzzle plans and gates | Intact translated plans, persistent gates, backtracking, Q edges | `05-specifications.md` 1.8, 3.5 |
| Rendering | Foreground without player cutout, unchanged scenery across address boundary, layer-3 ≤120 px, opaque interiors | 1.4, 3.8, 4.2 |
| Machines | Five lethal types, warning before slam, real spike-clearing jump, quiet steam window, rendered pendulum position, retry persistence | 1.5, 3.4 |
| Monsters | Eight cumulative forms, one warning/attack cycle per form, carried-lantern cancellation, zero-charge immunity, placed-radius protection | 1.6, 3.3 |
| Stations, lantern, darkness | One-use stations, ribbon inventory, stamina/glide, gradual darkness, full blackout, non-softlocking recovery | 1.7, 3.2 |
| Persistence | Save/load round trips, difficulty restoration, monster unlock persistence, finite/range/type checks, no-save launcher | 1.11, 5.3, 5.6 |
| Interface and menus | Start → difficulty → region 1, mouse hover/click rows, pause and pause settings, sound toggle, atlas paging | 1.12, 2.1 |
| Endgame and audio | Final encounter, audio/mute, six action sets | 1.7, 4.6 |
| Campaign | Complete input-only campaign, all eight forms observed, ≥15 active minutes | 1.6, 4.1 |

### 2.2 Content validation

- `src/scripts/generate_content.py` regenerates platforms, obstacles, and puzzles into `assets/content/`.
- `src/scripts/validate_content.py` exits non-zero on any schema or reference failure.
- `05-specifications.md` section 5.2 is the authoritative failure list; any failure not yet checked by `validate_content.py` is an open gap for Phase 4.

### 2.3 Input-only campaign simulations

`src/scripts/playtest_continuum.py` supplies only **movement, sprint, jump, E, and Q inputs**. It **does not** assign:

- player positions,
- charge,
- solved flags,
- trap state,
- or remove collision bodies/gates.

It reads the visible regular machines to wait or jump around them, and translates the retained known-solution puzzle pilot. It **aborts on death or stall**; there is no idle padding to manufacture campaign length. The corrected connector route stays below optional lookouts, rather than arriving at a ground-timed pendulum crossing from above.

**Reported in each run:**

- cumulative monster unlocks,
- forms observed in the camera's view,
- maximum on-screen population,
- elapsed and active time,
- physics identity and source hashes.

**Latest sprint route observations:** all eight forms observed; eight monsters in the camera view late in the journey; the dense encounter frame was inspected at full size.

**Full input-only routes (regenerated for this revision):**

| Route | Simulated elapsed | Active inputs | Milestones | Q shifts | Deaths / blackout recoveries |
|---|---:|---:|---:|---:|---:|
| Sprint bursts | 20:04.51 | 19:41.59 | 144 | 88 | 0 / 0 |
| Walking | 21:41.53 | 21:30.17 | 144 | 88 | 0 / 0 |

Both routes **enter the ending, visit all 29 wick stations, and preserve the original Pymunk space through all 28 region changes.** They exceed 15 minutes even counting only active inputs.

### 2.4 Full-size visual capture review

`src/scripts/capture_v4.py` starts new games and uses **normal inputs** to produce fourteen images. The full-size inspection covers:

1. Different walking/running animation and stamina states.
2. `E` interaction at an unattended wick station, without any NPC or dialogue state.
3. Walking onto the real presser button, its warning, an intentional lethal slam, and automatic retry **inside the same world**.
4. Bright → uncertain → fractured → near-dark grading, from holding `F` until the real light budget reaches each threshold; full blackout and `E` recovery.
5. Actual jumps onto a lookout, `E` ribbon pickup, crossing the connector, and `E` deposit at the next wick station.

Inspected full-size frames include `04-button-warning.png`, `05-presser-death.png`, `13-ribbon-on-lookout.png`, and `14-ribbon-deposited.png`. The foreground **genuinely occludes** objects; it does not erase itself around the player. Small prop interiors are solid, with transparency only in empty space and antialiased contours. Large building and forest masses are confined to the distant plane.

Campaign folders also contain `hazard-01.png` through `hazard-05.png` with state records: **actual-input approaches and successful passage**, not staged positions.

The **eight-form sheet** (`verification/bestiary-fixture.png`) is explicitly an **art inspection fixture** made from renderer sprites — **not** eight simultaneous monsters photographed during a campaign. The campaign reports separately record actual on-screen observations.

### 2.5 Smoke and runtime

- **Smoke:** 120 live headless launcher frames with `--no-save --mute`. Output: `verification/smoke.json` and `verification/smoke.png`.
- **Runtime probe:** `verification/runtime.json` records bright/dim cached update/draw timings and cold generation at four debug-spawn regions. These are **timing fixtures, not traversal evidence.**
- **Not a performance guarantee:** Dummy SDL and this machine do not establish performance on other hardware. Cold procedural scenery can hitch; **no locked 60 fps claim is made.**

### 2.6 Audio inspection

`verification/sound-bed-bright.wav` and `verification/sound-bed-dim.wav` are **offline mixes** of the original live wind/drone/breath stems at target gains — not recordings of mixer output. Tests cover PCM headroom/endpoints and gain/mute changes. They do not establish subjective quality or headphone/speaker balance.

### 2.7 Linting

`verification/lint.txt` records **targeted Ruff checks** that passed for the revised controller, standalone engine/geometry, depth, machines, stations, encounters, current pilots, and live tests. This is **not** a claim that every inherited reference module is lint-clean.

---

## 3. Test Environment & Tools

### 3.1 Software

- Python **3.14** (tested: 3.14.9).
- `pygame-ce` **≥2.5, <3** (tested: 2.5.8).
- `pymunk` **≥7, <8**.
- `numpy` **≥2.2, <3**.
- `scipy` **≥1.15, <2**.
- `pytest` **≥8, <10**.
- `ruff` for targeted lint checks.
- `pycairo` for asset generation.
- SDL **2.32.10**; SDL dummy driver used for headless runs.

### 3.2 Virtual environment

`.venv-nur/` is the tested environment. All commands below assume it.

### 3.3 Test data

- Content JSON is generated into `assets/content/` (platforms, obstacles, puzzles). Do not edit generated files directly.
- Save tests use **pytest temporary paths**; pilots use `persist=False`; the smoke run uses `--no-save`. **The player's `saves/nur-v4.json` is never touched by tests.**

### 3.4 Capture and verification artifacts

- `docs/verification/` — verification outputs (JSON, PNG, WAV, TXT).
- `docs/verification/captures/` — fourteen-image visual review and state records.
- `docs/verification/campaign-sprint/`, `docs/verification/campaign-walk/` — campaign reports and sheets.
- `docs/verification/bestiary-fixture.png` — art inspection fixture (see 2.4).
- `docs/verification/tests.txt`, `verification/lint.txt` — test and lint logs.

### 3.5 What the environment does not establish

- Performance on hardware other than this machine.
- Behavior under a real display driver in real time.
- Behavior under sustained multi-hour play.
- Cross-platform compatibility (Windows, macOS, Linux).

Cross-platform compatibility is an **open item** for Phase 4; see `06-planning.md` section 5.

---

## 4. Test Cases & Scenarios

The test cases below are grouped by system. Each row follows the template format: Test Case / Precondition / Input / Expected Result / Status. "Actual Result" is recorded in `verification/tests.txt` and is summarized in section 6.

### 4.1 Puzzle and gates

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-PZ-01 | Puzzle plan translated | Load a catalog entry | Plan matches source; no desync | 1.8, 3.5 |
| TC-PZ-02 | Opened gate on the route | Backtrack across the gate | Gate remains open | 1.8, 4.4 |
| TC-PZ-03 | Solved milestone | Backtrack and retry | Milestone remains solved | 1.8, 4.4 |
| TC-PZ-04 | Perception NYATA active | Press `Q` once | Perception toggles globally, edge-triggered | 1.4, 3.8 |
| TC-PZ-05 | Perception NYATA active | Hold `Q` for 2 s | Single toggle only; no repeat | 1.4, 3.8 |
| TC-PZ-06 | Catalog entry present | `generate_from_spec()` builds it | All 26 entries build | 1.8, 3.5 |
| TC-PZ-07 | Catalog entry present | `validate_content.py` runs | Rejects invalid entries per 5.2 | 3.5, 5.2 |

### 4.2 Rendering and parallax

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-RD-01 | Player in a region | Move across an address boundary | No scenery swap, no alpha-dissolve, no player cutout | 1.4, 4.2 |
| TC-RD-02 | Foreground layer active | Move player behind foreground | Foreground occludes player; player is not cut out | 1.4, 4.2 |
| TC-RD-03 | Foreground layer active | Measure layer-3 connected silhouettes | ≤120 px | 1.4, 4.2 |
| TC-RD-04 | Interior scene | Inspect an interior wall | Solid, fully opaque | 1.4, 4.2 |
| TC-RD-05 | Antialiased contour | Inspect a contour edge | Alpha present in empty space and contour | 1.4, 4.2 |
| TC-RD-06 | Hill endpoint near boundary | Cross the endpoint | No tile discontinuity | 3.8 |

### 4.3 Machines

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-MC-01 | Player at presser button | Step onto the button | Warning phase triggers (.48 s) | 1.5 |
| TC-MC-02 | Warning phase active | Stay in place | Sweep (.14 s), hold (.55 s), retraction (.85 s), cooldown (1.5 s) | 1.5 |
| TC-MC-03 | Presser sweep active | Contact with sweep | Player dies; retry inside the same world | 1.5, 4.4 |
| TC-MC-04 | Spikes in the path | Jump with real takeoff/landing space | Clear the bed | 1.5 |
| TC-MC-05 | Steam cycling | Wait for quiet window | Safe passage | 1.5 |
| TC-MC-06 | Pendulum visible | Observe rendered bob | Collision matches rendered position | 1.5 |
| TC-MC-07 | Falling beam triggered | Cross the tripwire | Slab falls; swept collision prevents tunnelling | 1.5, 5.4 |
| TC-MC-08 | Near a triggered machine | Retry | Nearby triggered machinery resets; puzzle progress preserved | 1.5, 4.4 |

### 4.4 Monsters and lantern

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-MN-01 | Eight forms in catalog | Advance time and drain charge | All eight forms unlock in order | 1.6, 3.3 |
| TC-MN-02 | A monster in telegraph range | Wait out the telegraph | 1.2 s telegraph; then short pursuit | 1.6, 3.3 |
| TC-MN-03 | Monster attacking | Retrieve the carried lantern | Attack is cancelled | 1.6, 3.3 |
| TC-MN-04 | Lantern at zero charge, carried | Stand near a monster | Immunity holds | 1.6, 3.3 |
| TC-MN-05 | Lantern placed and lit | Stand inside the radius | Protection holds | 1.6, 3.3 |
| TC-MN-06 | Lantern placed and lit | Step outside the radius | Protection ends; telegraph can start | 1.6, 3.3 |
| TC-MN-07 | Any encounter | Move away | Inactive remote creatures clear attack state | 1.6, 3.3 |

### 4.5 Stations, stamina, darkness

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-ST-01 | Unattended wick station | Press `E` | Station kindles once; stamina replenishes; glide unlocks | 1.7, 3.2 |
| TC-ST-02 | Wick station already kindled | Press `E` again | No second kindling | 1.7 |
| TC-ST-03 | Lookout reachable | Climb the lookout, press `E` | Ribbon collected; inventory updated | 1.7, 4.3 |
| TC-ST-04 | Ribbon in inventory | Reach the next wick station, press `E` | Ribbon deposited | 1.7, 4.3 |
| TC-ST-05 | Player walking | Observe stamina recovery | 0.08/s walking, 0.16/s idle, 0.9 s delay, 0.30 s restart | 3.1 |
| TC-ST-06 | Player holding `F` | Drain charge to each threshold | Grading steps: bright → uncertain → fractured → near-dark | 1.4, 4.4 |
| TC-ST-07 | Charge at zero | Observe world | Completely black; UI recovery visible | 3.3, 4.4 |
| TC-ST-08 | Charge at zero | Press `E` | Reserve kindling; return to last station in the same world; no memory test | 1.7, 3.3 |

### 4.6 Persistence and launcher

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-SV-01 | Save exists | Load the save | Global position, quests, phase, light, stamina, inventory, unlocks, crates, lantern, finale state restored | 1.11, 4.6 |
| TC-SV-02 | Save present but invalid | Load the save | Live world is **not** replaced; player returns to last good state | 5.3 |
| TC-SV-03 | Old v4 ribbon inventory | Load legacy save key | Ribbons read from legacy key | 1.11, 4.6 |
| TC-SV-04 | New save | Inspect save file | No character state present | 1.11 |
| TC-SV-05 | `--no-save` flag | Play and quit | No writes occur | 4.6, 5.6 |
| TC-SV-06 | `persist=False` pilot | Run pilot | No writes occur | 4.6, 5.6 |
| TC-SV-07 | Save/load round trip | Run tests | Finite/range/type checks pass | 1.11 |

### 4.7 Smoke, campaign, and audio

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-SM-01 | Headless environment | `play_nur.py --headless --frames 120 --no-save --mute --report ...` | Smoke report and frame produced | 2.4 (this doc), 2.4 (05) |
| TC-CP-01 | Full route, sprint | `playtest_continuum.py` sprint | ≥15 active minutes; ending reached; all 29 stations; 28 region changes | 1.2, 4.1 |
| TC-CP-02 | Full route, walk | `playtest_continuum.py --walk` | Same, with walking pace | 1.2, 4.1 |
| TC-AU-01 | Mixer active | Toggle `M` | Continuous channels and one-shots muted | 4.6 |
| TC-AU-02 | Bright and dim excerpts | Inspect PCM | Headroom/endpoints pass | 2.6 (this doc) |

### 4.8 Edge and error cases

| ID | Precondition | Input | Expected Result | Spec |
|---|---|---|---|---|
| TC-ER-01 | Missing required asset | Launch the game | Clear error identifying the missing path | 5.7 |
| TC-ER-02 | Invalid catalog entry | Run `validate_content.py` | Non-zero exit with offending `id` | 5.2 |
| TC-ER-03 | Platform collider mismatch | Run `validate_content.py` | Non-zero exit | 3.7, 5.2 |
| TC-ER-04 | Overlapping obstacle colliders | Run `validate_content.py` | Non-zero exit | 3.7, 5.2 |
| TC-ER-05 | Falling slab fast | Cross under it | Swept collision prevents tunnelling | 5.4 |
| TC-ER-06 | `generate_from_spec` fails | Run the spec | Puzzle does not appear; failure is logged and surfaced by `validate_content.py` | 5.5 |

---

## 5. Evaluation & Acceptance

### 5.1 Acceptance rule

A requirement in `02-requirements.md` is **accepted** only when:

1. It is covered by a test case in section 4 (or by an inspected capture in section 2.4), **and**
2. The test case passes in the latest run, **and**
3. The evidence is recorded in `docs/verification/`.

A requirement without a test case is **not accepted** — it is open work for Phase 4 (`06-planning.md`).

### 5.2 Traceability to `02-requirements.md`

| Requirement | Evidence |
|---|---|
| FR-01, FR-14 | TC-SM-01, TC-CP-01, TC-CP-02 |
| FR-02, FR-03 | Manual smoke; open automated coverage |
| FR-04 | TC-MN-01 through TC-MN-07, TC-PZ-01 through TC-PZ-07 |
| FR-05, FR-06 | TC-RD-01, TC-CP-01 |
| FR-07 | TC-PZ-01 through TC-PZ-07 |
| FR-08 | Visual capture review (section 2.4); asset generation |
| FR-09 | Smoke; runtime probe |
| FR-10 | TC-AU-01, TC-AU-02 |
| FR-11, FR-12, FR-13 | Campaign route reaches ending; visual capture at the finale |
| FR-15 | Documentation set finalized (Phase 5) |
| NFR-01 | Runtime probe (evidence); **no locked 60 fps claim** |
| NFR-02 | **Open** — cross-platform compatibility not yet established |
| NFR-03, NFR-04 | Visual capture review |
| NFR-05 | 260 passed; campaign aborts on death/stall |
| NFR-06 | Offline; no network calls |
| NFR-07 | Ruff (targeted); modular package layout |
| NFR-08 | Visual capture review; AC-16 |
| AC-01, AC-15 | TC-SM-01, TC-CP-01, TC-CP-02 |
| AC-02, AC-04, AC-08 | TC-CP-01, TC-CP-02 |
| AC-03 | Manual smoke; open automated coverage |
| AC-05 | TC-AU-01, TC-AU-02 |
| AC-06, AC-07 | Visual capture review; source inspection |
| AC-09 | Runtime probe (evidence, not guarantee) |
| AC-10 | Offline |
| AC-11 | 260 passed; no softlock in campaign |
| AC-12 | Visual capture review at 960×540 |
| AC-13 | Documentation (Phase 5) |
| AC-14 | This document; `05-specifications.md` |
| AC-16 | Visual capture review; bestiary fixture |
| AC-17 | Disclaimer in game/docs |

### 5.3 Acceptance criteria — status

- **Met:** 260 tests passed; smoke passes; campaign exceeds 15 active minutes; all 29 stations visited; all 28 region changes preserve the Pymunk space; 0 deaths, 0 blackout recoveries in both routes.
- **Met with caveat:** runtime timing (fixtures, not a locked 60 fps claim).
- **Open:** cross-platform (NFR-02); subjective human playtest (out of scope for the revision, see section 1.5); documentation completeness (Phase 5).

### 5.4 Tolerated failures

None for critical paths. If a test fails, the merge is blocked until it passes or is waived in `09-decisions.md` with rationale and the measured value.

---

## 6. Issues & Test Results

> **Note.** Per the template's own suggestion, this section may eventually move to `PROJECT-STATUS.md` or a dedicated test report if it grows. It is kept here for now because the evidence is still small enough to read in one place.

### 6.1 Latest results

| Result | Value | Source |
|---|---|---|
| Tests passed (current) | **260** | `pytest -q` from v4 root, both test trees |
| Tests passed (historical, pre-cleanup) | **228** | `verification/tests.txt` |
| Smoke | Pass | `verification/smoke.json`, `verification/smoke.png` |
| Sprint route | 20:04.51 elapsed, 19:41.59 active, 144 milestones, 88 Q, 0 deaths | `verification/campaign-sprint.json` |
| Walking route | 21:41.53 elapsed, 21:30.17 active, 144 milestones, 88 Q, 0 deaths | `verification/campaign-walk.json` |
| Maximum cached p95 | **19.19 ms** (final idle-machine probe) | `verification/runtime.json` |
| Maximum first draw | **92.43 ms** | `verification/runtime.json` |
| Earlier concurrent run (cached p95) | 43.62 ms | `verification/runtime.json` |
| Ruff | Passed (targeted) | `verification/lint.txt` |
| Forms observed in sprint route | 8 of 8 | `verification/campaign-sprint/campaign.png` |
| Maximum on-screen monsters (sprint) | 8 | `verification/campaign-sprint/dense-encounters.png` |

The **19.19 ms vs 43.62 ms** difference between the final idle-machine probe and the earlier concurrent run is **the point**: these are machine- and load-specific measurements, not a frame-rate guarantee. `05-specifications.md` target is 60 FPS at 960×540 on the tested machine; the report does not extend that target to other hardware.

### 6.2 Known limitations (from the verification report)

The report explicitly does **not** prove:

- Studio-quality illustration, animation, or engaging human pacing. The art is still procedural vector work, with repeated motifs and room for art direction.
- Human readability or avoidability under very low light.
- Accessibility.
- Narrative impact.
- A free-roaming map. The game is one continuous platforming road with optional lookouts and backtracking, retaining authored perception puzzles.
- GPU lighting. All grading and compositing is CPU-side Pygame/NumPy.

The revision fixes specific contracts and documents inspected gameplay evidence. **It is not declared artistically finished.**

### 6.3 Issue register

| ID | Issue | Severity | Status | Mitigation / next step |
|---|---|---|---|---|
| I-01 | Cross-platform compatibility (NFR-02) not yet established | Medium | Open | Test on Windows / Linux / macOS targets in Phase 4 |
| I-02 | Human playtest not yet run (only known-solution simulations) | Medium | Open | Plan a human playtest in Phase 4; record in `verification/` |
| I-03 | Cold procedural scenery can hitch | Low | Acknowledged | No locked 60 fps claim; profile at load in Phase 4 |
| I-04 | Runtime probe reflects one machine, one load | Low | Acknowledged | Report as fixture, not guarantee; no cross-hardware claim |
| I-05 | Audio subjective quality not assessed | Low | Acknowledged | Offline mixes only; human listening test in Phase 4 if time allows |
| I-06 | Accessibility not tested | Medium | Open | Visual capture review suggests readability; formal test not done |
| I-07 | Ruff is targeted, not whole-tree | Low | Acknowledged | Not a lint-clean claim; expand in Phase 4 if time allows |
| I-08 | FR-02, FR-03, AC-03 lack automated tests | Low | Open | Add launcher and pause/exit tests in Phase 4 |
| I-09 | Documentation incomplete (Phase 5) | High | Open | Finalize `01`–`09`, `CHANGELOG`, `PROJECT-STATUS`, `README` |

### 6.4 Commands used to produce the evidence

```bash
# Automated tests
.venv-nur/bin/python -m pytest -q

# Content generation and validation
.venv-nur/bin/python src/scripts/generate_content.py
.venv-nur/bin/python src/scripts/validate_content.py

# Full input-only routes
PYTHONPATH=src .venv-nur/bin/python src/scripts/playtest_continuum.py \
  --output docs/verification/campaign-sprint.json \
  --captures docs/verification/campaign-sprint
PYTHONPATH=src .venv-nur/bin/python src/scripts/playtest_continuum.py \
  --walk --output docs/verification/campaign-walk.json \
  --captures docs/verification/campaign-walk

# Visual captures
PYTHONPATH=src .venv-nur/bin/python src/scripts/capture_v4.py

# Headless smoke
.venv-nur/bin/python src/play_nur.py \
  --headless --frames 120 --no-save --mute \
  --report docs/verification/smoke.json
```

The historical command form `pytest -q tests_v4 tests_nur` is preserved in `verification/tests.txt` as the earlier figure (228). The current default `pytest -q` targets the live v4 suite and reports 260.

### 6.5 Retest policy

- A failed test blocks the merge.
- A waiver requires a `09-decisions.md` entry with rationale and measured value.
- A risk that stays open across two milestones (per `06-planning.md` section 6.2) is escalated.
- Re-running a campaign route regenerates `campaign-sprint.json` / `campaign-walk.json`; any new death or blackout recovery must be explained in the issue register before the milestone closes.

---

## 7. Relationship to Other Documents

| Document | Focus |
|---|---|
| `01-overview.md` | Project overview and objectives |
| `02-requirements.md` | What is required and must be satisfied |
| `03-architecture.md` | How the project is structurally organized |
| `04-design.md` | How each part is designed |
| `05-specifications.md` | How each part must behave |
| `06-planning.md` | How the project is executed |
| `07-testing.md` | How the requirements and specifications are proven |

---

## 8. Open Notes

- **`Issues & Test Results` may move.** Per the template, this section may eventually live in `PROJECT-STATUS.md`. It is kept here until the register grows enough to justify a separate file.
- **The 260-vs-228 figure.** Both are for the standalone, NPC-free controller. 260 is the current figure after folder cleanup and modularization; 228 is the historical figure captured in `verification/tests.txt`. The report is explicit that historical figures and screenshots from the earlier NPC/dissolving-scenery delivery do **not** verify this revision.
- **The "no locked 60 fps" stance.** The runtime probe records timings, but the report deliberately does not claim 60 fps as a guarantee. `02-requirements.md` NFR-01 should be read alongside this document, not against it.
- **Human playtest is a Phase 4 item.** The campaign routes are accelerated known-solution simulations. They are strong evidence for feasibility and duration, weak evidence for enjoyment and intuitiveness. A human playtest is listed as I-02 and belongs in Phase 4.
- **The eight-form sheet is an art fixture.** `verification/bestiary-fixture.png` is made from renderer sprites and is **not** eight simultaneous monsters photographed during a campaign. The campaign reports separately record actual on-screen observations. This distinction should be preserved if the fixture is cited elsewhere.