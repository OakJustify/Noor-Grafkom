# Panduan Asset untuk Worldgen Per-Tile (RimWorld-style)

## Cara kerja pipeline sekarang

```
seed → noise (elevation, moisture, rock, temperature)   prc_world/world_fields.py
     → hidrologi (flow accumulation → sungai & danau)   prc_world/hydrology.py
     → material map per tile 16px (surface + 24 rows)   prc_world/material_map.py
     → collision platform (dari surface yang sama)      material_map.extract_surface_platforms
     → render tile berwarna (placeholder)               noor/gfx/terrain.py :: draw_tiles
```

- 1 kolom = **32 px** (knob: `TILE_SIZE` di `material_map.py`; 16px = lebih halus, 48px = lebih chunky), kedalaman **12 row**. `surface_y` per kolom, naik maksimal 1 tile per kolom (semua bukit pasti bisa dipijak).
- Material: `grass, soil, sand, gravel, rock, water` (dipilih dari moisture/suhu/kemiringan/flow).
- Kolom yang tingginya sama digabung jadi 1 platform rect — fisika player/monster tidak berubah.
- Tile digambar ke satu surface offscreen sekali per level (cache di `_tile_cache`), lalu di-blit tiap frame.

## Masalah dengan asset island yang ada

Asset `floating-soil-island` (640×610, grayscale, 6 varian × top/middle/bottom) **bukan tileable**:

- Bentuknya pulau melayang dengan pinggir transparan — disambung berdampingan akan kelihatan jahitan dan bayangan tidak nyambung.
- Rasio rumput/tanah/batu di dalam tekstur fixed, jadi tidak bisa mengikuti material map (grass→soil→rock bisa beda ketebalan tiap kolom).
- Satu island = ~40 kolom tile; variasi material di dalamnya hilang.

**Peran island tetap dipakai** sebagai fallback renderer (level tanpa `tiles`) dan cocok sebagai dekorasi: tebing latar, pulau melayang (`draw_floating_island`), fragmen runtuh — bukan untuk tanah yang bisa dipijak.

## Yang perlu dibuat (urutan prioritas)

1. **Tileset dasar 32×32 per material** (ukur = `TILE_SIZE`) — 6 tile: `grass, soil, sand, gravel, rock, water`.
   - Grayscale + 1 channel variasi noise (renderer sudah menambah variasi brightness ±9, jadi asset boleh polos).
   - Edge-nya harus *self-contained* (tanpa alpha di sisi kiri/kanan) agar nyambung horizontal dan vertikal.
2. **Top cap per material** (32×32, 4–6 varian): rumput lebih terang 6–8 px di atas soil, pasir bergelombang, batu retak. Renderer saat ini hanya menggambar strip hijau; begitu asset ada, ganti `_build_tile_surface` dengan blit tile asli.
3. **Transition tile** (opsional, fase 2): `grass↔sand`, `soil↔rock` untuk menghaluskan perbatasan material.
4. **Klip/tebing** (16×64): untuk kolom yang turun >2 tile — sekarang wajah tebing memakai tile biasa.
5. **Dekorasi** (16–48 px, transparan): rumput tinggi, bunga, kerikil, tulang — ditempatkan dari `terrain.decor` yang sudah ada.

## Format yang disarankan

```
assets/layer-2/tiles/<material>/<material>_v{n}.png      32x32, RGBA
assets/layer-2/tiles/caps/<material>_cap_v{n}.png        32x32, RGBA
assets/layer-2/manifest.json  →  entry "tileset" dengan daftar varian
```

- Gambar langsung di ukuran final (= `TILE_SIZE`), jangan gambar besar lalu diperkecil — hasilnya blur dan jahitan melebar.
- Simpan varian 4–6 per material; renderer memilih varian via hash kolom/row supaya deterministik.

## Skala & warna

- Renderer men-tint stage sanity: normal → zaitun → ungu → gelap (`_STAGE_MULT`). Asset grayscale yang sama dipakai untuk semua stage — **jangan buat versi warna per stage**.
- Palet referensi saat ini: grass `#609840`, soil `#705032`, sand `#C6B47A`, gravel `#847C70`, rock `#585458`, water `#346CA2` (alpha 210).

## Yang tidak perlu dikerjakan

- Tile 32/64 px besar-besaran untuk semua bioma — mulai dari 6 tile dasar + caps, evaluasi dulu.
- Autotiling 47-varian (wang tiles) — transisi sederhana sudah cukup untuk side-scroller.
- Versi stage terpisah untuk setiap tile.
