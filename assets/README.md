# Assets — Visual & Audio Resources

Struktur folder asset visual diorganisir **berdasarkan render layer** (bottom → top). Semua asset visual yang tampil di layar pemain ada di 5 layer ini.

---

## 📁 Struktur Folder

```
assets/
├── audio/                    # Semua file audio (sudah ada, jangan pindah)
│   ├── A01–A21.wav           # Raw unnamed samples
│   ├── L0, L1, L5.wav        # Loop beds
│   ├── S1–S4.wav             # Stage beds
│   ├── ambience/             # 16 stems: s1–s4 × drone/pulse/breath/shimmer
│   ├── cache/creatures/      # 70+ procedural vocalization WAV (generated)
│   └── footsteps/            # 24 files: stone/soil/water/void × 6 variants
├── sprites/                  # Legacy/existing sprites (referensi, jangan dihapus)
│   ├── licht/                # Wisp animations + manifest
│   └── nur/creatures/        # Creature body parts
├── layer-1/                  # FOREGROUND (paling depan, menutupi player)
│   └── README.md
├── layer-2/                  # INTERACTIVE / SOLID (collision, trigger, tilemap)
│   └── README.md
├── layer-3/                  # PLAYER CHARACTER
│   └── README.md
├── layer-4/                  # BACKGROUND / ENVIRONMENT (dekorasi, parallax 0.3–0.8)
│   └── README.md
├── layer-5/                  # FAR BACKGROUND / PARALLAX (paling belakang, parallax 0.0–0.3)
│   └── README.md
```

---

## 🎨 Render Pipeline Order (Back → Front)

```
1. Clear Screen
2. Layer 5: Far Background (sky, mountains, city silhouette)     ← scroll 0.0–0.3
3. Layer 4: Background/Environment (trees, buildings, props)     ← scroll 0.3–0.8
4. Layer 2: Interactive/Solid (tilemap, platforms, enemies)      ← scroll 1.0
5. Layer 3: Player Character                                     ← scroll 1.0 (camera follow)
6. Layer 1: Foreground (particles, projectiles, UI floating)     ← scroll 1.0+
7. Screen-space UI (HUD, menus, pause)                           ← no scroll
8. Post-process (sanity shader, vignette, CRT, bloom)
```

---

## 🔑 Key Principles

| Prinsip | Penjelasan |
|---------|------------|
| **Layer = Render Order** | Folder name = urutan render (layer-1 paling atas) |
| **Scroll Factor** | Semakin depan layer, semakin cepat scroll (1.0 = world space) |
| **Collision ≠ Render Layer** | Collision hanya di layer-2. Layer 1,3,4,5 = visual only |
| **Sanity Reactive** | Semua layer (kecuali layer-1 particle) bisa punya sanity variant |
| **Deterministic** | Semua animasi/procedural pakai global seed 42 |
| **Atlas First** | Sprite sheet + manifest.json wajib untuk performa |

---

## 📋 Checklist Saat Menambah Asset Baru

- [ ] Masukkan ke folder layer yang benar (1–5)
- [ ] Buat `manifest.json` (lihat contoh di README masing-masing layer)
- [ ] Gunakan texture atlas (max 2048×2048) untuk sprite yang sering dipakai bersama
- [ ] Siapkan sanity variants (4 stage) untuk layer 2,3,4,5
- [ ] Naming convention: `snake_case`, prefix layer: `l2_door_closed.png`, `l4_tree_oak.png`
- [ ] Anchor point konsisten (biasanya bottom-center untuk ground object)
- [ ] Hitbox terpisah di `hitboxes.json` (layer-2 & layer-3)
- [ ] Test di engine: render order, parallax, sanity transition

---

## 🛠 Tools & Pipeline

| Task | Tool | Output |
|------|------|--------|
| Sprite packing | TexturePacker / custom script | `atlas.png` + `atlas.json` |
| Tilemap editing | Tiled Map Editor | `.tmx` → export JSON |
| Animation preview | Aseprite / custom viewer | `.aseprite` → export PNG + JSON |
| Sanity variant generation | pycairo script (FR-08) | Pre-rendered PNG per stage |
| Audio integration | prc-audio engine | WAV → procedural at runtime |

---

## 📖 Referensi Cepat per Layer

| Layer | Folder | Scroll | Collision | Sanity Reactive | Utama |
|-------|--------|--------|-----------|-----------------|-------|
| 1 | `layer-1/` | 1.0+ | ❌ (kecuali projectile) | ❌ | Particle, projectile, floating UI |
| 2 | `layer-2/` | 1.0 | ✅ Solid + Trigger | ✅ | Tilemap, platform, enemy, collectible |
| 3 | `layer-3/` | 1.0 | ❌ (player = subject) | ✅ Heavy | Player sprite, animation, equipment |
| 4 | `layer-4/` | 0.3–0.8 | ❌ | ✅ | Trees, buildings, props, lights |
| 5 | `layer-5/` | 0.0–0.3 | ❌ | ✅ (shader) | Sky, mountains, city, clouds |

---

## 🔗 Integrasi ke Sistem Procedural

| Sistem | Layer Terkait |
|--------|---------------|
| **prc-world** | Layer-2 (tilemap layout), Layer-4/5 (biome palette, landmark placement) |
| **prc-creature** | Layer-2 (enemy spawn), Layer-3 (player), Layer-4 (creature decoration) |
| **prc-animation** | Layer-3 (player IK), Layer-2 (enemy animation), Layer-4 (wind sway) |
| **prc-audio** | Semua layer (footstep material, ambience by biome, vocalization by creature) |

---

*Last updated: 2026-11-28*
*Maintained by: Hermes Agent + Project Owner*