# Noor Memory Board Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the 2×2 sequence puzzle to the opening Rumah region in Noor-Grafkom.

**Architecture:** `MemoryPuzzle` owns playback, repeat input and round state. Controller wiring reuses the existing `Game` event, menu hit-test, and update paths. Presentation uses atlas chrome on the existing Pygame canvas and draws a small marker at the world coordinate.

**Tech Stack:** Python, Pygame, pytest, installed `.venv-nur/Scripts/python.exe`.

**Spec:** [Papan Ingatan Noor](../specs/2026-11-29-noor-memory-board-design.md)

## Global Constraints

- Implement the approved puzzle inside Noor-Grafkom, using the existing native execution preference. Do not touch unrelated work or upgrade dependencies.
- RUMAH, E, fixed 2×2, two or three rounds, digits 1 to 4 and clicks, Esc to leave. No campaign gate, save-format change, or new Cairo asset.

## Review Focus

- A press begun when a tile is disabled cannot activate on release after playback.
- Letterbox bars do not accept input. Tiles, replay and leave share the canvas transform.
- Reopening after closing starts a fresh session and leaves the world in place.
- Wrong input replays the same round, and test seeds reach both round totals.
- Time, physics and charge do not advance while the board is open.

### Task 1: Model and live board

**Files:** Create `src/nur_game/memory_puzzle.py`, `tests/v4/test_memory_board_controls.py`; keep the existing `tests/v4/test_memory_board.py` unchanged. Modify `game/controller.py`, `game/presentation.py`, `game/ui/layout.py`, and `game/ui/overlay.py` under `src/nur_game/`; document the input in `README.md`.

**Interfaces:** `MemoryPuzzle(rng: Random | None = None)` exposes `phase` (`show`, `input`, `retry`, `won`), `round_total`, `round_number`, `sequence`, `entered`, `highlighted`, `update(dt)`, `choose(index)`, and `replay()`. Station `(344, 438)` in region 0. `layout.memory_buttons()` returns four row-major cells plus replay and leave. Board state is `memory`.

- [ ] **Verify red.** Run the existing board tests and control regression. Expect `nur_game.memory_puzzle` unavailable before implementation.
- [ ] **Implement model and integration.** Present all four positions sequentially with distinct gaps; accept a choice only in `input`; match each position before advancing, and retry with the same order. Route current atlas click and keyboard controls in the board state and stop simulation during playback and input. Use the same geometry for drawing and hit testing.
- [ ] **Verify green.** Run `pytest -q tests/v4/test_memory_board.py tests/v4/test_memory_board_controls.py` and the v4 regression suite. Render a real SDL frame, check palette contrast and click-through, and run `git diff --check`. Use a disposable save path for tests.
