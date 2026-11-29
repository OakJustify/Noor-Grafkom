# Aset Pycairo Noor

Simpan dua hal untuk setiap aset yang digambar dengan Pycairo: **kode pembuatnya** di `src/` dan **gambar hasil render** di `assets/`. Kelompokkan keduanya dengan nama yang sama, dan tambahkan cara merendernya ke tabel ini. Simpan keduanya di Git, bukan hanya PNG. Folder ini bukan paket Python bernama `cairo`.

| Kelompok | Kode sumber | Hasil |
| --- | --- | --- |
| Ilustrasi akhir (*cutscenes*) | [`src/cutscenes.py`](src/cutscenes.py) | [`warmth.png`](assets/cutscenes/warmth.png), [`fractured.png`](assets/cutscenes/fractured.png), [`labyrinth.png`](assets/cutscenes/labyrinth.png), [`end.png`](assets/cutscenes/end.png) |
| Pulau ingatan (*floating islands*) | [`src/floating_islands/`](src/floating_islands/) | [Katalog PNG](assets/floating_islands/preview/catalog.png), [contoh susunan](assets/floating_islands/preview/memory_passage.png) |

## Pulau ingatan

Paket ini menyimpan tiap bentuk sebagai PNG terpisah: [Terrain](assets/floating_islands/terrain/), [Vegetation](assets/floating_islands/vegetation/), [Structures](assets/floating_islands/structures/), [Environmental Objects](assets/floating_islands/environmental_objects/), [Background](assets/floating_islands/background/), dan [Atmosphere](assets/floating_islands/atmosphere/). Kode gambarnya memakai nama kelompok yang sama; warna bersama ada di [`ink.py`](src/floating_islands/ink.py).

- **Latar:** mulai dari `background/dreamlike_sky.png` (960 × 540, opak). Tumpuk pegunungan dan pulau jauh di atasnya. Tambahkan kabut atau awan sebagai lapisan transparan.
- **Platform:** sejajarkan tepi atas gambar dengan garis pijakan Pymunk. [`manifest.json`](assets/floating_islands/manifest.json) mencatat `size` dan `landing` berupa daftar `[x_kiri, x_kanan, y]` dalam piksel lokal PNG. Untuk platform datar, letakkan sudut PNG pada `(x_collider - x_kiri, y_collider - y)` jika memakai ukuran asli. Saat mengubah skala, kalikan offset dan panjang pijakan dengan skala yang sama. Celah jembatan bukan pijakan.
- **Dekorasi:** letakkan tanaman atau reruntuhan di atas tepi pulau; akar, batu kecil, retakan, dan efek atmosfer tidak menambah collider. `preview/` menunjukkan contoh susunan, bukan level siap dimainkan.

Seluruh gambar dibuat dengan Pycairo: path dan kurva (WEEK 1–2), warna RGBA dan transformasi (WEEK 3–4), teks katalog dan jam (WEEK 5), gradien (WEEK 6), serta clipping, masking, dan compositing (WEEK 7). Tidak perlu shader. Gim bisa memuat PNG tanpa mengimpor Pycairo.

Dari direktori utama `Noor-Grafkom`:

```powershell
.\.venv\Scripts\python.exe cairo/src/floating_islands/render.py
.\.venv\Scripts\python.exe -m pytest cairo/tests/test_floating_islands.py -q
```

Render menulis ulang PNG, pratinjau, dan manifest di `cairo/assets/floating_islands/`. Pakai `--output-dir` untuk mencoba perubahan di folder lain.

## Render ulang ilustrasi akhir

Dari direktori utama `Noor-Grafkom`, gunakan Python yang memiliki `pycairo`. Di proyek ini:

```powershell
.\.venv\Scripts\python.exe cairo/src/cutscenes.py
```

Perintah itu menulis ke `cairo/assets/cutscenes/`. Untuk mencoba perubahan tanpa menimpa gambar arsip, arahkan `--output-dir` ke folder lain.

Empat PNG cutscene disalin tanpa perubahan dari `assets/nur/cutscene/`. Kode gambarnya berasal dari `src/nur_game/art/cairo_renderer.py`; salinan di sini menyimpan ukuran kanvas dan seed sendiri agar bisa dijalankan tanpa mengimpor gim. Folder ini tidak mengganti lokasi aset yang dipakai gim dan tidak memuat gambar `phase1_*` sampai `phase4_*`, yang bukan keluaran generator ini.
