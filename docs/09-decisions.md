# 09 — Decisions

This document records the decisions that shape v4: what was decided, why, and what it costs. It is the **tiebreaker** when two other documents disagree, except that `05-specifications.md` wins for implementation numbers.

**Principle.** This is not a project log. It does not record activity. It records **decisions with a rationale and a consequence** — the ones an AI or a new contributor would otherwise re-litigate. If a decision here is not reflected in the code, the code is wrong; if the code has diverged deliberately, a new decision must be added.

---

## 1. Decision Overview

### 1.1 Purpose

The decisions file exists so that:

1. **An AI does not re-open closed questions.** Without this file, an AI reading `05-specifications.md` and `06-planning.md` could reasonably ask "why not Unity?" or "why not separate rooms?" — and waste a cycle re-deriving an answer the team already settled.
2. **A human reviewer can audit the contract.** Each decision names the alternatives that were rejected, so the reviewer can disagree with the decision on its merits rather than on a misunderstanding.
3. **Conflicts have a single resolution point.** When `03-architecture.md` and `05-specifications.md` disagree, `09-decisions.md` is where the intended winner is recorded.

### 1.2 What gets recorded

A decision is recorded when **all three** are true:

- It affects **direction, structure, technology, cost, or continuation** of the project.
- It had **at least one plausible alternative** that was rejected.
- Re-litigating it would cost more than reading it.

Decisions that fail any of these are not recorded here. Examples of things **not** recorded:

- "We used `pathlib` instead of `os.path`" — no direction impact.
- "We named the lantern `LivingLantern`" — reversible, no cost.
- "We chose 60 FPS as the target" — this is a value, and the value lives in `05-specifications.md`; the *decision to target 60 FPS at 960×540* is folded into D3 and the architecture choices, not a separate record.

### 1.3 Authority

- **Project owner** (David Dwi Wahyudi, per `02-requirements.md` OVR-006 and `06-planning.md` section 5.1) can add, accept, reject, or supersede a decision.
- **AI agents** may **propose** a decision by adding a Pending entry (section 3) or by opening a Proposed record, but may **not** accept a decision. Per `08-ai-guidelines.md` section 1.3, contract changes require human approval.
- **Any contributor** may point out that a decision is being violated. The remedy is to reconcile code and decision, not to silently edit the decision.

### 1.4 Status vocabulary

- **Accepted** — in force.
- **Proposed** — under discussion, not yet binding.
- **Rejected** — considered and not chosen; kept for context.
- **Superseded** — replaced by a later decision; the replacement is linked.

The NUR v4 decisions are all **Accepted**. There is no superseded decision yet; if one is added, it will appear in section 4 (History) below.

### 1.5 Update rule

A decision is updated by **adding a new decision** that supersedes the old one, never by silently editing the old one. The old one stays in place with status **Superseded** and a link to the replacement. This keeps the rationale history intact — which is the whole point of the file.

---

## 2. Decision Records

Each record follows this format:

> **ID — Title**
> **Status:** Accepted | Proposed | Rejected | Superseded
> **Context:** why the question came up.
> **Decision:** what was chosen.
> **Rationale:** why it was chosen.
> **Alternatives:** what was rejected.
> **Consequences:** what this forces elsewhere.

The records below are the NUR v4 decisions, translated from the v4 decision file. They are the ones that shape `03-architecture.md`, `04-design.md`, `05-specifications.md`, `06-planning.md`, and `07-testing.md`.

---

### D1 — Translate Unity contracts to Python/JSON

**Status:** Accepted.

**Context.** The Freebuff task list (O1–O3, F1–F4) uses Unity terms: `.cs` files, `.prefab`, `.controller`, `ScriptableObject`, `AnimatorController`, `Physics2D`. The checkout is a Python/Pygame project. The question was whether to build a parallel Unity project to satisfy the spec literally, or to translate the spec into the Python stack.

**Decision.** Adapt O1–O3 and F1–F4 from Unity terms to the Python stack. Map the Unity spec to modules under `src/nur_game/` and to neutral JSON under `assets/content/`. Do **not** create placeholder `.prefab` or `.cs` files.

**Rationale.** There is no Unity tooling in the checkout and no real Unity project. Creating placeholder `.prefab` / `.cs` files would produce files that cannot be run or verified, and would mislead any reader who sees them. The full mapping lives in `assets/content/README.md` and `05-specifications.md`.

**Alternatives rejected.**
- **Build a parallel Unity project.** No Unity tooling; would produce an unverifiable second codebase; violates the "one player-facing build" intent of `02-requirements.md` FR-01.
- **Ignore the Unity spec entirely.** Would discard the F1–F4 contracts, which encode behavior (monster state machine, spawn rules, sanity drains, puzzle registry) that is still valuable in Python.
- **Create empty placeholder files "to satisfy structure."** Adds surface area without function; explicitly prohibited by `08-ai-guidelines.md` section 3.1.

**Consequences.**
- `06-planning.md` marks Unity artifacts as **traceability only** in each F1–F4 record.
- `08-ai-guidelines.md` section 2.1 warns AI not to fabricate Unity structure.
- The acceptance criteria that reference Unity artifacts (sprite selection, `AnimatorController`, `Shader`, `Physics2D`) are **historical**; the Python-equivalent criteria live in `05-specifications.md` sections 1.10, 3.5, 3.6, 3.7.

---

### D2 — v4 stands alone; v3 is not modified

**Status:** Accepted.

**Context.** The checkout contains two generations: v3 (the room-based `baseline_game` reference) and v4 (the continuous controller). A decision was needed on whether v4 should modify v3, share code with it, or stand alone.

**Decision.** `src/nur_game/engine/` and `geometry.py` hold NUR's required Pymunk controller and geometry. The other game's package, tests, and assets are removed from **v4 only**. The `v3` folder is not touched.

**Related sub-decision.** Modules with many responsibilities are split into packages (`engine/`, `game/`, `puzzles/`, `art/`, `audio/`, `spawn_manager/`, `sanity/`, `hallucinations/`); data files or cohesive single-purpose modules stay intact. Public names do not change, so old callers continue to work.

**Rationale.** v4 is a revision after visual and gameplay evaluation. Attempting to mix the two controllers produces regressions and duplicate names. Keeping v3 untouched preserves the historical reference and the `tests/nur/` contract (see D8).

**Alternatives rejected.**
- **Modify v3 in place.** Would break `tests/nur/` and lose the comparison baseline.
- **Share code between v3 and v4.** The two controllers have different world models (room-based vs continuous); shared code would need an abstraction layer that neither side needs.
- **Delete v3.** Would remove the regression baseline and the reference implementation.

**Consequences.**
- `03-architecture.md` section 1 states that the other game's package, tests, assets, requirements, and dedicated scripts are removed from v4 only, and that v3 remains separate.
- `08-ai-guidelines.md` section 3.8 says: do not merge `tests/nur/` and `tests/v4/`, and do not delete `baseline_game.py`.

---

### D3 — Continuous world, not separate rooms

**Status:** Accepted.

**Context.** v3 models the world as discrete rooms that swap in and out. The narrative is a continuous journey, and backtracking needs to preserve puzzle state. A decision was needed on whether v4 should continue the room-based model or adopt a continuous world.

**Decision.** Merge 29 regions into a **single 112,360 px world in one Pymunk space**. Region crossing only changes the **narrative address**.

**Rationale.** Reloading the space breaks the identity of crates, gates, and puzzles when the player backtracks. A single space makes checkpointing and backtracking consistent, and it matches the narrative intent (a continuous journey, not disconnected rooms).

**Alternatives rejected.**
- **Keep the room-based model.** Fragments narrative continuity and complicates "opened gates and solved milestones remain open/solved" (FR-05, FR-06).
- **Hybrid: rooms with shared persistent state.** Adds a state-synchronization layer between rooms without removing the discontinuities.
- **Streaming rooms within one physics space.** Would require a streaming layer that the team does not have time to build and test within the course deadline (`06-planning.md` section 4.3).

**Consequences.**
- `03-architecture.md` D-01 and D-02 record this decision at the architecture level.
- `05-specifications.md` section 1.3 states the 29 regions, 112,360 px, and one Pymunk space.
- `05-specifications.md` section 3.8 states that region crossing updates the narrative address only.
- `07-testing.md` TC-RD-01 and TC-CP-01/02 verify the continuous behavior.
- Retry (per `05-specifications.md` section 4.4) must reset nearby triggered machinery without rebuilding the world.

---

### D4 — Front-to-back layer numbering

**Status:** Accepted.

**Context.** The four visual layers can be numbered either by code painting order (back to front) or by the user's mental model of depth (front to back). The two conventions are inverse, and confusing them flips the parallax.

**Decision.** Layer **1 = foreground**, 2 = gameplay, 3 = small objects, 4 = distant background. Painting is done from **back to front** (4 → 3 → 2 → 1).

**Rationale.** Follows the user's way of naming depth, not the code's iteration order. Documentation and `scenery.py` use the same convention to avoid reversing the parallax.

**Alternatives rejected.**
- **Number by painting order (1 = farthest).** Would match the code but contradict the user's mental model; every reader would need a translation table.
- **Use names only ("foreground", "midground", …).** Names are less precise than numbers when cross-referencing camera multipliers.

**Consequences.**
- `04-design.md` section 2.2 uses the front-to-back numbering and explicitly notes that painting runs in reverse order.
- `05-specifications.md` section 1.4 uses the same convention with camera multipliers 1.12 / 1 / .82 / .12.
- `07-testing.md` TC-RD-02 verifies foreground occlusion.

---

### D5 — The lantern protects from monsters, not from machines

**Status:** Accepted.

**Context.** The lantern is both the light source and the protection mechanic. A decision was needed on what it protects against, at what charge, and what remains dangerous.

**Decision.** While the lantern is **carried**, monsters do not attack — **including at zero charge**. Machines (presser, spikes, steam, falling beam, pendulum, saw) and falling remain lethal at all times.

**Rationale.** Light is a commitment and a message of hope, not a health bar. The separation makes monster risk appear only after the player puts the lantern down, while environmental hazards still demand skill. It also avoids the awkward case where a player with a dead lantern is killed by a monster for the sin of having no light — which would be punitive rather than thematic.

**Alternatives rejected.**
- **Lantern protects only when lit (charge > 0).** Would make zero-charge a death sentence and remove the "commitment" reading.
- **Lantern protects from all damage.** Would remove the machines as a pressure source and flatten the gameplay.
- **Lantern protects from monsters only in a radius, whether carried or placed.** Would collapse the "carry vs. place" decision that D5's rationale depends on.

**Consequences.**
- `05-specifications.md` section 1.6 states carried-lantern immunity at any charge, including zero.
- `05-specifications.md` section 3.3 states that carried-lantern immunity holds at any charge, and that placed-radius protection is separate.
- `04-design.md` section 3.2 frames this as "the lantern decision."
- `07-testing.md` TC-MN-04, TC-MN-05, TC-MN-06 verify the three cases (carried at zero, placed inside radius, placed outside radius).

---

### D6 — Generator is the source of truth for content

**Status:** Accepted.

**Context.** The project has 33 platforms (10 categories), 32 obstacles (10 categories), and 26 puzzles (12 categories). Editing these by hand is error-prone, and the JSON files can drift from the tables that describe them.

**Decision.** The tables in `src/scripts/generate_content.py` produce all prefab JSON, `puzzle_index.md`, and library index. Generated files are **not** edited directly.

**Rationale.** 33 + 32 + 26 items are easy to get inconsistent when edited one by one. The generator makes regeneration deterministic and lets the validator check duplicate names and tuning bounds. It also makes content changes reviewable as a table diff rather than as dozens of JSON diffs.

**Alternatives rejected.**
- **Edit JSON directly.** Would work for a single file, but the 91-item set would drift the moment two contributors touch it.
- **One JSON file per category instead of per item.** Would reduce file count but not the consistency problem.
- **A database.** Would add a runtime dependency the project does not need (DR-11, CON-05).

**Consequences.**
- `08-ai-guidelines.md` section 2.3 says: edit `generate_content.py`, run it, validate, run the content tests.
- `05-specifications.md` section 1.9 states that source of truth is `src/scripts/generate_content.py`, and that `assets/content/` is generated.
- `06-planning.md` section 3.5 records O1–O3 as generated content.
- `07-testing.md` TC-ER-02 and the `validate_content.py` step in section 2.2 enforce this.

---

### D7 — Validator reads the real F4 registry

**Status:** Accepted.

**Context.** The puzzle validator needs to know which components exist. It could use a static allowlist, or it could import the actual `nur_game.puzzles.COMPONENT_CLASSES` registry.

**Decision.** `src/scripts/validate_content.py` imports `nur_game.puzzles.COMPONENT_CLASSES` as the allowlist, with a static fallback when run standalone. Tests also build every spec through `PuzzleManager.generate_from_spec()`.

**Rationale.** A duplicated allowlist will fall out of sync the moment F4 changes. Testing runtime generation proves that the catalog and the implementation actually line up, not just that the names match textually.

**Alternatives rejected.**
- **Static allowlist only.** Would pass validation even when a component is renamed in F4 but not in the list.
- **Textual match only.** Would pass when names match but implementations do not build.
- **No allowlist.** Would let the catalog reference components that do not exist.

**Consequences.**
- `05-specifications.md` section 1.8 lists the 22 `COMPONENT_CLASSES` and requires `generate_from_spec()` to build every entry.
- `05-specifications.md` section 5.5 says: if `generate_from_spec()` cannot build a catalog entry, the puzzle must not appear, and the failure must be logged and surfaced by `validate_content.py`.
- `07-testing.md` TC-PZ-06 and TC-PZ-07 verify this.
- `08-ai-guidelines.md` section 3.2 says: do not add a component name to the registry without an implementation.

---

### D8 — Tests are split into `tests/nur/` and `tests/v4/`

**Status:** Accepted.

**Context.** The two test trees cover different world models: `tests/nur/` covers the room-based contract via `baseline_game.Game`; `tests/v4/` covers the continuous controller via `game.Game`. Their `game` fixtures are not interchangeable.

**Decision.** Keep both folders. `pytest.ini` sets `pythonpath = src` and `testpaths = tests`.

**Rationale.** `tests/nur/` tests the old room-based contract through `baseline_game`, while `tests/v4/` tests the continuous controller. Merging them would make the fixtures overwrite each other and hide regressions.

**Alternatives rejected.**
- **Merge into one `tests/` tree.** Would require a fixture-resolution layer; would make failures ambiguous between the two models.
- **Delete `tests/nur/`.** Would lose the regression baseline and contradict D2.
- **Rename `tests/nur/` to `tests/legacy/`.** Cosmetic; does not solve fixture separation, and "legacy" is less precise than the model name.

**Consequences.**
- `08-ai-guidelines.md` section 3.8 says: do not merge them, and do not delete `baseline_game.py`.
- `07-testing.md` section 2.1 states: 254 passed in the current run, 228 in the historical pre-cleanup run, both for the standalone NPC-free controller.

---

### D9 — No git operations

**Status:** Accepted.

**Context.** The checkout is not a git repository. An AI working on the project might default to committing, branching, or opening a PR.

**Decision.** All work is written directly to the working tree. No commit, branch, or PR claims.

**Rationale.** There is no git repository on the checkout. Creating a new repository without a request would change how the user manages the project.

**Alternatives rejected.**
- **Initialize a git repository.** Changes the user's workflow without being asked.
- **Make git available but unused.** Adds a dependency and a path the AI could misuse.

**Consequences.**
- `08-ai-guidelines.md` section 4.6 and 6.2 repeat this rule.
- `06-planning.md` section 6.1 R1 covers the related risk (Unity-to-Python divergence), but D9 itself is about version control, not about stack choice.
- If the checkout becomes a git repository later, this decision must be superseded, not silently edited.

---

### D10 — Folder structure as requested

**Status:** Accepted.

**Context.** The project root could hold code, data, docs, tests, and task notes in many arrangements. The team wanted a layout that separates concerns and keeps paths short.

**Decision.** Root contains only `assets/`, `docs/`, `src/`, `tests/` (plus config files and the venv). Code goes in `src/`, data goes in `assets/content/`, verification evidence goes in `docs/verification/`. Team status notes (`PROJECT-STATUS.md`) and task details (`06-planning.md`) live under `docs/`, so no standalone `tasks/` folder is created.

**Rationale.** Separating code, data, documentation, and testing makes paths short and the role of each folder clear. Moving `PROJECT-STATUS.md` and `06-planning.md` into `docs/` avoids a parallel `tasks/` folder that would compete with `docs/` as a second documentation root.

**Alternatives rejected.**
- **`tasks/` folder for planning.** Would create two documentation roots and make "where do I look?" ambiguous.
- **`content/` at root.** Would put data next to code without a clear separation; `assets/content/` keeps data under a named home.
- **`verification/` at root.** Would put evidence next to code; `docs/verification/` keeps evidence with the documentation set it supports.

**Consequences.**
- `08-ai-guidelines.md` section 3.8 repeats the folder structure and its intent.
- `05-specifications.md` section 1.2 shows the `v4/` tree.
- `06-planning.md` section 8 notes that `PROJECT-STATUS.md` and `06-planning.md` live under `docs/`.

---

## 3. Pending Decisions

These are open questions that still need a decision. They are recorded here so they do not get lost and so AI does not resolve them unilaterally.

### P1 — Cross-platform compatibility (NFR-02)

**Question.** Which desktop operating systems must the build run on before the course deadline?

**Why it is open.** The tested environment is one machine; `07-testing.md` I-01 records that cross-platform compatibility is not yet established.

**Information needed.** Access to Windows, macOS, and Linux targets; a test matrix.

**Who decides.** Project owner, with input from the tester role.

**Review by.** Before `06-planning.md` M8 (documentation complete) and M9 (demo ready).

### P2 — Human playtest scope (I-02)

**Question.** Does the project need a human playtest, or is the accelerated known-solution campaign sufficient evidence for the course submission?

**Why it is open.** `07-testing.md` section 1.5 and I-02 record that the campaign routes are known-solution simulations, not human playtests. The course criteria do not explicitly require a human playtest, but a reviewer might.

**Information needed.** The course rubric; whether the lecturer expects playtest data.

**Who decides.** Project owner, with input from the lecturer.

**Review by.** Before `06-planning.md` M8.

### P3 — Sanity/hallucination package split

**Question.** Do `sanity/` and `hallucinations/` remain separate packages, or merge into one?

**Why it is open.** `03-architecture.md` section 8 and `04-design.md` section 7 both flag this as open. The current split is preserved from v4.

**Information needed.** A measure of cohesion and coupling between the two packages; whether either package has a use case that does not need the other.

**Who decides.** Project owner, with input from the coder role.

**Review by.** Phase 4 (`06-planning.md` section 2.4).

### P4 — Targeted Ruff vs whole-tree Ruff

**Question.** Does `verification/lint.txt` need to expand to a whole-tree Ruff run, or is targeted lint sufficient?

**Why it is open.** `07-testing.md` section 2.7 and I-07 record that the current Ruff check is targeted, not whole-tree. The NUR v4 guidelines explicitly say this is not a whole-tree lint-clean claim.

**Information needed.** The number and severity of lint issues in inherited reference modules.

**Who decides.** Project owner, with input from the coder role.

**Review by.** Phase 4.

### P5 — Documentation language

**Question.** Do `01`–`09` stay in Indonesian, or move to English (or a mix)?

**Why it is open.** The NUR v4 documents are in Indonesian; the merged `04`–`08` drafts are in English. The project needs one answer so future edits are consistent.

**Information needed.** The course's language requirement; whether the lecturer reads English, Indonesian, or both.

**Who decides.** Project owner.

**Review by.** Before `06-planning.md` M8.

### P6 — Spiritfarer reference scope

**Question.** Does the Spiritfarer reference in `04-design.md` section 1.3 stay limited to warmth, color, motion, and depth, or expand?

**Why it is open.** `06-planning.md` section 6.1 R9 records that an over-broad Spiritfarer reference could introduce mechanics Noor does not have (hug, mood management, NPC requests) and cause scope creep.

**Information needed.** None beyond a decision; the current table is already explicit.

**Who decides.** Project owner.

**Review by.** Only if a contributor proposes an expansion; otherwise the table stands.

---

## 4. Decision History & Changes

No decision has been superseded yet. This section is reserved for the first supersession, which will follow the pattern:

```text
D1 — Translate Unity contracts to Python/JSON
Status: Superseded
Reason: <what changed>
Replacement: D<n> — <new decision>
```

When a decision is superseded, the original record stays in section 2 with its status changed to **Superseded** and a link to the replacement. The new decision is added to section 2 with its own rationale and consequences. This keeps the reasoning history intact, which is the point of the file.

---

## 5. What This Document Does Not Cover

- **Requirements** → `02-requirements.md`.
- **Architecture and its own decision list** → `03-architecture.md` section 6 (which summarizes D1–D8 from this file at the architecture level; this file is the authoritative record).
- **Behavior contracts** → `05-specifications.md`.
- **Planning and risks** → `06-planning.md`.
- **Test evidence** → `07-testing.md`.
- **AI working rules** → `08-ai-guidelines.md`.
- **Actual progress** → `docs/PROJECT-STATUS.md`.
- **Notable changes over time** → `docs/CHANGELOG.md`.

---

## 6. Relationship to Other Documents

| Document | Relationship to this file |
|---|---|
| `01-overview.md` | States the project objectives that the decisions serve. |
| `02-requirements.md` | States requirements that constrain the decisions; decisions may narrow them. |
| `03-architecture.md` | Records the structural decisions D1–D8 at the architecture level; this file is the authoritative rationale. |
| `04-design.md` | Records the design decisions D4, D5 at the design level; this file is the authoritative rationale. |
| `05-specifications.md` | Records the behavioral contracts that follow from D3, D5, D6, D7; **wins for implementation numbers**. |
| `06-planning.md` | Records how the decisions are executed; the planning risks (R1–R9) trace back to specific decisions. |
| `07-testing.md` | Records the evidence that the decisions are satisfied; I-01, I-02, I-07 are the pending-decision counterparts of P1, P2, P4. |
| `08-ai-guidelines.md` | Records how AI must respect the decisions; the "do not fabricate Unity structure" rule traces to D1. |

---

## 7. Open Notes

- **The template proposed 5 groups; this document uses 3.** The template's own recommendation was to simplify, because Alternatives and Consequences are already inside each decision record and History is empty until the first supersession. The 3-group structure (Overview, Records, Pending) keeps each decision in one place.
- **D1–D10 are translated from the NUR v4 decision file.** The status of each is **Accepted**. No decision has been superseded; section 4 is a placeholder for the first one.
- **Pending decisions P1–P6** are the open questions surfaced by `06-planning.md` (risks R1, R6, R9), `07-testing.md` (issues I-01, I-02, I-07), and `04-design.md` / `03-architecture.md` (the sanity/hallucinations split). Each names the decision owner and the review point.
- **The "tiebreaker" rule** is stated at the top: this file wins on rationale and direction; `05-specifications.md` wins on implementation numbers. If those two rules ever conflict — e.g., a decision here implies a number that `05-specifications.md` contradicts — the conflict is resolved by adding a new decision, not by silently editing either file.