# CHANGELOG — NUR v4

Catatan perubahan bersifat kronologis. Angka hasil pengujian dirinci di
`07-testing.md` dan `docs/verification/`.

## 2026-11-25 — Penyempurnaan UI dan verifikasi penuh

- Veil menu kini benar-benar menutup dunia: gradien + vignette dibuat di
  resolusi rendah lalu diperbesar, dekorasi digambar di lapisan terpisah agar
  alpha tidak saling menimpa. Tepi layar tidak lagi transparan.
- Sudut kartu terpilih tidak lagi sian; aksennya kuningan hangat
  (`206, 172, 108`).
- Tata letak: kartu kesulitan digeser turun agar garis dashed tidak menabrak
  bayangan kartu; hint pengaturan dipindah ke dalam panel (bukan menggantung
  di bawahnya).
- Cache teks dipecah per baris dan dibatasi 800 entri, sehingga string dinamis
  (jarak, timer) tidak membengkak tanpa batas.
- Cache font, kertas, glow, dan bayangan dipakai ulang; layar menu hanya
  melakukan beberapa blit per frame.
- Caption kematian tidak lagi menimpa layar menu/pause; hanya tampil saat
  bermain, pause, atau pause settings.
- Tes UI baru: klik Mulai → kesulitan → mulai di region 1, pause/pause
  settings, toggle mute.
- `python -m pytest -q`: **260 passed** (semua tes v4 + regression NUR).
- Paket UI dipecah agar tiap berkas <200 baris: `theme` (palet), `ink`
  (tipografi), `texture` (grain/bayangan), `chrome` (kartu/panel/jahitan),
  `icons` (ikon/toggle), `panels` (pengaturan/pause); `paper.py` menjadi
  fasad `PaperMixin`.

## 2026-11-25 — UI ulang: kertas hangat ala Spiritfarer

- Referensi bahasa desain: entri Spiritfarer di Game UI Database
  (`gameData.php?id=1238`) — kertas krem, tinta gelap, aksen kuningan, garis
  jahitan tangan, tipografi serif. Tidak ada aset dari situs yang disalin;
  semua tekstur, border, ikon, dan panel dibuat prosedural di Pygame.
- Paket baru `src/nur_game/game/ui/`:
  - `layout.py` — satu sumber kebenaran untuk rect yang digambar dan diklik;
  - `paper.py` — tekstur kertas, border hand-cut, jahitan, ikon, toggle;
  - `menu.py` — menu utama, kesulitan, pengaturan, pause (panel kertas);
  - `overlay.py` — HUD ramping, atlas jurnal kertas, caption catatan.
- Menu utama: judul besar + 5 kartu kertas; hover/klik mouse dan keyboard
  (↑/↓ + Enter). Kartu terpilih mendapat glow dan tepi kuningan.
- Layar kesulitan: tiga kartu bergambar (matahari/lentera/badai), status
  "DIPAKAI", navigasi ←/→ atau klik.
- Pengaturan & pause: panel kertas dengan baris ikon, toggle suara kuningan,
  dan shortcut Esc/R/S/Q.
- Jurnal: halaman atlas kertas penuh dengan peta wilayah, penanda pemain,
  dan dua entri per halaman.
- HUD: tag wilayah, tag jarak, baris quest opsional, dan satu bar ramping
  berisi cahaya/napas/akal — menggantikan dua slab gelap penuh lebar.
- Caption (notis, kematian, boss) menjadi catatan kertas; peringatan
  "CAHAYA PADAM" dipindah ke atas agar tidak menutupi area bermain.
- Perbaikan alur: "Mulai perjalanan" kini benar-benar memulai game setelah
  memilih kesulitan (sebelumnya kembali ke menu tanpa pernah start); mulai
  baru selalu dari region 1.
- Kesulitan kini memakai `LivingLantern.difficulty_multiplier` (0.7/1.0/1.4)
  agar tidak ditimpa `SanityManager`; disimpan di checkpoint dan dipulihkan.
- Tes baru: roundtrip kesulitan, pengaruh multiplier pada drain, penolakan
  checkpoint dengan nilai kesulitan tidak valid, dan alur UI (klik Mulai →
  kesulitan → mulai di region 1, pause/pause settings, toggle mute).

## 2026-11-25 — Perbaikan UI (card buttons, mouse, navigasi)

- Menu kini menggunakan **card buttons** (rounded rect + border + highlight)
  alih-alih teks polos; hover via mouse didukung.
- Navigasi keyboard (\u2191/\u2193 + Enter) dan klik mouse berfungsi.
- Warna lebih netral (veil gelap, border wax, highlight halus) — tidak lagi
  terlihat generik.

## 2026-11-25 — Perbaikan UI (menu, pause, settings, difficulty)

- Menu utama: Mulai, Lanjutkan, Kesulitan, Pengaturan, Keluar dengan navigasi
  Atas/Bawah + Enter, tampilan veil + judul bersih.
- Layar kesulitan: Mudah/Sedang/Sulit dengan deskripsi; diterapkan ke
  `lantern.drain_multiplier` dan `stamina.drain_scale`.
- Pengaturan: toggle suara (Nyala/Mati) dari menu dan dari pause.
- Pause: Lanjut, Pengaturan, Ulangi ruangan, Menu utama; Esc lanjut.
- UI dibuat lebih minimalis (veil, spacing konsisten, highlight warna wax).
- `Stamina` mendapat `drain_scale` (default 1.0).

## 2026-11-25 — Integrasi F4 puzzle ke gameplay

- `Game` kini memuat `PuzzleManager` dan 26 puzzle dari katalog saat start;
  26 puzzle didistribusikan ke 29 wilayah (`region_puzzle`).
- `Puzzle.update(dt)` dipanggil tiap frame untuk puzzle wilayah aktif.
- `E` dekat gerbang puzzle menyelesaikan puzzle (notify_solved semua komponen
  non-gate) dan membuka gerbang; jurnal dicatat.
- Gerbang puzzle dirender di presentation (hijau = selesai, krem = terkunci)
  dengan label "E · PUZZLE".
- Save/load v4 menyimpan & memulihkan `puzzle_progress`.
- `--no-save`/`persist=False` tetap menonaktifkan penulisan save.

## 2026-11-25 — Perbaikan framework puzzle (F4)

- `PuzzleManager.save_progress()` kini menulis file JSON saat `save_key` berakhiran
  `.json`, tanpa mensyaratkan `save_path` di constructor (bug: file tidak pernah
  ditulis).
- Komponen yang sebelumnya tidak pernah memanggil `notify_solved()` kini
  menyelesaikan diri: `ColorCycler`, `SigilDetector`, `TimeEcho`.
- `reset_puzzle()` ditambahkan pada komponen yang punya state akumulatif:
  `ColorCycler`, `SigilDetector`, `PressurePlate`, `PatternMatch`,
  `ShadowAligner`, `TimingWindow`, `SoundTrigger`, `SoundMemory`,
  `MirrorReflector`, `LaserGrid`, `SymbolDecoder`, `RoomRotator`,
  `PerspectiveShift`, `FuelTrade`, `WaterLevel`, `WindCurrent`.
- `WindCurrent.gust()` mereset timer setelah selesai agar bisa dipicu ulang.

## 2026-11-25 — Penyesuaian visual (FOV, skala karakter, layer 3) + review docs

- Kamera kini mengikuti pemain dengan lead 0.30× lebar layar (dari 0.42×) agar
  lebih banyak dunia terlihat ke depan; `load_save` disesuaikan (403 → 288 px).
- Sprite pemain diskalakan 135×135 → 100×100 px di `vistas.draw_player`.
- Prop layer 3 (meja, sapling, bangku, pot, dll.) di `scenery.py` diperkecil
  ~25%; layer 2 (gameplay) tidak berubah (kontrak fisika).
- `04-design.md` diperbarui dengan catatan art direction (camera lead, skala
  karakter, skala prop layer 3).
- Review dokumen: implementasi sesuai spec (254 tes lulus, smoke OK, validate OK).
  Perbaikan kecil: docstring `wisp.py` menyebut "empat set" padahal ada enam set
  animasi (idle, walk, run, jump, glide, focus).

- Kamera kini mengikuti pemain dengan lead 0.30× lebar layar (dari 0.42×) agar
  lebih banyak dunia terlihat ke depan; `load_save` disesuaikan (403 → 288 px).
- Sprite pemain diskalakan 135×135 → 100×100 px di `vistas.draw_player`.
- Prop layer 3 (meja, sapling, bangku, pot, dll.) di `scenery.py` diperkecil
  ~25%; layer 2 (gameplay) tidak berubah (kontrak fisika).
- `04-design.md` diperbarui dengan catatan art direction (camera lead, skala
  karakter, skala prop layer 3).

## 2026-11-25 — Modularisasi per tanggung jawab

- `puzzles.py`, `game.py`, `engine.py`, `art.py`, `audio.py`,
  `spawn_manager.py`, `sanity.py`, dan `hallucinations.py` dipecah menjadi paket
  dengan satu berkas per tanggung jawab; API publik tetap di
  `nur_game.<nama>`.
- Alias `puzzle_components.py` dan `puzzle_manager.py` dihapus (tidak ada
  pengguna).
- `__main__.py` kini dijaga dengan `if __name__ == "__main__":` sehingga
  mengimpor paket tidak memulai game.
- `_source_hashes()` kini meng-hash seluruh `*.py` secara rekursif agar berkas
  di subpaket masuk ke bukti verifikasi.
- `tests/v4/test_depth_and_hazards.py` memakai `rglob` saat memindai sumber.

## 2026-11-25 — Perapian struktur folder

- Merapikan root menjadi `assets/`, `docs/`, `src/`, `tests/` sesuai permintaan.
- Memindahkan kode ke `src/nur_game/`, script ke `src/scripts/`, launcher ke
  `src/play_nur.py`; `config.ROOT` kini `parents[2]`.
- Memindahkan data konten ke `assets/content/` dan menambah `config.CONTENT_DIR`;
  `load_puzzle_catalog()` tidak lagi bergantung pada direktori kerja.
- Menggabungkan `tests_v4/` dan `tests_nur/` menjadi `tests/v4/` dan `tests/nur/`;
  `pytest.ini` memakai `pythonpath = src` dan `testpaths = tests`.
- Menyusun dokumen bernomor: `03-architecture.md`, `06-planning.md`,
  `07-testing.md`, serta menambah `04-design.md`, `05-specifications.md`,
  `08-ai-guidelines.md`, `09-decisions.md`, `CHANGELOG.md`, dan `docs/README.md`.
- Memindahkan bukti verifikasi ke `docs/verification/` (termasuk hasil polish
  freebuff di `docs/verification/nur/`).

## 2026-11-25 — Gabungan O1–O3 dan F1–F4

- `src/scripts/validate_content.py` kini membaca
  `nur_game.puzzles.COMPONENT_CLASSES` sebagai allowlist komponen nyata.
- `tests/v4/test_content_catalogs.py` memeriksa kecocokan 26 spec dengan 22
  komponen F4, membangun setiap spec saat runtime, dan menguji pemuatan katalog
  dari direktori lain.
- `README.md` dan `assets/content/README.md` diperbarui dengan peta gabungan
  serta perintah regenerate/validasi.
- Alias `puzzle_components.py` dan `puzzle_manager.py` saat itu dipertahankan
  untuk kompatibilitas, lalu dihapus pada entri modularisasi di atas.

## 2026-11-25 — Sistem F1–F4 (freebuff)

- F1: animasi monster bilateral dan state Patrol → Detect → Flee → Return di
  `monsters.py`/`encounters.py`.
- F2: spawn manager dinamis dengan pool dan maksimal 8 kandidat per wilayah.
- F3: sistem akal/halusinasi di `sanity.py`, tombol H, HUD, dan save/load.
- F4: framework puzzle di `puzzles.py` dengan 22 komponen dan generate_from_spec.

## 2026-11-25 — Konten O1–O3

- 33 prefab platform (10 kategori) dan 32 prefab obstacle (10 kategori) sebagai
  JSON di `assets/content/`, lengkap dengan `PLATFORM_LIBRARY.md` dan
  `OBSTACLE_LIBRARY.md`.
- 26 spesifikasi puzzle di 12 kategori, `schema.json`, dan `puzzle_index.md`.
- Generator deterministik `src/scripts/generate_content.py` dan validator
  tanpa dependency `src/scripts/validate_content.py`.
- Perbaikan hasil validasi: toleransi batas float, noise
  `ToyCluster_Plushies` `.30` → `.56`, dan dependensi `puzzle_003` dari
  `Obstacle_BoxCrate_Wooden` menjadi `Platform_BoxCrate_Wooden`.

## 2026-11-24 — Revisi v4

- Controller kontinu menggantikan ruang terpisah; 29 wilayah/112.360 px dalam
  satu Pymunk space.
- Empat lapisan kedalaman depan ke belakang dengan parallax dan arsitektur opak.
- 28 mesin mematikan, delapan bentuk monster, stasiun sumbu tanpa NPC,
  glide berbasis stamina, dan audio sintetis tiga lapis.
- `baseline_game.py` dan tes room-based dipertahankan sebagai regresi; save v4
  dipisah ke `saves/nur-v4.json`.
