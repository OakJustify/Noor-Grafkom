# Noor Debug Mode Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Jump to a live Noor puzzle during a local debug session without contaminating the campaign save.

**Architecture:** `game/debug.py` owns the waypoint tuple and keyboard selection. `ContinuousWorld` validates landings and moves the existing player body; `Game` owns camera, active quest, and the arrival hook, and delegates drawing to the existing atlas UI.

**Tech Stack:** Python, Pygame, Pymunk, pytest; use `.venv-nur/Scripts/python.exe` on Windows.

**Spec:** [Debug Mode untuk Noor](../specs/2026-11-29-noor-debug-mode-design.md)

## Global Constraints

- `python main.py --debug` is opt-in and disables save writes for the session. `--continue` can read, not write.
- `F1` toggles; `PageUp` and `PageDown` cycle; `Enter` teleports; `Esc` closes. Numeric input is reserved for gameplay.
- Keep the existing physics space, quest progress, open gates, inventory, and normal run behavior. No new dependencies or assets.
- Build against the current checkout. Preserve existing local hunks; do not stage them, stash them, or switch branches to land the feature.

## Review Focus

- A moved crate blocks the precise point: use a supported, clear point within the same puzzle region (Task 1).
- A wall blocks every nearby point, or the target has no floor: reject before changing any player state (Task 1).
- NUR is attached to a rope or crate: remove the constraint and clear motion before resuming physics (Task 1).
- Save operations after a debug jump must leave the real checkpoint byte-for-byte unchanged (Task 2).
- Debug shortcuts during the ordinary game, journal, or pause must not hijack the existing controls (Task 2).

---

### Task 1: Waypoint data and collision-safe relocation

**Files:** Create `src/nur_game/game/debug.py` and `tests/v4/test_debug_teleport.py`. Modify `src/nur_game/continuum.py` (`ContinuousWorld`, before `step`).

**Interfaces:** Export `PuzzleWaypoint(id: str, name: str, position: tuple[float, float])`, `PUZZLE_WAYPOINTS: tuple[PuzzleWaypoint, ...]`, and `ContinuousWorld.try_teleport_player(position: tuple[float, float]) -> bool`. Construct a waypoint at the first ordered node of each live quest plan, or 48 px to the left of the Dapur plate at y=430. Use `region-{index + 1:02d}` for the ID.

- [ ] **Write failing tests.** `test_campaign_waypoints_land_safely` asserts 13 unique nonempty IDs, first waypoint Dapur, all landing checks succeed in both perception phases, and fixed steps leave the player grounded, alive, and in the same space. `test_teleport_uses_nearby_clearance` inserts an obstacle at the anchor and checks a supported landing within 56 px. `test_teleport_rejects_blocked_or_unsupported_destination` checks all offsets blocked or no floor and asserts `not moved` with unchanged body position and velocity. `test_teleport_releases_constraint_and_clears_motion` sets a real Pymunk grab joint, force, velocity, rotation, contact and jump data, then asserts the joint is absent and the transient values are reset.
- [ ] **Verify red.** Run `.venv-nur/Scripts/python.exe -m pytest -q tests/v4/test_debug_teleport.py`. Expect missing debug waypoint/teleport API, not a fixture error.
- [ ] **Implement the registry and world method.** Query a detached copy of the exact current Pymunk hull (including shape radius), using the player's collision filter. Try X offsets `0, -32, 32, -56, 56` within the target's region. Reject non-finite/out-of-world targets, solid overlaps, and points without a floor within 24 px of the hull's lower edge. Only after validation, release the grab, move the same body, clear motion/contact, reindex its shapes, and refresh the world region and active quest.
- [ ] **Verify green.** Re-run `tests/v4/test_debug_teleport.py` and `tests/v4/test_continuum.py`. Expect all assertions to pass.
- [ ] **Review the slice.** Keep gameplay retry behavior unchanged. Do not commit unrelated working-tree changes.

### Task 2: Overlay, input, save protection and arrival hook

**Files:** Modify `src/nur_game/game/debug.py`, `src/nur_game/game/controller.py` (`__init__`, `event`, `update`, arrival hook), `src/nur_game/game/cli.py`, `src/nur_game/game/presentation.py`, `src/nur_game/game/ui/overlay.py`, and `README.md`. Create `tests/v4/test_debug_mode.py`.

**Interfaces:** Consume Task 1's `PuzzleWaypoint`, `PUZZLE_WAYPOINTS`, and `ContinuousWorld.try_teleport_player`. Add `DebugMode(waypoints: tuple[PuzzleWaypoint, ...] = PUZZLE_WAYPOINTS)` with `is_open`, `index`, `selected`, `error`, and `handle_key(key: int, teleport: Callable[[PuzzleWaypoint], bool]) -> bool`; `Game(..., debug: bool = False)`; `Game.teleport_to_puzzle(waypoint: PuzzleWaypoint) -> bool`; and `Game.on_teleport_to_puzzle(waypoint: PuzzleWaypoint) -> None`.

- [ ] **Write failing tests.** `test_f1_and_escape_only_control_debug_panel_during_play` covers F1 off/on, Escape, normal pause/journal, and a frozen simulation when open. `test_page_keys_wrap_and_enter_arrives_once` presses both page keys and Enter through `Game.event`, asserts the hook observes the new room, quest and camera exactly once, and verifies unchanged puzzle and inventory progress. `test_invalid_waypoint_shows_error_without_calling_hook` asserts the panel stays open and player stays in place. `test_empty_registry_draws_without_an_enter_action` renders the panel with no destinations. `test_debug_session_never_writes_checkpoint` patches `config.SAVE_PATH` to a disposable valid checkpoint, loads it, jumps and quits, and asserts the bytes are unchanged.
- [ ] **Verify red.** Run `.venv-nur/Scripts/python.exe -m pytest -q tests/v4/test_debug_mode.py`. Expect missing debug input/API.
- [ ] **Wire controller and CLI.** Gate debug at construction, before any save can be written. Consume debug controls only during play and freeze game input/simulation while the overlay is open. On success synchronize the room and clamped camera, clear pending input and stale animation/death state, then call the no-op overridable hook. Keep the panel open on failure. Expose `--debug` in CLI help.
- [ ] **Draw the panel and document controls.** Render with existing opaque atlas panel and typography, including the selected destination, an empty/error state, and keyboard hints. Do not add mouse affordances. Document the launch command and the `on_teleport_to_puzzle` signature in the README.
- [ ] **Verify green.** Run the new suites and normal UI, persistence and traversal tests. Smoke-test `python main.py --debug --headless --frames 2 --mute`. Render closed, open, attempted blocked, and post-teleport frames from real Pygame events; inspect text fit, contrast, and keyboard behavior. Run `git diff --check`; report unrelated baseline failures separately.
- [ ] **Review the slice.** Make sure the diff excludes unrelated in-progress work and no real save file was changed.
