# Bug Reports — NÜR v4

> Generated from test run failures and static analysis.  
> **Status legend:** 🔴 Open | 🟡 In Progress | 🟢 Fixed | ⚪ Won't Fix

---

## Summary

| Category | Count |
|----------|-------|
| Import/Module Missing | 5 |
| Runtime Crash | 2 |
| Test Infrastructure | 3 |
| **Total** | **10** |

---

## 🔴 BUG-001: Missing Module `nur_game.hallucinations`

**Severity:** High (blocks test collection)  
**File:** `tests/nur/test_hallucinations.py:10`  
**Error:**
```python
from nur_game.hallucinations import HallucinationState, hypercube_projection
ModuleNotFoundError: No module named 'nur_game.hallucinations'
```

**Root Cause:** Test imports a module that doesn't exist in `src/nur_game/`. Likely renamed to `sanity/phantoms.py` or `sanity/effects.py`.

**Affected Tests:** `test_hallucinations.py` (collection error)

**Fix Options:**
1. Create `src/nur_game/hallucinations.py` with exports from `sanity/`
2. Update test to import from actual module (`sanity.phantoms`, `sanity.effects`)
3. Remove test if functionality deprecated

---

## 🔴 BUG-002: Missing Module `nur_game.threats`

**Severity:** High (blocks test collection)  
**File:** `tests/nur/test_protection.py:7`  
**Error:**
```python
from nur_game.threats import Threat, ThreatDirector
ModuleNotFoundError: No module named 'nur_game.threats'
```

**Root Cause:** Test imports `threats` but actual module is `spawn/threats.py` (subpackage).

**Affected Tests:** `test_protection.py` (collection error)

**Fix:** Update import:
```python
from nur_game.spawn.threats import Threat  # ThreatDirector may not exist
```

---

## 🔴 BUG-003: Missing Module `nur_game.spawn.illustration`

**Severity:** High (runtime crash in test)  
**File:** `src/nur_game/spawn/threats.py:89`  
**Error:**
```python
from .illustration import shadow_sprite
ModuleNotFoundError: No module named 'nur_game.spawn.illustration'
```

**Root Cause:** `threats.py` tries to import local `illustration` module that doesn't exist.

**Affected Tests:** `test_art.py::test_all_rooms_render_at_zero_light`

**Fix Options:**
1. Create `src/nur_game/spawn/illustration.py` with `shadow_sprite`
2. Move `shadow_sprite` to `art/` and update import
3. Inline the sprite drawing code in `threats.py`

---

## 🔴 BUG-004: Missing Module `nur_game.hallucinations` (Second Reference)

**Severity:** High  
**File:** Likely in `sanity/` or `spawn/` code referencing hallucinations  
**Note:** May be same root cause as BUG-001. Search codebase for `from nur_game.hallucinations`.

---

## 🔴 BUG-005: Missing Module `nur_game.protection`

**Severity:** Medium  
**File:** Referenced in `test_protection.py`  
**Note:** `ThreatDirector` import suggests a `protection` module or class that may have been renamed.

---

## 🟡 BUG-006: Test Collection Errors Block Full Suite

**Severity:** Medium  
**Impact:** 2 test files fail to collect → 233 tests not fully run  
**Workaround:** Run with `--ignore`:
```bash
pytest --ignore=tests/nur/test_hallucinations.py --ignore=tests/nur/test_protection.py
```

---

## 🟡 BUG-007: Pygame Video Driver Warning in Tests

**Severity:** Low  
**Output:** `pygame-ce 2.5.8 (SDL 2.32.10, Python 3.14.9)` printed on every test run  
**Cause:** `generate_assets.py` sets `SDL_VIDEODRIVER=dummy` but tests don't.  
**Fix:** Add to `pytest.ini` or `conftest.py`:
```ini
[pytest]
env =
    SDL_VIDEODRIVER = dummy
```

---

## 🟡 BUG-008: Test Timeout (Long-Running Tests)

**Severity:** Medium  
**Symptom:** `pytest` timed out after 180s on full suite  
**Likely Cause:** Integration tests launching full game loop without timeout.  
**Fix:** Add `@pytest.mark.timeout(30)` to slow tests or use `pytest-timeout` plugin.

---

## 🟡 BUG-009: Shader Modules — No Tests Exist

**Severity:** Low (coverage gap)  
**Modules:** `src/shaders/{core,lighting,parallax,effects,particles}.py`  
**Issue:** Zero test coverage for new shader system.  
**Recommendation:** Add `tests/shaders/` with:
- `test_core.py` — ShaderProgram compile/link, uniform setting
- `test_lighting.py` — LightingSystem add/remove lights, uniform arrays
- `test_parallax.py` — ParallaxLayer depth sorting, camera offset
- `test_effects.py` — EffectChain bloom/CRT/vignette enable/disable
- `test_particles.py` — ParticleSystem emit/update/draw cycle

---

## 🟡 BUG-010: Pycairo Renderer — No Tests Exist

**Severity:** Low (coverage gap)  
**Module:** `src/nur_game/art/cairo_renderer.py`  
**Issue:** Zero test coverage for FR-08 implementation.  
**Recommendation:** Add `tests/art/test_cairo_renderer.py`:
- Test `RenderContext` primitives (rect, circle, ellipse, line)
- Test gradients (radial, linear) produce expected color stops
- Test `noise_texture` deterministic output with fixed seed
- Test `generate_all` writes 4 PNG files
- Golden master: compare PNG checksums against known-good

---

## Fixed / Resolved (This Session)

| Bug | Fix Applied |
|-----|-------------|
| Pycairo not in requirements | Added `pycairo>=1.23,<2` to `requirements-nur.txt` |
| `generate_assets.py` used pygame not pycairo | Rewrote to delegate to `cairo_renderer.generate_all()` |
| Missing `art/cairo_renderer.py` | Created full implementation with 4 ending renderers |
| Relative import errors in shaders | Fixed `from ..shaders` → `from .core` in all 4 submodules |
| Cairo import guarded by TYPE_CHECKING | Changed to `try/except ImportError` for runtime |

---

## Recommended Priority Order

1. **BUG-003** — Runtime crash in `threats.py` (blocks art tests)
2. **BUG-001** / **BUG-002** — Test collection errors (blocks CI)
3. **BUG-007** — Test env config (easy fix, reduces noise)
4. **BUG-009** / **BUG-010** — Add test coverage for new systems
5. **BUG-008** — Investigate timeout root cause

---

## Notes for Developers

- Run `grep -r "from nur_game.hallucinations" src/` to find all references to missing module
- Run `grep -r "from nur_game.threats" tests/` to find all test references
- Check `src/nur_game/spawn/__init__.py` for what's actually exported
- The `sanity/` package likely replaced `hallucinations` — verify exports in `sanity/__init__.py`

---

*Last updated: 2026-11-26 (v4 session)*  
*Generated by: Hermes Agent during FR-08 implementation*