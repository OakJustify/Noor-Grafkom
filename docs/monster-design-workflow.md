# Procedural Monster Design Module

## Workflow

1. **Input identity**
   - Use `(kind, home, region)` as the stable encounter identity.
   - Convert it to a deterministic integer seed with `design_seed_for()`.

2. **Generate design data**
   - `generate_monster_design(seed)` creates a frozen `MonsterDesign`.
   - The design contains body plan, palette, scale, limb count, accessories, eye count, and motion style.
   - The same seed always produces the same design.

3. **Render once and cache**
   - `render_monster_design()` draws one frame with `Ink`.
   - `functools.lru_cache` stores `(design, frame, facing_right)` surfaces.
   - Left-facing variants are cached separately instead of being regenerated.

4. **Integrate with encounters**
   - `Encounter` stores `design_seed`.
   - `Encounter.design` lazily returns the generated `MonsterDesign`.
   - `EncounterDirector.draw()` renders the design sprite and applies `design.scale`.

5. **Preserve gameplay behavior**
   - `kind` still controls AI, speed, attack range, terrain rules, and unlock logic.
   - Visual variety does not change collision, movement, or difficulty.

## Flowchart

```mermaid
flowchart TD
    A[Encounter created] --> B[design_seed_for kind, home, region]
    B --> C[generate_monster_design seed]
    C --> D[Frozen MonsterDesign]
    D --> E[render_monster_design design, frame, facing]
    E --> F{lru_cache hit?}
    F -- yes --> G[Reuse cached surface]
    F -- no --> H[Draw body plan with Ink]
    H --> I[Add accessories and eyes]
    I --> J[Cache surface]
    J --> G
    G --> K[Apply design.scale in EncounterDirector.draw]
    K --> L[Blit to screen]
```

## Module Layout

- `src/nur_game/monsters/designs.py`
  - `MonsterDesign`
  - `generate_monster_design()`
  - `design_seed_for()`
  - `creature_sprite_for_design()`
  - body-plan renderers
- `src/nur_game/monsters/__init__.py`
  - public exports
- `src/nur_game/encounters.py`
  - `Encounter.design_seed`
  - `Encounter.design`
  - design-aware draw path
