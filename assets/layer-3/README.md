# Layer 3 — Player Character

**Render Order**: Ketiga (di atas layer 2, di bawah layer 1)
**Scroll Factor**: 1.0 (camera follow player)
**Z-Index**: Tengah (reference point)

---

## Fungsi
**Subjek utama** yang dikontrol pemain. Selalu visible (kecuali cutscene/death).

---

## Aset yang Masuk Layer Ini

| Kategori | Contoh | Catatan |
|----------|--------|---------|
| **Player Sprite** | Idle, walk, run, jump, fall, glide, crouch | Base animation set |
| **Action Sprite** | Attack, interact, dash, dodge, climb | State-based |
| **Expression/Overlay** | Blink, hurt flash, sanity glitch, focus mode | Additive overlay |
| **Equipment Visual** | Weapon, backpack, artifact glow | Attached ke bone/socket |
| **Shadow** | Blob shadow, dynamic shadow | Render di bawah sprite (Y-offset) |

---

## Ketentuan Teknis

### Animation System (prc-animation)
- **FABRIK IK** untuk kaki/tangan (procedural foot placement)
- **Secondary motion**: Ekor, rambut, pakaian (spring-damper)
- **Squash & stretch** saat landing/jump
- **Blink** procedural (random interval 2–6s)
- **Reduced motion** accessibility option

### Sprite Requirements
| State | Frames | Loop | Priority |
|-------|--------|------|----------|
| Idle | 8–12 | ✅ | Base |
| Walk | 8 | ✅ | High |
| Run | 6–8 | ✅ | High |
| Jump (rise) | 3 | ❌ | High |
| Jump (apex) | 1 | ❌ | High |
| Fall | 3 | ✅ | High |
| Land | 4 | ❌ | High |
| Glide | 4 | ✅ | Medium |
| Crouch | 2 | ✅ | Low |
| Attack | 4–6 | ❌ | High |
| Dash | 3 | ❌ | High |
| Hurt | 3 | ❌ | High |
| Death | 8–12 | ❌ | Once |

### Sanity Visual Overlay (prc-creature VisualRenderer)
- Stage 0 (Warmth): Normal
- Stage 1 (Fractured): Slight chromatic aberration, scanlines
- Stage 2 (Labyrinth): Heavy glitch, vertex displacement, color invert
- Stage 3 (End): Silhouette only, heavy distortion, audio sync

### Shadow
- **Blob shadow**: Ellipse di bawah player, scale by height
- **Dynamic shadow**: Jika engine support (light system)
- Render **sebelum** player sprite (Y-sort)

---

## Format File
- **Sprite Sheet**: PNG (grid layout) + `manifest.json`
- **Individual frames**: PNG per frame (optional, untuk hot-reload)
- **Manifest**: Definisi frame, durasi, anchor point, hitbox

---

## Contoh Manifest (`manifest.json`)
```json
{
  "character": "noor",
  "atlas": "noor_atlas.png",
  "frame_size": [32, 48],
  "anchor": [16, 40],
  "animations": {
    "idle":     { "frames": [0,1,2,3,4,5,6,7],   "duration": 0.12, "loop": true },
    "walk":     { "frames": [8,9,10,11,12,13,14,15], "duration": 0.08, "loop": true },
    "run":      { "frames": [16,17,18,19,20,21], "duration": 0.06, "loop": true },
    "jump_rise":{ "frames": [22,23,24],          "duration": 0.05, "loop": false },
    "jump_apex":{ "frames": [25],                "duration": 0.1,  "loop": false },
    "fall":     { "frames": [26,27,28],          "duration": 0.1,  "loop": true },
    "land":     { "frames": [29,30,31,32],       "duration": 0.05, "loop": false },
    "glide":    { "frames": [33,34,35,36],       "duration": 0.15, "loop": true },
    "attack":   { "frames": [37,38,39,40],       "duration": 0.04, "loop": false },
    "dash":     { "frames": [41,42,43],          "duration": 0.03, "loop": false },
    "hurt":     { "frames": [44,45,46],          "duration": 0.05, "loop": false },
    "death":    { "frames": [47,48,49,50,51,52], "duration": 0.1,  "loop": false }
  },
  "hitboxes": {
    "idle":    [[-8,-20],[8,8]],
    "attack":  [[12,-16],[28,12]],
    "crouch":  [[-8,-10],[8,8]]
  },
  "sockets": {
    "hand_right":  [14, -10],
    "hand_left":   [-14, -10],
    "back":        [0, -24]
  }
}
```

---

## Integrasi ke Engine
- `PlayerController` → input → state machine
- `AnimationController` (prc-animation) → drive sprite + IK
- `VisualRenderer` (prc-creature) → sanity glitch overlay
- `AudioEngine` (prc-audio) → footstep Foley berdasarkan material
- `Camera` → follow dengan lerp + deadzone

---

## Folder Structure (Disarankan)
```
layer-3/
├── noor/
│   ├── noor_atlas.png
│   ├── noor_atlas@2x.png        # Hi-DPI
│   ├── manifest.json
│   ├── hitboxes.json
│   └── sockets.json
├── overlays/
│   ├── blink/
│   │   ├── blink_0.png
│   │   └── blink_1.png
│   ├── hurt_flash.png
│   └── sanity_glitch/
│       ├── stage1_frag.png
│       ├── stage2_labyrinth.png
│       └── stage3_end.png
├── equipment/
│   ├── weapon_sword.png
│   ├── artifact_glow.png
│   └── backpack.png
└── README.md
```

---

## Catatan Penting
- **Anchor point** harus konsisten di semua frame (biasanya kaki tengah-bawah)
- **Hitbox** terpisah per animation (bukan per frame) untuk performa
- **Socket** untuk attach equipment/weapon (world position = player.pos + socket.offset * facing)
- **Sanity overlay** di-render oleh `VisualRenderer` sebagai post-process pada player sprite, bukan di layer ini langsung