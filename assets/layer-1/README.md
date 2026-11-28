# Layer 1 — Foreground (Paling Depan)

**Render Order**: Terakhir (paling atas di screen)
**Scroll Factor**: 1.0 (sama dengan camera)
**Z-Index**: Tertinggi

---

## Fungsi
Asset yang **menutupi player** dan selalu didepan segalanya.

---

## Aset yang Masuk Layer Ini

| Kategori | Contoh | Catatan |
|----------|--------|---------|
| **Projectile** | Peluru, panah, bola api yang menusuk player | Collision terpisah dari layer 2 |
| **Particle FX** | Debu, percikan, ember, magic spark | Short-lived, tidak punya collision |
| **UI Floating** | Damage number, popup item, dialogue bubble | World-space UI (bukan screen-space) |
| **Screen Effects** | Vignette, scanline overlay, glitch shader | Full-screen quad |
| **Weather Foreground** | Hujan/dense fog dekat camera | Beda dengan weather background |

---

## Ketentuan Teknis

1. **Tidak punya collision dengan player** (kecuali projectile)
2. **Render setelah player** → selalu menutupi sprite player
3. **Sorting**: Urutkan by Y-position jika perlu (particle lebih tinggi = render dulu)
4. **Pooling**: Wajib gunakan object pool (particle spawn sering)
5. **Lifetime**: Maksimal 3 detik kecuali UI persistent

---

## Format File
- **Sprite**: PNG dengan alpha channel (premultiplied alpha preferred)
- **Shader**: GLSL `.frag` / `.vert` di `shaders/foreground/`
- **Animation**: Sprite sheet + `manifest.json` (frame durasi, loop)

---

## Contoh Manifest (`manifest.json`)
```json
{
  "type": "particle",
  "frames": ["spark_0.png", "spark_1.png", "spark_2.png"],
  "frame_duration": 0.05,
  "loop": false,
  "blend_mode": "additive"
}
```

---

## Integrasi ke Engine
- `Renderer.draw_foreground()` dipanggil terakhir di render pipeline
- Particle system auto-cleanup saat lifetime habis
- Projectile collision dicek di `PhysicsSystem` terpisah dari tilemap