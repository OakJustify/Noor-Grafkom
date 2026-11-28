# Layer 2 — Interactive / Solid Objects (Collision Layer)

**Render Order**: Kedua (di belakang player, di depan background)
**Scroll Factor**: 1.0 (sama dengan camera)
**Z-Index**: Tengah-atas

---

## Fungsi
Asset yang **player bisa interaksi langsung** — tabrak, naik, buka, ambil, hancurkan.

---

## Aset yang Masuk Layer Ini

| Kategori | Contoh | Collision Type |
|----------|--------|----------------|
| **Tilemap Ground** | Tanah, batu, platform, lantai | Solid (block movement) |
| **Platform** | Moving platform, one-way platform | Solid / One-way |
| **Wall/Barrier** | Dinding, pagar, rintangan | Solid |
| **Door/Gate** | Pintu, gerbang, portal | Trigger + Solid |
| **Switch/Button** | Tombol tekan, lever, pressure plate | Trigger |
| **Collectible** | Koin, key, fragment, health orb | Trigger (no block) |
| **Hazard** | Lava, spike, laser, poison pool | Damage trigger |
| **Breakable** | Pot, crate, cracked wall | Solid → destroyed |
| **NPC/Enemy** | Monster, NPC, boss | Solid (dynamic) |
| **Interactive Prop** | Chest, save point, terminal | Trigger + Solid |

---

## Ketentuan Teknis

### Collision
- **Solid**: Player tidak bisa melewati (ground, wall, platform)
- **Trigger**: Player bisa lewat tapi memicu event (collectible, switch, hazard)
- **One-way**: Player bisa naik dari bawah, tapi tidak bisa turun dari atas (platform)

### Tilemap
- Gunakan **Tiled Map Editor** (`.tmx`) → export ke JSON
- Layer nama: `collision`, `platforms`, `hazards`, `triggers`
- Tile size: **16×16 px** (base unit)
- Chunk size: 32×32 tiles untuk streaming

### Physics Body
```json
{
  "type": "static" | "dynamic" | "kinematic",
  "shape": "box" | "circle" | "polygon",
  "friction": 0.6,
  "restitution": 0.1,
  "collision_category": "interactive",
  "collision_mask": ["player", "creature", "projectile"]
}
```

### State Changes
- Door: `closed` (solid) ↔ `open` (trigger only)
- Breakable: `intact` (solid) → `broken` (debris particles → layer 1)
- Switch: `off` → `on` (mengaktifkan door/platform lain via event bus)

---

## Format File
- **Tilemap**: `tileset.png` + `tileset.json` (atlas) + `level_*.tmx.json`
- **Sprite**: PNG per object (16×16, 32×32, 64×64)
- **Animation**: Sprite sheet + `manifest.json`
- **Physics**: `physics.json` per object type

---

## Contoh Manifest (`manifest.json`)
```json
{
  "type": "tilemap_object",
  "object_type": "door",
  "states": {
    "closed": { "sprite": "door_closed.png", "solid": true },
    "open":   { "sprite": "door_open.png",   "solid": false }
  },
  "trigger_id": "door_01",
  "unlock_condition": "key_blue"
}
```

---

## Integrasi ke Engine
- `PhysicsSystem` handle collision resolution
- `EventBus` untuk trigger (switch → door, collect → inventory)
- `TilemapRenderer` draw sebelum player, setelah background
- `EntityManager` spawn enemy/NPC dari layer ini
- **Sanity integration**: Tilemap visual berubah saat sanity turun (cracked, corrupted textures)

---

## Folder Structure (Disarankan)
```
layer-2/
├── tilemaps/
│   ├── tilesets/
│   │   ├── biome_open.png
│   │   ├── biome_open.json
│   │   ├── biome_cave.png
│   │   └── ...
│   └── levels/
│       ├── level_01.tmx.json
│       └── ...
├── objects/
│   ├── door/
│   │   ├── door_closed.png
│   │   ├── door_open.png
│   │   └── manifest.json
│   ├── chest/
│   ├── spike/
│   └── ...
├── physics/
│   ├── door.json
│   ├── spike.json
│   └── ...
└── README.md
```