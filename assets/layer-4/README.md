# Layer 4 — Background / Environment (World Decoration)

**Render Order**: Keempat (di belakang player & interactive, di depan far background)
**Scroll Factor**: 0.3 – 0.8 (parallax lambat, bervariasi per object)
**Z-Index**: Tengah-bawah

---

## Fungsi
Asset dekoratif yang **membangun atmosfer dunia** tapi **tidak berinteraksi** dengan player (no collision, no trigger).

---

## Aset yang Masuk Layer Ini

| Kategori | Contoh | Scroll Factor |
|----------|--------|---------------|
| **Vegetation** | Pohon, semak, rumput tinggi, bunga | 0.5–0.7 |
| **Structure** | Rumah, menara, bangunan runtuh, pilar | 0.4–0.6 |
| **Prop** | Kereta tertinggal, patung, tanda jalan, drum | 0.5–0.7 |
| **Water/Fluids** | Kolam, sungai, lumpur (surface decoration) | 0.6–0.8 |
| **Debris** | Batu, batuan, reruntuhan, mayat (dekoratif) | 0.5–0.7 |
| **Light Fixtures** | Lampion, api unggun, bioluminesense tanaman | 0.4–0.6 |
| **Cloth/Hanging** | Bendera, selendang, liana, jaring laba-laba | 0.5–0.7 (sway) |

---

## Ketentuan Teknis

### Parallax Scrolling
- Setiap object punya `scroll_factor` (0.0 = static screen, 1.0 = world space)
- **Aturan umum**:
  - Dekat camera (foreground props): 0.7–0.8
  - Tengah: 0.5–0.6
  - Jauh (pohon besar, bangunan): 0.3–0.4
- Formula: `screen_x = world_x * scroll_factor + camera_offset * (1 - scroll_factor)`

### Sanity Reactive Visuals (prc-world integration)
| Sanity Stage | Visual Change |
|--------------|---------------|
| 0 (Warmth) | Normal, hangat, berwarna |
| 1 (Fractured) | Retak di tekstur, warna desaturasi 20% |
| 2 (Labyrinth) | Geometri melengkung, vertex displacement, warna invert parsial |
| 3 (End) | Silhouette hitam, partikel void, shader corruption |

### Animation (Optional)
- **Wind sway**: Pohon, rumput, cloth (sinusoidal, seed-based deterministic)
- **Light flicker**: Lampion, api (random noise, synced ke audio ambience)
- **Water ripple**: Shader-based (UV offset), bukan sprite animation

### Sorting (Y-Sort)
- Object di layer ini **di-sort by Y position** (world Y)
- Lebih tinggi (Y kecil) = render dulu (di belakang)
- Lebih rendah (Y besar) = render kemudian (di depan object lain layer 4)

---

## Format File
- **Sprite**: PNG dengan alpha (premultiplied)
- **Atlas**: Texture atlas untuk performa (max 2048×2048)
- **Manifest**: Posisi, scroll_factor, sanity_variants, animation params
- **Shader**: `.frag` untuk water, wind sway, sanity distortion

---

## Contoh Manifest (`manifest.json`)
```json
{
  "type": "background_prop",
  "variants": [
    {
      "id": "tree_oak_large",
      "sprite": "tree_oak_large.png",
      "anchor": [64, 128],
      "scroll_factor": 0.35,
      "sort_y_offset": 0,
      "sanity_variants": {
        "0": { "tint": [1.0, 1.0, 1.0, 1.0] },
        "1": { "tint": [0.8, 0.8, 0.8, 1.0], "crack_overlay": "tree_crack_1.png" },
        "2": { "tint": [0.5, 0.3, 0.5, 1.0], "displace": true, "shader": "sanity_warp.frag" },
        "3": { "tint": [0.1, 0.0, 0.1, 1.0], "silhouette": true, "void_particles": true }
      },
      "animation": {
        "type": "wind_sway",
        "amplitude": 3.0,
        "frequency": 0.4,
        "phase_seed": 12345
      }
    },
    {
      "id": "lantern_hanging",
      "sprite": "lantern.png",
      "anchor": [16, 4],
      "scroll_factor": 0.55,
      "sanity_variants": {
        "0": { "tint": [1.0, 0.9, 0.7, 1.0], "glow": "lantern_glow.png" },
        "1": { "tint": [0.9, 0.6, 0.4, 1.0], "glow": "lantern_glow_fractured.png", "flicker": 0.3 },
        "2": { "tint": [0.6, 0.2, 0.2, 1.0], "glow": "lantern_glow_labyrinth.png", "flicker": 0.7 },
        "3": { "tint": [0.2, 0.0, 0.3, 1.0], "glow": "lantern_glow_void.png", "flicker": 1.0, "shader": "void_pulse.frag" }
      },
      "animation": {
        "type": "pendulum",
        "amplitude": 8.0,
        "frequency": 0.6
      }
    }
  ]
}
```

---

## Integrasi ke Engine
- `BackgroundRenderer` → draw semua layer 4 object dengan Y-sort
- `ParallaxSystem` → hitung screen position per frame
- `SanityVisualSystem` → swap variant / apply shader berdasarkan `world_sanity`
- `WindSystem` (global seed) → drive sway animation deterministik
- **Culling**: Hanya render object yang dalam viewport + margin (2× screen)

---

## Folder Structure (Disarankan)
```
layer-4/
├── atlases/
│   ├── biome_open_atlas.png
│   ├── biome_open_atlas.json
│   ├── biome_cave_atlas.png
│   └── ...
├── props/
│   ├── vegetation/
│   │   ├── tree_oak_large.png
│   │   ├── bush_01.png
│   │   ├── grass_tall.png
│   │   └── manifest.json
│   ├── structures/
│   │   ├── ruin_wall.png
│   │   ├── tower_base.png
│   │   └── manifest.json
│   ├── debris/
│   │   ├── rock_large.png
│   │   ├── rubble_pile.png
│   │   └── manifest.json
│   └── lights/
│       ├── lantern.png
│       ├── lantern_glow.png
│       └── manifest.json
├── shaders/
│   ├── sanity_warp.frag
│   ├── void_pulse.frag
│   ├── water_surface.frag
│   └── wind_sway.vert
├── sanity_variants/          # Optional: pre-rendered sanity stages
│   ├── stage1/
│   ├── stage2/
│   └── stage3/
└── README.md
```

---

## Catatan Penting
- **Jangan** taruh collision di sini — itu layer 2
- **Bisa** punya trigger visual (misal: player dekat → lampu menyala) via event bus, tapi tidak block movement
- **Atlas** wajib untuk performa (batch draw call)
- **Sanity variants** bisa pre-rendered (lebih cepat) atau shader-based (lebih fleksibel, lebih mahal GPU)
- **Deterministic**: Semua animasi (sway, flicker) pakai global seed 42 + object ID hash