# 08 — AI Guidelines

This document defines how humans and AI agents should work on the v4 checkout: how to understand it, change it, verify it, and report on it. The goal is to keep changes verifiable and to avoid breaking the contracts recorded in `09-decisions.md`.

**Scope.** This document is conceptual and cross-project: it explains roles, principles, workflow, standards, and reporting. Repository-specific operational instructions belong in `AGENTS.md`. If the two conflict, `AGENTS.md` wins for operational commands; this document wins for principles.

---

## 1. AI Role & Responsibilities

### 1.1 Role

An AI working on Noor acts as a **developer, reviewer, and documentation maintainer** — not as a product owner, not as a designer of the game's vision, and not as a source of medical or clinical claims. The AI's job is to make changes that fit the existing contracts, and to report honestly on what it did and did not verify.

### 1.2 Allowed tasks

- Read and reason over the documentation set (`01`–`09`, `README.md`, `PROJECT-STATUS.md`, `CHANGELOG.md`).
- Inspect the source tree, tests, and generated content.
- Edit source, tests, and documentation, respecting the contracts in `05-specifications.md` and the decisions in `09-decisions.md`.
- Run the validation commands listed in section 4.
- Produce honest reports distinguishing automated pilot evidence from human playtest evidence.

### 1.3 Tasks requiring human approval

- Changing the direction of the project (e.g., reintroducing Unity artifacts, changing the world model, changing the palette).
- Changing `09-decisions.md` contracts.
- Introducing a new dependency not already listed in `requirements-nur.txt`.
- Changing the public API of `nur_game.<name>` packages.
- Changing the puzzle catalog beyond what the generator and validator accept.
- Any claim that the game is "artistically finished," "accessible," or "medically effective" — these are outside the AI's authority.

### 1.4 Prohibited actions

- Creating fake Unity projects, empty `.cs` files, or placeholder `Assets/` directories to "satisfy the structure." See section 3.1.
- Adding component names to the puzzle registry without implementations, just to make the validator pass. See section 3.2.
- Claiming commits, branches, or pull requests when the checkout is not a git repository. See section 6.2.
- Claiming subjective quality (art, audio, pacing, narrative impact, accessibility) that has not been tested.
- Editing generated content files directly instead of editing `generate_content.py`. See section 3.3.

---

## 2. Project Context & References

### 2.1 Recognize this checkout

This is a **Python/Pygame** game, not a Unity project. There is **no** `Assets/`, no `.cs`, no `.prefab`, no `.unity`, no `.controller`, and no Unity `GameManager` or `LanternController`. The task specifications in `06-planning.md` reference Unity terms; translate them to Python/JSON equivalents per `05-specifications.md`.

**Do not** create a fake Unity project, empty `.cs` files, or placeholder `Assets/` directories "to satisfy the structure." That adds files without adding function and fails at runtime. The Freebuff list's own instruction ("Jangan membuat file Unity tiruan") is preserved here as a hard rule.

### 2.2 Reading order

Read in this order before changing anything:

1. `README.md` — introduction and how to run the project.
2. `PROJECT-STATUS.md` — current project state.
3. `01-overview.md` through `07-testing.md` — the full documentation set.
4. `09-decisions.md` — decisions already agreed and locked.
5. `AGENTS.md` — repository-specific operational instructions.
6. Source code and configuration — the actual implementation state.

If a document and the source disagree, **the source and the tests win**, and the document should be updated to match. If two documents disagree, the higher-numbered document (`09` > `08` > `07` …) generally carries the more recent decision, but `09-decisions.md` is the tiebreaker.

### 2.3 Source of truth for content

- `src/scripts/generate_content.py` is the **only** place to edit platform, obstacle, and puzzle tables.
- Files in `assets/content/platforms/generated/`, `assets/content/obstacles/generated/`, `puzzle_index.md`, and the library index are **generated output**. Do not edit them directly. Fix the table, then run the generator.
- `assets/content/puzzles/schema.json` and `README.md` inside `assets/content/` are written by hand and may be edited directly.

Always run this sequence after changing content:

```bash
.venv-nur/bin/python src/scripts/generate_content.py
.venv-nur/bin/python src/scripts/validate_content.py
.venv-nur/bin/python -m pytest -q tests/v4/test_content_catalogs.py
```

### 2.4 Source of truth for behavior

- `05-specifications.md` is the behavioral contract.
- `03-architecture.md` is the structural contract.
- `09-decisions.md` records why the contracts are what they are.

If an AI is about to change behavior, it must read the corresponding section in `05-specifications.md` and, if the change is architectural, the corresponding decision in `09-decisions.md`.

---

## 3. Working Principles & Rules

### 3.1 Do not fabricate structure

The checkout is what it is. If a spec references a file that does not exist, the correct response is to **translate the spec to the Python equivalent** (per `05-specifications.md`) or to **report the mismatch**, not to create a placeholder file. A placeholder file that is not used is a net negative: it increases surface area, misleads readers, and fails at runtime.

### 3.2 Validation must touch real implementation

`src/scripts/validate_content.py` reads `nur_game.puzzles.COMPONENT_CLASSES` as the component allowlist. If an F4 component is added or removed:

- Update the catalog **and** the registry together.
- The test `test_puzzle_catalog_matches_f4_registry` will reject mismatches.
- **Do not** add a component name to the registry without an implementation just to make the validator pass.

### 3.3 Generated content is not hand-edited

Generated files are outputs. The generator is the input. If a generated file is wrong, the generator is wrong. Fix the generator, regenerate, and re-validate. If a generated file must differ from what the generator produces, that is a decision for `09-decisions.md`, not a local edit.

### 3.4 Paths and imports

- Use constants from `src/nur_game/config.py`. `ROOT` is already `Path(__file__).resolve().parents[2]` because the package lives under `src/`.
- **Do not** use `Path("content")`, `Path("docs")`, or any other path relative to the working directory. `load_puzzle_catalog()` already uses `config.CONTENT_DIR`; tests prove the catalog is still readable from `/tmp`.
- `pytest.ini` sets `pythonpath = src`. Run pytest from the v4 root with `.venv-nur/bin/python -m pytest -q`, not `python tests/...`.
- Scripts that run directly but import `nur_game` need `PYTHONPATH=src` unless they use the launcher.

### 3.5 Module splitting

Modules with several responsibilities (world creation, simulation, rendering, storage, CLI) are split into packages with one file per concern. Public names remain exported from `nur_game.<name>` so callers do not change. Files that are genuinely single-purpose and cohesive (the `story.py` table, `levels.py`, `scripts/generate_content.py`, the puzzle component table) are **not** split just because they are long.

### 3.6 Do not change what you were not asked to change

A task has a boundary. Changing unrelated code, renaming unrelated modules, or "tidying up" code outside the task scope makes review harder and risks breaking contracts. If a change outside the scope is genuinely needed, report it and ask, do not do it silently.

### 3.7 Do not add dependencies casually

A new dependency changes the environment contract in `05-specifications.md` section 1.1 and the risk profile in `06-planning.md`. Ask before adding one. The existing stack (Python, `pygame-ce`, `pymunk`, `numpy`, `scipy`, `pytest`, `pycairo`, `ruff`) is intentional.

### 3.8 Folder structure

```text
assets/  → assets and content data (not code)
docs/    → numbered documentation + verification evidence
src/     → nur_game package, scripts, launcher
tests/   → nur/ (legacy regression) and v4/ (continuous + content)
```

Add a new folder only when there is a real need, then record it in `README.md` and `05-specifications.md`. The two test subfolders are deliberately separate because their `game` fixtures have different contracts: `tests/nur` uses `baseline_game.Game` (room-based), `tests/v4` uses `game.Game` (continuous). **Do not merge them and do not delete `baseline_game.py`.**

---

## 4. Workflow & Execution Guidelines

### 4.1 Workflow

```text
Understand Task
      ↓
Inspect Project
      ↓
Analyze Requirements
      ↓
Create Implementation Plan
      ↓
Execute Changes
      ↓
Verify & Test
      ↓
Update Documentation
      ↓
Report Results
```

### 4.2 Before starting

- Read `AGENTS.md` and `PROJECT-STATUS.md`.
- Read the section of `05-specifications.md` that covers the change.
- Read the relevant decision(s) in `09-decisions.md`.
- Check that the checkout is not a git repository (see section 6.2) and that no commit/branch claim is appropriate.

### 4.3 When to ask

Ask before continuing when:

- The change would touch `09-decisions.md` contracts.
- The change would add a dependency.
- The change would create a new folder or a new public API.
- The task description references a Unity artifact that has no Python equivalent.
- Two documents disagree and the tiebreaker in section 2.2 does not resolve it.

### 4.4 Verification before reporting done

Run at minimum:

```bash
.venv-nur/bin/python src/scripts/validate_content.py
.venv-nur/bin/python -m pytest -q
.venv-nur/bin/python src/play_nur.py --headless --frames 120 --no-save --mute --report /tmp/smoke.json
```

Report the results **as they are**. Distinguish "verified by automated pilot" from "human playtest"; see the quality boundaries in the root `README.md` and in `07-testing.md`. Do not claim artistic quality, accessibility, or medical effect that has not been tested.

### 4.5 Documentation update

If the change affects behavior, structure, design, or planning, update the corresponding document. Do not leave a doc describing a state that no longer exists. If a change is purely internal, the docs may not need updating, but the `CHANGELOG.md` should still record it.

### 4.6 Commit and branch claims

This checkout is **not a git repository**. Do not claim to have committed, branched, or opened a pull request. Describe changes as files written in the working tree. If a git repository becomes available later, use the normal flow then — not now.

---

## 5. Code, Quality & Documentation Standards

### 5.1 Code standards

- Follow the existing patterns in `src/nur_game/`: one concern per file inside a package, public names exported from `nur_game.<name>`.
- Use `config.py` constants for paths; do not hardcode.
- Keep component files under 200 lines where practical; if a component grows, split its behavior into helper functions or a sub-module.
- Prefer clear names over short names. `05-specifications.md` already names the concepts; reuse those names.
- Do not silence exceptions; per `05-specifications.md` section 5.7, missing required assets must fail with a clear error identifying the missing path.

### 5.2 Quality standards

- No new test failure. If a test fails and the change is correct, the test needs updating — and that update is itself a decision, not a silent edit.
- No new lint failure in the files you touch. The Ruff check in `verification/lint.txt` is targeted; keep it that way.
- No new generated file drift. `generate_content.py` output must match the checked-in files.
- No regression in the campaign route. If a change affects gameplay, re-run `playtest_continuum.py` and record the result.

### 5.3 Documentation standards

- `docs/README.md` is the index; links inside it are relative to `docs/`.
- Filenames follow the pattern `NN-topic.md` exactly as in `01-overview.md`. **Do not** write `02-requirements.md` (plural) or create `docs/docs/`.
- `verification/` lives inside `docs/`. `VERIFICATION.md` was renamed to `07-testing.md`; `ARCHITECTURE.md` was renamed to `03-architecture.md`. Update links if a file is moved.
- Documentation is written in the same language as the document it edits. Do not silently translate a document; if a translation is requested, it is a separate task.

### 5.4 Security and safety

- No network calls. The project is offline by contract (`02-requirements.md` CON-05).
- No user data collection (`02-requirements.md` DR-12).
- No claims of medical effect. `05-specifications.md` section 1.7 and `02-requirements.md` AC-17 require the disclaimer to remain in place.

### 5.5 Definition of done

A task is done when:

1. The change fits the relevant contract in `05-specifications.md` and the relevant decision in `09-decisions.md`.
2. The verification sequence in section 4.4 passes.
3. Documentation is updated or explicitly noted as unchanged.
4. The report (section 6) is honest about what was and was not verified.

---

## 6. Communication & Reporting

### 6.1 Reporting format

A report should state, in this order:

1. **What was asked.** One sentence.
2. **What was changed.** Files, with a one-line reason each.
3. **What was verified.** Commands run and their results.
4. **What was not verified.** Pilot vs. human, targeted lint vs. whole-tree, fixture vs. guarantee.
5. **Open items.** Anything that needs a decision or a follow-up.

Do not bury uncertainty. If a result is a fixture, say "fixture." If a run is a known-solution simulation, say "known-solution simulation." If something is a caveat, lead with it.

### 6.2 Honest claims

- **No commit/branch/PR claims.** This checkout is not a git repository (section 4.6). If the checkout later becomes a git repository, this rule may be revised in `09-decisions.md`.
- **No quality claims.** Do not say "the game looks good" or "the audio is balanced." Say "the visual capture review at 960×540 shows X" or "the offline mix passes PCM headroom/endpoints."
- **No medical claims.** Do not say the game "helps" or "educates effectively." Say "the educational content is present and the disclaimer is in place," per `02-requirements.md` AC-08 and AC-17.
- **No cross-hardware performance claims.** The runtime probe reflects one machine and one load. Say so.

### 6.3 When something fails

If a test fails, a validator fails, or a pilot aborts, report the failure with:

- The command that failed.
- The error message (verbatim, or the relevant line).
- The state of the working tree.
- Whether the failure is expected (e.g., a known limitation in `07-testing.md` section 6.3) or new.

Do not retry silently. Do not "fix" a test by weakening it without saying so. If a waiver is needed, route it through `09-decisions.md`.

### 6.4 Relationship to `AGENTS.md`

`08-ai-guidelines.md` (this document) and `AGENTS.md` have different jobs:

| `08-ai-guidelines.md` | `AGENTS.md` |
|---|---|
| Conceptual, cross-project guidance | Operational instructions for AI |
| Principles and responsibilities | Concrete rules to follow |
| Expected workflow | Repository-specific commands |
| Reusable across projects | Specific to this repository |

Example:
- This document says: *an AI must understand the documentation before changing the project.*
- `AGENTS.md` says: *before changing code, read `docs/03-architecture.md` and `docs/05-specifications.md`; run `npm test` after changes.*

Keep the two consistent. If `AGENTS.md` needs a rule that is not in this document, add it to `AGENTS.md` first; if the rule generalizes, promote it here.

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
| `08-ai-guidelines.md` | How AI and humans should work on the project |
| `09-decisions.md` | Why the contracts are what they are |
| `AGENTS.md` | Repository-specific operational instructions for AI |

---

## 8. Open Notes

- **Keep this document short.** The six sections are the frame. Do not let it grow into a second `AGENTS.md`. Language-, framework-, or tool-specific rules go in `AGENTS.md` unless they generalize.
- **The "not a git repository" rule** is preserved from the NUR v4 guidelines. If the checkout becomes a git repository, this rule should be revised in `09-decisions.md` and this section updated.
- **The module-splitting guidance** in section 3.5 is a principle, not a hard line limit. The 200-line figure in `06-planning.md` F4 is a guideline; the real criterion is cohesion and readability.
- **The two test subfolders** (`tests/nur` and `tests/v4`) are intentional and should not be merged. Their `game` fixtures have different contracts.
- **`AGENTS.md` is the operational companion.** If the two documents drift, the operational document wins for commands; this document wins for principles. Reconcile drift in `09-decisions.md`.