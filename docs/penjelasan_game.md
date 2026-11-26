# Naskah Presentasi: NÜR — A Memory-Adventure Game

---

## 1. Pembukaan (Slide 1)

**Judul:** NÜR — A Memory-Adventure Game  
**Subtitle:** Deterministic Physics, Procedural Narrative, Vector-Generated Art  
**Tim:** [Nama Tim / Mata Kuliah Grafika Komputer]  
**Versi:** v4.0  

> "NÜR bukan sekadar game — ini eksplorasi bagaimana **determinisme**, **fisika 2D**, dan **generasi aset vektorial** bisa bersatu menciptakan pengalaman yang sama setiap kali dimainkan, namun terasa hidup."

---

## 2. Konsep Inti (Slide 2)

### Apa itu NÜR?

| Aspek | Deskripsi |
|-------|-----------|
| **Genre** | Memory-adventure / atmospheric platformer |
| **Mekanik Utama** | Sanity meter, Wisp companion, Memory projection |
| **Uniknya** | **100% deterministik** — seed `42` → hasil selalu sama |
| **Target Platform** | Desktop (Python + pygame-ce + pymunk) |

### Filosofi Desain
- **Determinism over randomness** — setiap playthrough identik, memungkinkan speedrun, replay, debugging
- **Procedural narrative** — cerita muncul dari sistem, bukan script linier
- **Vector art pipeline** — aset vektorial (pycairo) → PNG → runtime sprite

---

## 3. Arsitektur Sistem (Slide 3)

```
┌─────────────────────────────────────────────────────────────┐
│                      GAME LOOP (60 FPS)                     │
├─────────────┬─────────────┬─────────────┬───────────────────┤
│   INPUT     │  PHYSICS    │   LOGIC     │      RENDER       │
│ (controls)  │  (pymunk)   │ (spawn,     │  (pygame-ce +     │
│             │             │  puzzles,   │   OpenGL shaders) │
│             │             │  sanity)    │                   │
└─────────────┴─────────────┴─────────────┴───────────────────┘
         │            │            │                │
         ▼            ▼            ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                    DETERMINISTIC SEED (42)                  │
│  random.Random(seed) → spawn, puzzles, audio, art, shaders  │
└─────────────────────────────────────────────────────────────┘
```

### Modul Utama (`src/nur_game/`)

| Paket | Fungsi | Library |
|-------|--------|---------|
| `engine/` | World, camera, controls, constants | pymunk, pygame-ce |
| `game/` | Controller, persistence, presentation, UI | pygame-ce |
| `physics.py` | Pymunk space, collision handlers | pymunk |
| `sanity/` | Sanity meter, hallucinations, phantoms | pygame-ce |
| `audio/` | Synthesis (numpy/scipy), playback, music | numpy, scipy, pygame.mixer |
| `spawn/` | Director, spawner, threat system | random (seeded) |
| `puzzles/` | Puzzle registry, components, manager | pymunk |
| `art/` | **pycairo renderer (FR-08)**, legacy pygame art | **pycairo**, pygame-ce |
| `shaders/` | OpenGL pipeline: lighting, parallax, effects, particles | **PyOpenGL + GLSL** |

---

## 4. FR-08: Asset Generation dengan Pycairo (Slide 4)

### Requirement
> **FR-08:** "Game assets are rendered with pycairo" — aset vektorial deterministik.

### Implementasi: `src/nur_game/art/cairo_renderer.py`

```python
# Pipeline rendering vektorial:
RenderContext (cairo.ImageSurface + cairo.Context)
    │
    ├─ draw_rect / draw_circle / draw_ellipse  → primitive shapes
    ├─ draw_radial_glow / draw_linear_gradient → gradients (ember, spine glow)
    ├─ noise_texture()                         → procedural paper grain
    └─ vignette()                              → radial darkening
    │
    ▼
surface.write_to_png()  → PNG 960×540 (deterministic)
```

### 4 Ending Illustrations (Cutscene)

| Key | Tema | Teknik Pycairo Kunci |
|-----|------|---------------------|
| `warmth` | Perapian, kursi, kenangan | `RadialGradient` (ember glow), `draw_rect` (paper), noise texture |
| `fractured` | Bingkai pecah, lensa, bayangan | `draw_rect` stroke, `draw_ellipse` (shadow figures) |
| `labyrinth` | Koridor memori, beacon | Procedural corridors (seeded random), `draw_radial_glow` (beacons) |
| `end` | Sampul buku, cahaya memudar | `draw_radial_glow` (spine), layered rects (cover/page/clasp) |

### Determinisme
```python
rng = random.Random(config.SEED + frame_seed)  # SEED = 42
# Setiap frame → output PNG identik setiap run
```

### Hasil
```
assets/nur/cutscene/
├── warmth.png      (54 KB)
├── fractured.png   (13 KB)
├── labyrinth.png   (5 KB)
└── end.png         (37 KB)
```

> **Keunggulan pycairo vs pygame.draw:**  
> - Resolution-independent (bisa render 4K tanpa quality loss)  
> - True vector gradients (RadialGradient, LinearGradient)  
> - Anti-aliasing sub-pixel (`ANTIALIAS_BEST`)  
> - Reproducible → cocok untuk CI/CD, version control asset

---

## 5. Shader Pipeline (OpenGL/GLSL) (Slide 5)

> **Catatan:** Berpisah dari pycairo. Pycairo = **asset generation (offline)**. Shader = **runtime rendering (GPU)**.

| Modul | Fitur | Teknik GLSL |
|-------|-------|-------------|
| `lighting.py` | Deferred 2D lighting, normal maps | Fragment shader: quadratic falloff, 32 dynamic lights |
| `parallax.py` | Multi-layer depth, camera offset | Vertex shader: layer depth × camera pos |
| `effects.py` | Bloom, CRT, vignette, color grading | Ping-pong FBO, separable blur, scanline pattern |
| `particles.py` | GPU-instanced particles | `glVertexAttribDivisor`, transform feedback |

```glsl
// Contoh: Lighting fragment shader (lighting.py)
uniform sampler2D u_normal_map;
uniform vec2 u_light_pos[32];
uniform float u_light_radius[32];
uniform vec3 u_light_color[32];

void main() {
    vec3 normal = texture(u_normal_map, v_uv).rgb * 2.0 - 1.0;
    float lighting = 0.0;
    for (int i = 0; i < 32; i++) {
        vec2 to_light = u_light_pos[i] - v_world_pos;
        float dist = length(to_light);
        float falloff = 1.0 - smoothstep(0.0, u_light_radius[i], dist);
        lighting += max(dot(normal, normalize(vec3(to_light, 1.0))), 0.0) * falloff;
    }
    fragColor = vec4(u_light_color * lighting, 1.0);
}
```

---

## 6. Sistem Sanity & Narrative (Slide 6)

### Sanity Meter
- Range: 0–100
- Drain: darkness, enemies, time
- Recovery: refuges, wisp proximity, puzzle completion

### Efek Sanity Rendah (Visual + Audio)
| Threshold | Efek |
|-----------|------|
| < 70 | Vignette intensifies, audio low-pass |
| < 50 | Hallucination sprites (phantom enemies spawn) |
| < 30 | Screen distortion, chromatic aberration (CRT shader) |
| < 10 | Memory projections (flashback cutscenes) |

### Memory Projection System
- Triggered di sanity kritis
- Menampilkan "kenangan" sebagai cutscene singkat
- Menggunakan aset pycairo yang sama (`warmth`, `fractured`, dll)

---

## 7. Audio Procedural (Slide 7)

### Synthesis Engine (`audio/synthesis.py`)
```python
# Oscillator + ADSR envelope + filter
def synthesize_tone(freq: float, duration: float, wave: str = "sine") -> np.ndarray:
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    if wave == "sine":
        signal = np.sin(2 * np.pi * freq * t)
    elif wave == "square":
        signal = scipy.signal.square(2 * np.pi * freq * t)
    # ADSR envelope
    signal *= adsr_envelope(len(t), attack=0.01, decay=0.1, sustain=0.5, release=0.3)
    return signal
```

### Layer Musik Adaptif
| Layer | Trigger | Crossfade |
|-------|---------|-----------|
| Ambient | Always | — |
| Tension | Sanity < 50 | 3s fade in |
| Danger | Combat / chase | 1s fade in |
| Relief | Refuge / puzzle solved | 2s fade out |

---

## 8. Determinisme Teknis (Slide 8)

### Mengapa Deterministik?
1. **Reproducible bugs** — seed 42 → bug selalu muncul di frame yg sama
2. **Speedrun friendly** — frame-perfect replay possible
3. **CI/CD friendly** — golden master screenshots otomatis valid
4. **Multiplayer sync** — cuma kirim input, bukan state

### Implementasi
```python
# config.py
SEED = 42
SIZE = (960, 540)

# Setiap sistem pakai seeded RNG sendiri:
rng_spawn = random.Random(SEED + 1000)
rng_puzzle = random.Random(SEED + 2000)
rng_audio = random.Random(SEED + 3000)
rng_art = random.Random(SEED + 4000)  # ← pycairo renderer
rng_shader = random.Random(SEED + 5000) # ← shader noise
```

### Fixed Timestep Physics
```python
# physics.py
FIXED_DT = 1/60
accumulator = 0.0
while running:
    accumulator += dt
    while accumulator >= FIXED_DT:
        space.step(FIXED_DT)  # pymunk deterministic step
        accumulator -= FIXED_DT
```

---

## 9. Demo / Playthrough Flow (Slide 9)

### Alur Presentasi Live (5 menit)

| Waktu | Aksi | Narasi |
|-------|------|--------|
| 0:00 | `python -m nur_game.generate_assets` | "Generate aset pycairo — 4 ending illustration, deterministic" |
| 0:30 | Buka `assets/nur/cutscene/*.png` | "Perhatikan: gradient vektorial, paper grain, vignette — semua pycairo" |
| 1:00 | `python -m nur_game` | "Launch game — seed 42, deterministik" |
| 1:30 | Mainkan Level 1 | "Physics pymunk, wisp companion, sanity meter di HUD" |
| 2:30 | Turunkan sanity (masuk gelap) | "Vignette, CRT shader, hallucination spawn" |
| 3:30 | Selesaikan puzzle | "Puzzle system, memory projection trigger" |
| 4:30 | Ending cutscene | "Aset pycairo ditampilkan — warmth/fractured/labyrinth/end" |
| 5:00 | Restart game | "Sama persis — seed 42" |

---

## 10. Tantangan & Solusi (Slide 10)

| Tantangan | Solusi |
|-----------|--------|
| **Pycairo tidak real-time** | Offline generation → PNG → runtime sebagai texture |
| **Determinisme lintas library** | Setiap subsistem RNG terpisah (`random.Random(seed + offset)`) |
| **Shader + pygame-ce hybrid** | pygame-ce untuk UI/2D, OpenGL FBO untuk shader pass |
| **Procedural audio latency** | Pre-synthesize ke WAV, runtime hanya playback |
| **Asset pipeline FR-08** | `cairo_renderer.py` modular, `generate_assets.py` entry point |

---

## 11. Hasil & Metrik (Slide 11)

| Metrik | Nilai |
|--------|-------|
| Lines of code (src/nur_game) | ~12,000 LOC |
| Python files | 68 |
| Shader files (GLSL embedded) | 5 modules |
| Pycairo renderers | 4 ending frames |
| Deterministic seed | 42 (all systems) |
| Test coverage | pytest: 34 tests pass |
| Asset size (cutscene) | 108 KB total (4 PNG) |
| Build time (generate_assets) | < 2 detik |

---

## 12. Roadmap / Future Work (Slide 12)

- [ ] **Web export** — pygbag / WASM (pycairo → canvas 2D, shader → WebGL)
- [ ] **Level editor** — deterministic layout export
- [ ] **More endings** — pycairo renderer extensible untuk frame baru
- [ ] **Shader hot-reload** — GLSL live coding di runtime
- [ ] **Accessibility** — high contrast mode, reduced motion

---

## 13. Penutup (Slide 13)

### Key Takeaways

1. **Pycairo untuk asset pipeline (FR-08)** — vektorial, deterministik, scalable
2. **OpenGL/GLSL untuk runtime** — lighting, parallax, effects, particles di GPU
3. **Determinisme end-to-end** — seed 42 mengontrol physics, spawn, audio, art, shader
4. **Arsitektur modular** — pisah generate vs runtime, CPU vs GPU, vector vs raster

### Link & Referensi
- Source: `src/nur_game/art/cairo_renderer.py` (FR-08 implementation)
- Docs: `docs/PROJECT_FILES.md` (full file map)
- Requirements: `requirements-nur.txt` (pycairo, pygame-ce, pymunk, numpy, scipy, PyOpenGL)

> **Terima kasih.**  
> Pertanyaan? Demo live? Kode terbuka di `src/`.

---

## Appendix: Quick Reference untuk Q&A

| Pertanyaan | Jawaban Singkat |
|------------|-----------------|
| "Kenapa pycairo bukan SVG?" | Pycairo = Pythonic API, procedural generation mudah, `write_to_png()` native |
| "Bisa runtime pycairo?" | Bisa tapi lambat (CPU). Kami generate offline → PNG → GPU texture |
| "Shader & pycairo conflict?" | Tidak — beda fase: pycairo = build-time, shader = runtime |
| "Determinisme audio?" | numpy/scipy synthesis pakai seeded RNG → WAV pre-render |
| "Scale ke 4K?" | Pycairo render ulang ke 3840×2160 → quality sempurna (vektorial) |

---

*End of presentation script.*