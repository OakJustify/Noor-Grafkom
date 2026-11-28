# prc-audio

Implementation of `BLUEPRINT.md`: hybrid procedural audio for NOOR. Events are
synthesised per trigger; ambience and music are seamless layered loops mixed by
sanity, biome and aggression; one DSP preset colours the whole scene.

## Usage

```python
from src.procedural_generation.prc_audio import AudioEngine

engine = AudioEngine(seed=42)
engine.update_environment(sanity=42, biome="cave", depth=0.8)

step = engine.trigger_event("FOOTSTEP", {"material": "stone", "variant": 2, "speed": 0.7})
call = engine.trigger_event("CREATURE_CALL", {"profile": "predator", "state": "chase"})

beds = engine.scene()          # {"ambience": stereo, "music": stereo}  (8 s / 12 s loops)
engine.bake()                  # writes assets/audio/footsteps/*.wav
```

`sanity` accepts 0..100, an `int` stage 1..4, or an intensity 0..1 (see
`config.normalize_sanity`). `stage`/`intensity` keywords are unambiguous.

## Layout

| file | role |
| --- | --- |
| `engine.py` | `AudioEngine` API from blueprint §6 |
| `synth.py` | source-filter creature vocaliser (§4) |
| `foley.py` | footsteps/impacts, sample library baking (§3) |
| `ambience.py` | core/life/sanity biome layers (§2.1) |
| `music.py` | melodic/tension/void music layers (§2.2) |
| `dsp.py` | filters, formants, reverb, saturation, bit-crush (§5) |
| `profiles.py` | `AudioProfile` + `data/audio/creature_profiles.json` (§8.2) |

Data lives in `data/audio/materials.json` and `data/audio/creature_profiles.json`;
baked samples go to `assets/audio/footsteps/`.

## Determinism

Every render is a pure function of its arguments plus the fixed engine seed;
callers create variation with an explicit `variant` index, never with hidden
randomness. Re-running the same call produces byte-identical audio.

## Tests

```bash
python -m pytest -q src/procedural-generation/prc-audio/tests
```
