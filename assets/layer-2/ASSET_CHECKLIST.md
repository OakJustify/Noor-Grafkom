# Layer 2 Asset Checklist — Floating Islands Theme
**Priority: HIGH** — Paling sering berinteraksi dengan player

---

## Layer 2: Interactive / Solid Objects
**Collision: YES** | **Scroll: 1.0** | **Sanity Reactive: YES**

---

## 1. TERRAIN — Ground & Platforms (Solid)

### Asset List
- **l2_terrain_soil_island** — Floating Soil Island
  - Ukuran: 64×32 / 128×64
  - Variasi: 3 (small, medium, large)
  - Collision: Solid top + side
  - Fungsi: Base ground, player bisa standing

- **l2_terrain_broken_edge** — Broken Island Edge
  - Ukuran: 32×32 / 64×64
  - Variasi: 4 (kiri, kanan, atas, bawah)
  - Collision: Solid
  - Fungsi: Edge transition, cracked texture

- **l2_terrain_stone_platform** — Floating Stone Platform
  - Ukuran: 64×16 / 128×16 / 256×16
  - Variasi: 3 width
  - Collision: Solid top, one-way
  - Fungsi: Platform utama, one-way dari bawah

- **l2_terrain_jagged_rock** — Jagged Rock
  - Ukuran: 32×32 / 48×48
  - Variasi: 4 shape
  - Collision: Solid full
  - Fungsi: Obstacle, bisa dipakai wall jump

- **l2_terrain_hanging_cliff** — Hanging Cliff
  - Ukuran: 64×128 / 128×256
  - Variasi: 2 (kiri, kanan)
  - Collision: Solid side
  - Fungsi: Vertical wall, climbing surface

- **l2_terrain_suspended_pebble** — Suspended Pebble
  - Ukuran: 16×16 / 24×24
  - Variasi: 6 scatter
  - Collision: Solid top
  - Fungsi: Small stepping stone, decorative

- **l2_terrain_cracked_ground** — Cracked Ground
  - Ukuran: 32×32 (tileable)
  - Variasi: 4 crack pattern
  - Collision: Solid top
  - Fungsi: Visual variant untuk sanity stage 1+

### Sanity Variants (Terrain)
- **Stage 0 (Warmth)**: Normal, hangat, tanah berwarna coklat
- **Stage 1 (Fractured)**: Retak terbuka, partikel debu, desaturasi
- **Stage 2 (Labyrinth)**: Geometri melengkung, floating debris, warna ungu gelap
- **Stage 3 (End)**: Void texture, partikel hitam, shader distortion

---

## 2. STRUCTURES — Man-made / Ancient (Solid + Trigger)

### Asset List
- **l2_struct_floating_ruin** — Floating Ruin
  - Ukuran: 128×128 / 256×128
  - Variasi: 3
  - Collision: Solid top/side
  - Interaksi: Climable, cover

- **l2_struct_broken_pillar** — Broken Pillar
  - Ukuran: 32×128 / 64×256
  - Variasi: 4 height
  - Collision: Solid full
  - Interaksi: Wall jump, cover

- **l2_struct_ancient_arch** — Ancient Arch
  - Ukuran: 128×128 / 256×128
  - Variasi: 2
  - Collision: Trigger (pass through)
  - Interaksi: Visual gate, checkpoint marker

- **l2_struct_floating_stair** — Floating Staircase
  - Ukuran: 64×64 step / 128×256 set
  - Variasi: 3 step count
  - Collision: Solid top each step
  - Interaksi: Climbable, auto-step

- **l2_struct_broken_bridge** — Broken Bridge
  - Ukuran: 128×32 / 256×32 / 512×32
  - Variasi: 3 length
  - Collision: Solid top / one-way
  - Interaksi: Gap crossing, breakable section

- **l2_struct_suspended_platform** — Suspended Platform
  - Ukuran: 64×16 / 128×16
  - Variasi: 2
  - Collision: Solid top, moving
  - Interaksi: Kinematic (gerak horizontal/vertikal)

### Sanity Variants (Structures)
- **Stage 0**: Batu tua, lumut, hangat
- **Stage 1**: Retak, glow halus di retakan
- **Stage 2**: Melayang tidak stabil, vertex displacement
- **Stage 3**: Hologram/void, transparency, scanline

---

## 3. VEGETATION — Interactive Plants (Solid/Trigger)

### Asset List
- **l2_veg_hanging_vine** — Hanging Vine
  - Ukuran: 16×128 / 16×256
  - Variasi: 3 length
  - Collision: Trigger (climbable)
  - Interaksi: Player bisa climb (press up)

- **l2_veg_hanging_root** — Hanging Root
  - Ukuran: 24×128 / 32×256
  - Variasi: 2
  - Collision: Trigger (climbable)
  - Interaksi: Thicker vine, slower climb

- **l2_veg_glowing_plant** — Glowing Plant
  - Ukuran: 32×48 / 48×64
  - Variasi: 4 color
  - Collision: Trigger
  - Interaksi: Light source, sanity restore pickup

> **Catatan**: Floating Grass, Small Trees, Floating Flowers, Hanging Vines (dekoratif) → **Layer 4**

---

## 4. ENVIRONMENTAL OBJECTS — Props (Solid/Trigger)

### Asset List
- **l2_env_floating_rock** — Floating Rock (Large)
  - Ukuran: 64×64 / 96×96
  - Variasi: 4 shape
  - Collision: Solid full
  - Interaksi: Pushable? (physics dynamic)

- **l2_env_hanging_lantern** — Hanging Lantern
  - Ukuran: 32×64
  - Variasi: 4 color
  - Collision: Trigger
  - Interaksi: Light source, bisa dinyalakan/matikan

- **l2_env_floating_clock** — Floating Clock
  - Ukuran: 48×48
  - Variasi: 3 time state
  - Collision: Trigger
  - Interaksi: Puzzle element, time mechanic

- **l2_env_floating_book** — Floating Book
  - Ukuran: 32×48
  - Variasi: 4
  - Collision: Trigger
  - Interaksi: Collectible, lore fragment

- **l2_env_broken_statue** — Broken Statue
  - Ukuran: 64×128 / 96×192
  - Variasi: 3 pose
  - Collision: Solid full
  - Interaksi: Cover, climbable

### Sanity Variants (Environmental)
- **Stage 0**: Normal, material fisik
- **Stage 1**: Glitch ringan, floating lebih tinggi
- **Stage 2**: Terbalik/terdistorsi, void particle
- **Stage 3**: Hanya silhouette, shader corruption

---

## 5. HAZARDS — Damage Triggers

### Asset List
- **l2_hazard_spike** — Spike (Rock/Metal)
  - Ukuran: 32×32
  - Variasi: 4 orientation
  - Collision: Trigger
  - Damage: 10–20

- **l2_hazard_void_pool** — Void Pool
  - Ukuran: 64×32 / 128×32
  - Variasi: 3 size
  - Collision: Trigger
  - Damage: 5 dmg/s + sanity drain

- **l2_hazard_floating_debris** — Floating Debris
  - Ukuran: 32×32
  - Variasi: 6
  - Collision: Trigger (moving)
  - Damage: 15 dmg + knockback

---

## 6. COLLECTIBLES — Pickups (Trigger Only)

### Asset List
- **l2_collect_fragment** — Memory Fragment
  - Ukuran: 24×24
  - Variasi: 4 color
  - Efek: +Sanity, progress

- **l2_collect_health_orb** — Health Orb
  - Ukuran: 20×20
  - Variasi: 1
  - Efek: +HP

- **l2_collect_stamina_orb** — Stamina Orb
  - Ukuran: 20×20
  - Variasi: 1
  - Efek: +Stamina

- **l2_collect_key** — Key Item
  - Ukuran: 32×32
  - Variasi: 4 type
  - Efek: Unlock door/gate

---

## Total Layer 2 Assets: ~45 unique assets

### Prioritas Produksi (Urutan)
1. **Terrain** (7) — Core movement, level design foundation
2. **Structures** (6) — Level geometry, verticality
3. **Hazards** (3) — Threat, challenge
4. **Collectibles** (4) — Reward, progression
5. **Environmental Props** (5) — Puzzle, interaction
6. **Interactive Vegetation** (3) — Traversal variety

---

## Art Specs (Layer 2)

- **Base Tile**: 16×16 px
- **Grid Snap**: 16 px
- **Max Atlas**: 2048×2048
- **Format**: PNG (premultiplied alpha)
- **Color Space**: sRGB
- **Sanity Variants**: 4 per asset (stage 0–3)
- **Animation**: Optional (idle sway, glow pulse) — max 4 frames

---

## Folder Structure (Layer 2)

```
assets/layer-2/
├── terrain/
│   ├── l2_terrain_soil_island.png
│   ├── l2_terrain_soil_island_s1.png
│   ├── l2_terrain_soil_island_s2.png
│   ├── l2_terrain_soil_island_s3.png
│   ├── l2_terrain_broken_edge.png
│   └── ... + manifest.json
├── structures/
│   ├── l2_struct_floating_ruin.png
│   └── ... + manifest.json
├── vegetation/
│   ├── l2_veg_hanging_vine.png
│   └── ... + manifest.json
├── environmental/
│   ├── l2_env_floating_rock.png
│   └── ... + manifest.json
├── hazards/
│   ├── l2_hazard_spike.png
│   └── ... + manifest.json
├── collectibles/
│   ├── l2_collect_fragment.png
│   └── ... + manifest.json
├── physics/
│   ├── terrain.json
│   ├── structures.json
│   └── ...
└── manifest.json  # Master index
```

---

## Physics Config Example (`physics/terrain.json`)

```json
{
  "l2_terrain_soil_island": {
    "body_type": "static",
    "shapes": [{"type": "box", "width": 64, "height": 32, "offset": [0, 16]}],
    "friction": 0.7,
    "restitution": 0.0,
    "collision_category": "ground",
    "collision_mask": ["player", "creature", "projectile"],
    "one_way": false
  },
  "l2_terrain_stone_platform": {
    "body_type": "static",
    "shapes": [{"type": "box", "width": 128, "height": 16, "offset": [0, 8]}],
    "friction": 0.6,
    "restitution": 0.1,
    "collision_category": "platform",
    "collision_mask": ["player", "creature"],
    "one_way": true
  }
}
```

---

## Apakah Layer 2 Sudah Complete?

**Belum 100% complete.** Yang sudah ada:
- ✅ Daftar asset lengkap (45 item) dengan naming convention
- ✅ Spesifikasi ukuran, variasi, collision, interaksi per asset
- ✅ Sanity variants (4 stage) per kategori
- ✅ Prioritas produksi
- ✅ Art specs & folder structure
- ✅ Physics config template

**Yang belum / perlu ditambah:**
- ❌ **Manifest.json master index** — file JSON yang daftarkan semua asset + metadata
- ❌ **Physics config lengkap** — untuk semua 45 asset (bukan cuma 2 contoh)
- ❌ **Hitbox definitions** — per asset (terutama terrain & structures yang kompleks)
- ❌ **Animation frames** — untuk asset yang butuh (glowing plant pulse, lantern flicker, suspended platform move)
- ❌ **Tilemap integration** — bagaimana terrain tiles di-slice untuk Tiled Map Editor
- ❌ **Sanity variant files** — actual PNG per stage (hanya spec, belum asset)
- ❌ **LOD / mipmap strategy** — untuk atlas packing
- ❌ **Accessibility variants** — reduced motion, high contrast

**Saran next step:**
1. Buat `manifest.json` template di `assets/layer-2/`
2. Buat physics config untuk **Terrain** dulu (prioritas 1)
3. Siapkan asset list untuk artist (bisa export ke CSV/Notion)
4. Setup pipeline: Aseprite → PNG + JSON → atlas packer → engine

---

*Generated: 2026-11-28 | For: Noor Grafkom v7 Floating Islands*