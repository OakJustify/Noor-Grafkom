# Layer 5 — Far Background / Parallax Background (Paling Belakang)

**Render Order**: Pertama (paling belakang)
**Scroll Factor**: 0.0 – 0.3 (sangat lambat, menciptakan ilusi depth)
**Z-Index**: Terendah

---

## Fungsi
Asset **jauh sekali** yang hanya berfungsi untuk **kedalaman visual (depth perception)** via parallax scrolling. Tidak pernah berinteraksi, tidak punya collision, tidak berubah berdasarkan gameplay (kecuali sanity visual global).

---

## Aset yang Masuk Layer Ini

| Kategori | Contoh | Scroll Factor | Catatan |
|----------|--------|---------------|---------|
| **Sky** | Langit siang, malam, awan, gradient | 0.0 (static) | Full-screen quad |
| **Celestial** | Matahari, bulan, bintang, planet | 0.05–0.1 | Position by time of day |
| **Distant Mountains** | Gunung jauh, chain gunung, horizon | 0.1–0.15 | Multi-layer (far → near) |
| **Distant City/Ruins** | Silhouette kota, menara jauh, monumen | 0.15–0.2 | Hanya outline/silhouette |
| **Cloud Layers** | Awan berlapis (cirrus, stratus, cumulonimbus) | 0.05–0.15 | Bergerak horizontal loop |
| **Fog/Mist Layer** | Kabut jauh, haze atmosferik | 0.1–0.2 | Shader-based preferred |
| **Void/Abstract** | Void horizon, geometric shapes (stage 3+) | 0.0–0.1 | Sanity-reactive |

---

## Ketentuan Teknis

### Parallax Formula
```
screen_x = (world_x * scroll_factor) + (camera_x * (1 - scroll_factor))
screen_y = (world_y * scroll_factor) + (camera_y * (1 - scroll_factor))
```

- `scroll_factor = 0.0` → Tetap di layar (sky, sun)
- `scroll_factor = 0.1` → Bergerak 10% dari kamera (gunung jauh)
- `scroll_factor = 0.25` → Bergerak 25% (silhouette kota)

### Infinite Scrolling (Looping)
- Background jauh **loop horizontal** (dan kadang vertikal)
- Teknik: **Dua instance** side-by-side, saat satu keluar viewport → teleport ke sisi lain
- Atau: **Shader UV offset** (lebih efisien, infinite)

### Layering (Back → Front dalam Layer 5)
```
5.0: Sky gradient / solid color
5.1: Stars / celestial (parallax 0.05)
5.2: Far clouds (parallax 0.08)
5.3: Distant mountains (parallax 0.12)
5.4: Mid mountains (parallax 0.18)
5.5: City silhouette (parallax 0.22)
5.6: Near clouds / fog (parallax 0.25)
```

### Sanity Visual (Global Overlay)
| Stage | Effect |
|-------|--------|
| 0 (Warmth) | Normal sky, warm colors |
| 1 (Fractured) | Sky desaturasi, awan pecah, subtle glitch lines |
| 2 (Labyrinth) | Sky invert color, geometric void shapes, heavy distortion shader |
| 3 (End) | Pitch black / void color, floating geometry, scanline, chromatic aberration full-screen |

> Sanity effect di layer 5 biasanya **full-screen shader** (bukan sprite), applied di render pass terakhir sebelum foreground.

---

## Format File
- **Sky**: Gradient texture (1×256 PNG) atau procedural shader
- **Panorama**: Equirectangular / cubic panorama (untuk 3D background) — optional
- **Sprite Layers**: PNG wide (misal 3840×1080) untuk looping
- **Shader**: GLSL untuk sky procedural, cloud, sanity distortion

---

## Contoh Manifest (`manifest.json`)
```json
{
  "type": "far_background",
  "layers": [
    {
      "id": "sky_gradient",
      "type": "shader",
      "shader": "sky_gradient.frag",
      "scroll_factor": 0.0,
      "uniforms": {
        "time_of_day": 0.5,
        "sanity_stage": 0
      }
    },
    {
      "id": "sun_moon",
      "type": "sprite",
      "sprite": "celestial_sun.png",
      "scroll_factor": 0.05,
      "position": [0.5, 0.3],
      "scale": 0.15,
      "sanity_variants": {
        "0": { "sprite": "celestial_sun.png", "tint": [1.0, 0.95, 0.8, 1.0] },
        "1": { "sprite": "celestial_sun_fractured.png", "tint": [0.8, 0.7, 0.5, 1.0] },
        "2": { "sprite": "celestial_void.png", "tint": [0.3, 0.1, 0.4, 1.0], "shader": "void_pulse.frag" },
        "3": { "sprite": "celestial_void.png", "tint": [0.05, 0.0, 0.1, 1.0], "shader": "void_pulse.frag" }
      }
    },
    {
      "id": "stars",
      "type": "shader",
      "shader": "starfield.frag",
      "scroll_factor": 0.02,
      "uniforms": { "density": 0.001, "twinkle_speed": 0.3 }
    },
    {
      "id": "clouds_far",
      "type": "sprite_loop",
      "sprite": "clouds_far.png",
      "scroll_factor": 0.08,
      "loop_width": 3840,
      "y_position": 0.2,
      "sanity_variants": {
        "0": { "tint": [1.0, 1.0, 1.0, 0.6] },
        "1": { "tint": [0.8, 0.8, 0.8, 0.5] },
        "2": { "tint": [0.5, 0.3, 0.5, 0.4], "shader": "cloud_distort.frag" },
        "3": { "tint": [0.1, 0.0, 0.2, 0.3], "shader": "void_clouds.frag" }
      }
    },
    {
      "id": "mountains_far",
      "type": "sprite_loop",
      "sprite": "mountains_far.png",
      "scroll_factor": 0.12,
      "loop_width": 4096,
      "y_position": 0.45,
      "sanity_variants": {
        "0": { "tint": [0.4, 0.5, 0.6, 1.0] },
        "1": { "tint": [0.3, 0.3, 0.4, 1.0] },
        "2": { "tint": [0.2, 0.1, 0.3, 1.0], "shader": "mountain_warp.frag" },
        "3": { "tint": [0.05, 0.0, 0.1, 1.0], "shader": "void_mountains.frag" }
      }
    },
    {
      "id": "city_silhouette",
      "type": "sprite_loop",
      "sprite": "city_silhouette.png",
      "scroll_factor": 0.2,
      "loop_width": 5120,
      "y_position": 0.55,
      "sanity_variants": {
        "0": { "tint": [0.2, 0.25, 0.3, 1.0] },
        "1": { "tint": [0.15, 0.15, 0.2, 1.0] },
        "2": { "tint": [0.1, 0.05, 0.15, 1.0], "glitch_lines": true },
        "3": { "tint": [0.02, 0.0, 0.05, 1.0], "shader": "void_geometry.frag" }
      }
    }
  ]
}
```

---

## Integrasi ke Engine
- `FarBackgroundRenderer` → render sebelum segalanya (clear color → layer 5)
- `ParallaxSystem` → update position per layer (CPU atau GPU via uniform)
- `SkyShader` → procedural sky (time of day, weather, sanity)
- `SanityVisualSystem` → update shader uniforms / swap sprite variants
- **Culling**: Tidak perlu (selalu full-screen atau wide loop)

---

## Folder Structure (Disarankan)
```
layer-5/
├── sky/
│   ├── sky_gradient.frag
│   ├── sky_gradient.vert
│   ├── starfield.frag
│   └── celestial/
│       ├── celestial_sun.png
│       ├── celestial_moon.png
│       ├── celestial_void.png
│       └── manifest.json
├── clouds/
│   ├── clouds_far.png
│   ├── clouds_mid.png
│   ├── clouds_near.png
│   ├── cloud_distort.frag
│   └── void_clouds.frag
├── terrain/
│   ├── mountains_far.png
│   ├── mountains_mid.png
│   ├── mountain_warp.frag
│   ├── void_mountains.frag
│   └── manifest.json
├── structures/
│   ├── city_silhouette.png
│   ├── ruin_silhouette.png
│   ├── void_geometry.frag
│   └── manifest.json
├── sanity_shaders/
│   ├── void_pulse.frag
│   ├── chromatic_aberration.frag
│   ├── scanlines.frag
│   └── fullscreen_quad.vert
└── README.md
```

---

## Catatan Penting
- **Layer 5 tidak pernah punya collision, trigger, atau logic gameplay**
- **Semua animasi deterministic** (seed 42 + layer ID)
- **Shader preferred** untuk sky, clouds, stars (infinite, resolution-independent)
- **Sprite loop** untuk terrain/silhouette (loop_width = multiple of screen width)
- **Sanity transition**: Crossfade antar variant (0.5–1.0s) untuk smoothness
- **Performance**: Target < 1ms GPU untuk seluruh layer 5 (max 5–6 draw calls + 2–3 shader passes)