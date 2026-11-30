# Laporan Pemeriksaan Bug — NOOR (v7)

Tanggal: 29–30 November 2026
Sifat pemeriksaan: **read-only** (sesi 1 dan 2). Tidak ada source code yang diubah. Satu-satunya file yang ditulis adalah laporan ini.

**Sesi 2** (30 November 2026) mengaudit merge `131a1ea` ("merge branch for the platformer and the asset") beserta working tree saat itu. Working tree bergerak selama audit; temuan yang hanya berlaku pada perubahan yang belum di-commit ditandai eksplisit (terutama B-20 dan B-30).

---

## Sesi 2 — 30 November 2026 (audit pasca-merge v7.1)

### Cakupan dan metode

Yang diperiksa: `noor/scenes/gameplay.py`, `noor/entities/{player,platform,monster,creature}.py`, `noor/systems/{camera,checkpoint,sanity,fragments}.py`, `noor/systems/obstacles/*`, `noor/gfx/{terrain,player_sprite}.py`, `noor/gfx/world/{vista,islands}.py`, `src/procedural_generation/prc_world/*`, dan `src/procedural_generation/prc_animation/*`.

Metode: pembacaan kode, render frame headless (`SDL_VIDEODRIVER=dummy`), simulasi fisika frame-by-frame, pembandingan data level tiap stage, dan pembandingan `git diff HEAD`. Test suite dijalankan ulang.

### Ringkasan sesi 2

- **1 bug kritis**: respawn checkpoint menjatuhkan pemain ke dalam tanah dan memicu death loop tanpa akhir (B-20).
- **4 bug tinggi**: checkpoint stage 4 menumpuk di satu titik (B-21), trap hanya menyala sekali (B-22), kamera mulai dari x=0 sehingga pemain di luar layar pada stage 2–4 (B-23), dan obstacle digenerate di ruang kosong karena memakai koordinat absolut (B-24).
- **6 bug sedang**: knockback terbalik, lompatan ganda di platform bouncy, moving platform tidak membawa pemain, enemy tanah bisa terbang, memory slot fragment reset tiap level, dan `CrackedPlatform` masih solid di HEAD.
- **4 masalah visual**: kotak cokelat di balik terrain, sprite pemain mengambang 13 px, pohon foreground menutupi pemain, dan HUD/marker debug masih tampil.
- Test suite: **1 failed, 142 passed** — satu-satunya kegagalan tetap test usang `test_prc_creature.py::test_factory_spawn` (B-19).

### Temuan baru

#### B-20 — Respawn checkpoint menaruh pemain 64 px di dalam tanah; berujung death loop (Kritis, regresi working tree)

**Lokasi:** `noor/scenes/gameplay.py:685-692`, `noor/systems/checkpoint.py:8-20`, `noor/scenes/gameplay.py:118-121`, `noor/entities/player.py:96-101`.

`_respawn()` melakukan `self.player.x, self.player.y = self.checkpoint.respawn()`. Checkpoint disimpan dengan `y = p.y` (permukaan platform), bukan `p.y - PLAYER_H`. Jadi pemain ditempatkan dengan kaki **64 px di bawah permukaan**.

Di HEAD, collision masih menoleransi dan menaikkan pemain satu frame kemudian. Namun working tree menambahkan syarat `self.y <= py` pada `vertical_overlap`. Setelah gravitasi membuat `self.y > py`, pemain tidak pernah bisa mendarat dan jatuh melewati tanah.

**Reproduksi (working tree):**

```
scene._respawn()
# 180 frame (3 detik) kemudian:
deaths 1 -> 5, y=683, S=3
```

Simulasi terisolasi: `Player(1248, 640)` di platform `y=640` → setelah 1 detik `y=1656` dan `on_ground=False`. Jika dimulai dari `y=576` (= `640 - PLAYER_H`), pemain langsung mendarat dan `on_ground=True`.

**Dampak:** kematian pertama mengunci run dalam loop mati–respawn. Sanity turun ke floor 3, tetapi tidak ada game over, jadi pemain tidak bisa keluar dari loop. Ini blocker.

**Saran:** simpan checkpoint sebagai `p.y - PLAYER_H` (atau kurangi saat respawn), reset `vy`, `on_ground`, dan `_standing_on`. Tambahkan test: `_respawn()` → 60 frame → `on_ground is True` dan `deaths` tidak bertambah.

---

#### B-21 — Semua checkpoint stage 4 menumpuk di satu titik; respawn melompat 3.160 px (Tinggi)

**Lokasi:** `noor/scenes/gameplay.py:111-124`, `noor/scenes/gameplay.py:265-268`.

Checkpoint dicari dengan `min(ground_platforms, key=lambda q: abs(q.x + q.width*0.5 - cx))` dan disimpan di **tengah platform**. END_VOID (stage 4) hanya punya satu ground run: `x=6500..12900`. Akibatnya ketiga checkpoint jatuh ke titik yang sama:

```
spawn [6540, 580]
ground runs: 1  (6500..12900)
checkpoints: [(9700, 640), (9700, 640), (9700, 640)]
```

Karena `checkpoint.load()` langsung memakai `cps[0]`, mati di dekat spawn (x=6540) akan me-respawn pemain di x=9700 — maju 3.160 px. `game.state["checkpoint_id"]` juga tidak pernah dibaca saat scene dibuat, sehingga checkpoint terakhir selalu hilang setiap transisi level.

**Saran:** pilih platform berdasarkan irisan x (`p.x <= cx <= p.x+p.w`), bukan jarak ke center; batasi satu checkpoint per platform; hormati `checkpoint_id` saat inisialisasi; simpan posisi respawn sebagai `p.y - PLAYER_H` (lihat B-20).

---

#### B-22 — Trap hanya menyala sekali, lalu dorman permanen (Tinggi)

**Lokasi:** `noor/systems/obstacles/trap.py:53-64`, `noor/systems/obstacles/base.py:47-54`.

Saat cooldown selesai, `Obstacle.update` mengubah state ke `IDLE` dan mengeset `active_timer = 0.0`. Cabang IDLE di `TrapObstacle.update` hanya menyala jika `active_timer > 0.0`, sehingga trap tidak pernah re-arm.

**Reproduksi:**

```
frame 0   ACTIVE   0.48
frame 40  COOLDOWN 0.83
frame 80  COOLDOWN 0.17
frame 150 IDLE     0.00
frame 299 IDLE     0.00   # tetap dorman
```

**Dampak:** semua trap di level pada akhirnya menjadi dekorasi mati. Ini juga membuat trap yang di-generate dengan `start_active=False` hanya menyala sekali seumur level.

**Saran:** saat cooldown selesai, set `active_timer` ke delay re-arm (mis. `cooldown * 0.5`) alih-alih 0, atau tangani re-arm di `TrapObstacle.update` ketika state kembali IDLE.

---

#### B-23 — Scene mulai dengan kamera di x=0; pemain di luar layar pada stage 2–4 dan setiap transisi (Tinggi)

**Lokasi:** `noor/systems/camera.py:7-9`, `noor/scenes/gameplay.py:250-254`.

`Camera.__init__` selalu `self.x = 0.0`, sedangkan terrain tidak mulai di 0: `x0` stage 1–4 adalah 800, 3800, 5000, dan 6500. Scene tidak pernah men-seed kamera ke posisi spawn.

**Reproduksi (frame pertama setelah `GameplayScene` dibuat):**

```
stage 1: player x=840  camera x=0  screen x=840   (terlihat, tidak di tengah)
stage 2: player x=3936 camera x=0  screen x=3936  (di luar layar)
stage 3: player x=5040 camera x=0  screen x=5040  (di luar layar)
stage 4: player x=6540 camera x=0  screen x=6540  (di luar layar)
```

Kamera baru menyusul setelah ±0,3–0,4 detik. Karena setiap exit/stage membuat `GameplayScene` baru, sapuan kamera ini terjadi berulang, bukan hanya di awal run.

**Saran:** inisialisasi `camera.x` ke `clamp(spawn_x - SCREEN_W/2, x0, level_width - SCREEN_W)` atau panggil `camera.update` dengan `snap=True` sekali di `__init__`.

---

#### B-24 — Obstacle digenerate dengan koordinat absolut 0..length, padahal terrain mulai di x0 (Tinggi)

**Lokasi:** `noor/scenes/gameplay.py:308-318`, `noor/systems/obstacles/procgen.py:31-74`.

`GenConstraints(level_width=length_px, spawn_x=spawn[0], ...)` tidak meneruskan `tiles["x0"]`. Generator menyebar obstacle dari `margin` (60 px) sampai `level_width - margin`, sehingga sebagian besar obstacle stage 2–4 berada di ruang kosong sebelum terrain dimulai.

**Reproduksi:**

```
stage 1: x0=800  obstacles 10, 2 di x < x0
stage 2: x0=3800 obstacles 12, 3 di x < x0
stage 3: x0=5000 obstacles 15, 7 di x < x0
stage 4: x0=6500 obstacles 19, 11 di x < x0
```

Contoh stage 4: moving platform di x=60/1885/3711/5537, trap di x=6160–6700, enemy di x=2093/4212/6307 — sementara pemain mulai di x=6540 dan tanah baru ada di 6500. Trap idle juga digambar sebagai kotak hitam (`30,30,30`) sehingga terlihat seperti kotak UI di langit.

**Dampak:** separuh obstacle tidak pernah bisa dijangkau; sebagian trap/enemy melayang di void; biaya render dan update terbuang. Ini juga akar dari B-21 dan B-31.

**Saran:** normalisasi seluruh koordinat level ke lokal (`world_x - x0`) sejak `_terrain_to_level_dict`, atau teruskan `x0`/`world_left` ke `GenConstraints` dan mulai generate dari `x0`.

---

#### B-25 — Knockback mendorong pemain ke arah sumber damage (Sedang)

**Lokasi:** `noor/scenes/gameplay.py:511`, `noor/scenes/gameplay.py:633`.

```python
self.player.x += -60 if obs.rect.centerx < self.player.x else 60
```

Jika obstacle berada di kiri pemain (`centerx < player.x`), pemain justru didorong **ke kiri**, yaitu menembus obstacle. Seharusnya tanda dibalik. Kontak monster juga selalu `self.player.x -= 50`, tanpa melihat sisi, sehingga bisa mendorong pemain ke jurang/hazard.

**Saran:** `direction = 1 if obs.rect.centerx < player_center else -1; player.x += direction * 60`, dan untuk monster gunakan `sign(player.centerx - monster.centerx)`.

---

#### B-26 — Platform bouncy memberi lompatan gratis di udara, dan tombol lompat memotong bounce (Sedang)

**Lokasi:** `noor/entities/player.py:70-80`, `noor/entities/player.py:112-116`, `noor/entities/platform.py:146-155`.

Saat mendarat di bouncy, `coyote` sudah di-set `COYOTE` (0,1 dtk) karena `on_ground` masih True di awal frame. `on_land` mengubah `vy` dan `on_ground`, tetapi tidak mengosongkan `coyote`. Akibatnya tombol Space dalam 0,1 detik berikutnya memicu lompatan lagi di udara.

**Reproduksi:**

```
BouncyPlatform, tanpa jump: apex 259 px
BouncyPlatform, jump pada frame 2: apex 208 px   # bounce justru lebih rendah
BouncyPlatform, jump pada frame 4: vy berubah -766 -> -700, coyote 0.0
```

`TESTING_SUMMARY.md` mengklaim bouncy "disables double-jump opportunity"; hasil pengukuran menunjukkan sebaliknya.

**Saran:** set `player.coyote = 0.0` di `BouncyPlatform.on_land`; jangan izinkan jump saat `vy < 0` (atau gunakan `vy = min(vy, -JUMP_V)` agar tidak memperlambat bounce).

---

#### B-27 — Moving platform tidak membawa pemain (Sedang)

**Lokasi:** `noor/scenes/gameplay.py:456-461`, `noor/entities/platform.py:73-79`.

`blocking_rects()` dari obstacle dikonversi menjadi `Platform(r.x, r.y, r.w, r.h)` baru setiap frame. `Platform.on_stand` adalah no-op; collision hanya menempelkan `player.y` ke atas platform. Tidak ada delta x yang diteruskan ke pemain.

**Reproduksi:** platform bergerak 50 px; pemain yang berdiri di atasnya bergeser **0.0 px**.

**Dampak:** platform bergerak menggelincir dari bawah pemain; pemain jatuh tanpa alasan yang terbaca.

**Saran:** simpan `last_rect` per obstacle dan tambahkan `dx` ke `player.x` saat pemain berdiri di atasnya (atau bungkus sebagai `Platform` yang menyimpan delta).

---

#### B-28 — Enemy tanah terbang mengejar pemain (Sedang)

**Lokasi:** `noor/systems/obstacles/enemy.py:66-84`.

Target chase memakai posisi pemain 2D, lalu `step_y` diterapkan tanpa batas terrain. `generate_patrol_enemies` menempatkan enemy di `floor_y - 80`, tetapi saat pemain berada di atas, enemy naik vertikal menembus udara/tanah.

**Reproduksi:** enemy mulai `y=560`, pemain di `y=300`; setelah 2 detik `enemy.rect.y == 300`.

**Dampak:** enemy patrol yang seharusnya ground-based berubah menjadi flying chaser; pola lompat pemain tidak lagi relevan.

**Saran:** batasi `step_y` ke 0 untuk enemy non-flying, atau tandai `flying` pada `EnemyObstacle` dan hanya izinkan chase vertikal untuk tipe itu.

---

#### B-29 — Memory slot fragment reset di setiap transisi level (Sedang)

**Lokasi:** `noor/scenes/gameplay.py:264-266`, `noor/systems/fragments.py:8-17`.

`GameplayScene` membuat `FragmentSystem` baru setiap level, sehingga `slots`, `forgotten_count`, dan timer retensi (150 detik di stage 1) kembali kosong setiap exit/stage. Karena exit saat ini meregenerasi level yang sama, mekanik "ingat vs lupa" tidak pernah mencapai tekanan `MAX_SLOTS` (6); pemain bisa keluar-masuk untuk mereset timer tanpa penalti.

**Dampak:** sistem memori yang menjadi tema utama game kehilangan konsekuensi jangka panjang; `forgotten_count` tidak merepresentasikan satu run.

**Saran:** simpan slots/timer di `game.state` atau buat satu `FragmentSystem` persisten yang di-share antar-scene.

---

#### B-30 — Di HEAD, `CrackedPlatform` tetap solid setelah pecah; monster mengabaikan `is_solid` (Sedang)

**Lokasi:** `noor/entities/platform.py:161-165`, `noor/entities/monster.py:33-40` dan `:122-132`.

`git diff HEAD` menunjukkan properti `CrackedPlatform.is_solid` baru ditambahkan di working tree. Di HEAD, class mewarisi `Platform.is_solid == True`, jadi platform yang sudah pecah tetap menahan pemain walau digambar sebagai ghost.

Selain itu, di HEAD `Monster._apply_physics` tidak memeriksa `is_solid`, sehingga monster tetap berjalan di atas platform yang sudah pecah.

**Update:** working tree sudah menambal keduanya — `CrackedPlatform.is_solid` mengembalikan `not self._broken`, dan loop collision monster melewati platform non-solid. Keduanya belum di-commit.

**Saran:** commit kedua perbaikan tersebut dan tambahkan test regresi: platform pecah → pemain dan monster sama-sama jatuh.

---

#### B-31 — Progress sanity memakai x absolut, bukan posisi relatif terhadap x0 (Rendah–Sedang)

**Lokasi:** `noor/scenes/gameplay.py:561`.

```python
stage_progress = self.player.x / max(1, self.level.get("length_px", 1))
```

Karena terrain mulai di x0 (800/3800/5000/6500), progress awal stage bukan 0:

```
stage 2: 3936 / 10200 = 0.386  -> cap awal ~79 (bukan 88)
stage 4: 6540 / 12900 = 0.507  -> cap awal ~21 (bukan 35)
```

**Dampak:** kapasitas cahaya sudah terpotong di awal stage, dan naik-turun cap antar-stage tidak konsisten. Jika pemain berjalan mundur, progress menurun dan cap bisa naik lagi.

**Saran:** `progress = (player.x - x0) / (length - x0)`, dan simpan `x0` di level dict.

---

#### B-32 — Kotak cokelat solid di balik terrain setengah transparan (Rendah, visual)

**Lokasi:** `noor/gfx/terrain.py:408-419`, `noor/scenes/gameplay.py:826-834`.

Run lebar digambar sebagai `pygame.draw.rect(islands.ROCK, area)` lalu ditimpa `floor_sprite` yang hanya **52,4% opaque** (alpha pojok kanan-bawah 0). Run sempit dan ledge mengambang juga mendapat rect `ROCK` di belakang `ledge_sprite`.

**Bukti:** dari 44 run ground stage 1, hanya 3 yang cukup lebar untuk floor strip; stage 4 punya 1 run 6.400 px. Hasil render menunjukkan blok cokelat dengan tepi lurus di bawah tanah dan di bawah ledge.

**Saran:** isi silhouette tanah secara opak sampai bawah layar (bukan rect setinggi strip), atau gambar `ROCK` hanya di area yang tidak tertutup sprite; jangan menggambar rect di belakang ledge yang lebih pendek.

---

#### B-33 — Sprite pemain di-bottom-align, bukan memakai pivot; mengambang 13 px (Rendah, visual)

**Lokasi:** `noor/scenes/gameplay.py:768-772`, `assets/sprites/licht/manifest.json`.

```python
bx = feet_x - pivot[0]
by = feet_y - frame.get_height()   # seharusnya feet_y - pivot[1]
```

Manifest memakai pivot `[52, 68]`, frame 104×104, dan konten idle berakhir di y≈91. Akibatnya kaki visual berada 13 px di atas permukaan. Lebar visual ~52 px juga jauh lebih besar dari collider 28 px.

**Saran:** gunakan `pivot[1]` untuk y (atau crop berdasarkan bounding box konten), dan selaraskan lebar collider dengan visual.

---

#### B-34 — Pohon foreground digambar di atas pemain (Rendah, visual)

**Lokasi:** `noor/scenes/gameplay.py:777`, `noor/gfx/world/vista.py:90-91`.

`self._draw_vista(surface, foreground=True)` dipanggil setelah blit pemain. Plane 1 berisi batang pohon setinggi layar dengan parallax 1.12, sehingga batang besar melintas di depan karakter.

**Saran:** gambar foreground sebelum pemain, atau pindahkan plane 1 ke belakang player (parallax < 1).

---

#### B-35 — HUD debug, marker reach, dan vignette masih tampil di build normal (Rendah, UX)

**Lokasi:** `noor/scenes/gameplay.py:779-790`, `noor/scenes/gameplay.py:835-845`.

Teks `S:99 R:416 stage:1`, bar sanity/stamina, marker hijau/merah/biru/amber di platform, dan lingkaran vignette dengan tepi keras masih selalu digambar. Tidak ada flag `dev` yang memisahkannya dari build normal.

**Saran:** bungkus HUD debug dan marker dengan `self.dev is not None` (atau opsi accessibility/debug), lalu ganti dengan HUD final.

---

### Status temuan sesi 1

| ID | Status | Catatan |
|---|---|---|
| B-01 | **Masih** | 146 file `__pycache__` ter-track dari 690 file; tidak ada `.gitignore`. |
| B-02 | **Fixed** | Exit sekarang memakai `ex.get("to_level") or "procedural"`; sudah masuk commit. |
| B-03 | **Sebagian** | Subclass platform sudah dipakai, tetapi `is_one_way`/`one_way` masih diabaikan dan tidak ada side-collision. |
| B-04 | **Masih** | `try_flare` tidak punya pemanggil. |
| B-05 | **Masih** | Diverifikasi ulang: state `notice` tetap macet (timer 0,85, vx 0) setelah pemain pergi. |
| B-06 | **Masih** | Diverifikasi ulang: state stage=4/clock=3300 → Enter di title langsung ke `EndingScene`. |
| B-07 | **Masih** | `load_progress` tidak punya pemanggil di `noor/`, `src/`, atau `tests/`. |
| B-08 | **Masih** | `instance_id` masih memakai `len(self.active_instances) + 1`. |
| B-09 | **Sebagian** | Stage sekarang mengubah zona/bioma (prc_world), tetapi posisi pemain tetap reset saat stage/exit. |
| B-10 | **Masih** | `set_stage` masih bisa menaikkan cap; belum ada pemanggil. |
| B-11 | **Masih** | `seamless_loop` masih memakai `fade[:, None]`. |
| B-12 | **Masih** | `... and False` masih ada di `glitch.py:50`. |
| B-13 | Tidak diperiksa ulang | — |
| B-14 | Tidak diperiksa ulang | — |
| B-15 | Tidak relevan | Jalur gameplay sekarang memakai `prc_world`, bukan `prc-platform`. |
| B-16 | Tidak diperiksa ulang | — |
| B-17 | **Masih laten** | `card.procedural` masih tidak ada di `data/strings`, tetapi belum dirender. |
| B-18 | Tidak diperiksa ulang | — |
| B-19 | **Masih** | Satu-satunya test yang gagal. |

### Hasil test sesi 2

| Perintah | Hasil |
|---|---|
| `python -m pytest -q` | **1 failed, 142 passed**, 6 warnings (29 detik) |

Kegagalan: `test_prc_creature.py::test_factory_spawn` (`AttributeError: 'ProceduralCreatureInstance' object has no attribute 'vocal_audio_paths'`), test usang yang sama dengan B-19. `test_platforms.py` (untracked, ditambahkan proses lain) juga ikut dikoleksi pytest dan mengembalikan `bool`, memunculkan `PytestReturnNotNoneWarning`.

### Batasan sesi 2

- Working tree berubah selama audit (file `player.py`, `platform.py`, `test_platforms.py`, dan artefak test baru). Temuan B-20/B-30 bergantung pada perubahan yang belum di-commit dan bisa berbeda setelah commit berikutnya.
- Tidak ada audio yang didengar; semua render memakai `SDL_VIDEODRIVER=dummy`.
- Tidak ada playtest interaktif; temuan berasal dari simulasi dan render frame.
- Tidak menjalankan fuzzing; tidak menguji Windows/macOS.

### Prioritas perbaikan sesi 2

1. **B-20** — perbaiki respawn (blocker, murah).
2. **B-24 + B-23** — normalisasi koordinat level ke lokal; ini sekaligus memperbaiki B-21 dan B-31.
3. **B-22, B-25, B-26, B-27, B-28** — logic gameplay yang salah.
4. **B-29, B-30** — persistensi memory dan commit fix platform.
5. **B-32–B-35** — visual/readability.
6. Sisa sesi 1: **B-01, B-04, B-05, B-06, B-07, B-19**.

---

# Sesi 1 — 29 November 2026 (audit awal)

## Ringkasan

Saya membaca modul gameplay, fisika, sanity, save, audio, serta modul prosedural (`prc-platform`, `prc-creature`, `prc-audio`, `prc-animation`), menjalankan seluruh test suite, `ruff`, dan beberapa skrip reproduksi terarah.

Hasil singkat:

- **1 kegagalan test** tersisa, dan itu berasal dari file test lama di root (`test_prc_creature.py`), bukan dari kode produksi.
- **2 bug gameplay yang terlihat jelas**: tipe platform dari generator diabaikan seluruhnya, dan mekanik flare tidak pernah dipanggil.
- **Beberapa bug state/logic**: monster "notice" bisa macet permanen, factory creature memakai ulang ID sehingga menimpa instance lain, progress save tidak pernah dibaca, dan game baru mewarisi state run sebelumnya.
- **Masalah higiene repo**: 104 file `.pyc` ikut di-track Git dan tidak ada `.gitignore`. Ini sempat membuat test membaca bytecode lama dan gagal padahal source-nya benar.

Tidak ada crash level-import. Smoke test gameplay 600 frame (gerak, lompat, mati, respawn, gambar) berjalan tanpa exception.

## Metode dan bukti

Perintah yang dijalankan:

```bash
python -m pytest -q                     # 1 failed, 245 passed
PYTHONPYCACHEPREFIX=/tmp/noorpyc python -m pytest -q   # 245 passed
ruff check --output-format concise .
python -m compileall -q src/procedural-generation/prc-audio
```

Pemeriksaan tambahan: pembacaan level hasil `generate_level()` untuk tiap stage/seed, simulasi 60 detik AI creature, simulasi state machine monster, pengukuran seam loop audio, dan pengecekan determinisme/ID factory.

---

## Temuan

### B-01 — File `.pyc` di-track Git, tanpa `.gitignore` (Tinggi, higiene)

**Lokasi:** seluruh repo.

- `git ls-files | grep -c "__pycache__"` → **104** file.
- Tidak ada `.gitignore` di root (`git check-ignore` menyatakan file pyc *not-ignored*).
- `assets/audio/cache` (60 WAV, ~9,3 MB) juga ikut ter-track, padahal cache runtime sudah tidak menulis ke disk.

**Dampak:** Python dapat memuat bytecode yang tidak sesuai source. Saat pemeriksaan, `tests/test_gameplay.py` sempat gagal karena memakai pyc lama; setelah cache dipaksa bersih (`PYTHONPYCACHEPREFIX`) seluruh test gameplay lulus. Ini juga membuat review Git berisik dan menambah ukuran repo.

**Saran:** hapus `__pycache__`/`.pyc` dari index (`git rm -r --cached ...`), tambahkan `.gitignore` (`__pycache__/`, `*.py[co]`, `.pytest_cache/`, `assets/audio/cache/`), lalu commit pembersihan terpisah.

---

### B-02 — Exit level di commit HEAD masih mengakhiri game (Tinggi, regresi)

**Lokasi:** `noor/scenes/gameplay.py:485-488`, `src/procedural-generation/prc-platform/generator.py:120`.

Generator selalu membuat exit dengan `to_level: None`:

```python
"exits": [{"x": int(length - 80), "to_level": None, ...}]
```

Di **HEAD**, gameplay memakai `ex.get("to_level", "procedural")`. Karena key-nya ada dan nilainya `None`, hasilnya `None` → `_go_to_level(None)` → `EndingScene`, bukan level berikutnya.

**Catatan penting:** working tree saat ini sudah menambal baris itu menjadi `ex.get("to_level") or "procedural"` (terlihat di `git diff`), dan dengan source itu test exit lulus. Jadi bug ini ada di commit, bukan di working tree. **Update sesi 2:** perbaikan sudah masuk commit `131a1ea`.

**Dampak:** build dari commit bersih langsung menuju ending saat menyentuh exit pertama; progression lewat exit tidak berjalan.

**Saran:** commit perbaikan `or "procedural"` tersebut, dan putuskan apakah exit memang "endless" (regenerate level yang sama) atau harus membawa stage berikutnya.

---

### B-03 — Tipe platform dari generator diabaikan (Sedang–Tinggi)

**Lokasi:** `noor/scenes/gameplay.py:127-129`.

```python
for p in self.level.get("platforms", []):
    self.platforms.append((p["x"], p["y"], p["w"], p["h"]))
```

Generator menghasilkan lima tipe: `solid`, `oneway`, `lit_only`, `moving`, `hazard` (`prc-platform/platforms.py`). Gameplay hanya menyimpan posisi/ukuran, sehingga:

- platform `oneway` tidak bisa ditembus dari bawah,
- `lit_only` selalu terlihat dan selalu solid,
- `moving` tidak pernah bergerak,
- `hazard` tidak melukai apa pun.

**Bukti:** `generate_platforms(seed=0)` menghasilkan `['hazard', 'lit_only', 'moving', 'oneway', 'solid']`, tetapi `grep` di `noor/` tidak menemukan pemakaian `p["type"]` untuk platform.

**Dampak:** variasi level yang dijanjikan generator tidak sampai ke permainan; hazard/moving platform hanya dekorasi.

**Saran:** simpan dict platform utuh atau field `type`, lalu tangani di `Player`/`Monster` dan `draw` (termasuk update posisi platform `moving`).

---

### B-04 — Mekanik flare tidak terhubung (Sedang)

**Lokasi:** `noor/scenes/gameplay.py:292`, `noor/entities/player.py:102-109`.

Tombol `F` hanya menyalakan `self.inp.flare = True`. Tidak ada pemanggilan `player.try_flare(...)` di mana pun (`grep` hanya menemukan definisi dan input). Akibatnya `FLARE_COST`, `FLARE_MIN_S`, `FLARE_RADIUS_MULT`, `FLARE_DURATION`, `FLARE_COOLDOWN`, dan `Player.flare_cooldown` tidak pernah dipakai.

**Dampak:** pemain melihat kontrol flare (jika didokumentasikan) tetapi tidak ada efek; radius cahaya tidak pernah membesar.

**Saran:** panggil `try_flare` di `update` saat `inp.flare`, lalu pakai radius flare di `SanitySystem.radius()`/drawing dan mainkan cue `flare`.

---

### B-05 — Monster macet permanen di state `notice` (Sedang)

**Lokasi:** `noor/entities/monster.py:86-96`.

Saat pemain terlihat, state berubah ke `notice`. Jika pemain pergi sebelum `notice_timer` habis, hanya state `chase` yang dikembalikan ke `patrol`; `notice` tidak pernah di-reset. Monster lalu berhenti (`vx = 0`) selamanya.

**Reproduksi:**

```
near: notice 0.85
far : notice 0.85 vx 0.0   # 120 frame kemudian, tetap notice
```

**Dampak:** monster berhenti berpatroli setelah sekali hampir melihat pemain.

**Saran:** di cabang `else` (di luar sight), reset `notice` → `patrol` dan nolkan `notice_timer`.

---

### B-06 — Game baru mewarisi stage/clock run sebelumnya (Sedang)

**Lokasi:** `noor/scenes/title.py:13-15`, `noor/scenes/gameplay.py:114-118`, `noor/game.py:55-66`.

`TitleScene` memulai `GameplayScene` tanpa mereset `game.state`. Setelah ending, `stage` masih 4 dan `clock_seconds` sudah melewati `CLOCK_FINAL`.

**Reproduksi:** state `stage=4`, `clock_seconds=99999` → tekan Enter di title → scene baru langsung mengganti diri ke `EndingScene` pada frame pertama.

**Dampak:** "main lagi" tidak bisa dimainkan; pemain terjebak di ending.

**Saran:** reset state run (`stage`, `clock_seconds`, `S`, `cap`, `deaths`, `fragments_*`, `checkpoint_id`, `rng_seed`) saat mulai run baru.

---

### B-07 — Progress disimpan tetapi tidak pernah dimuat (Sedang)

**Lokasi:** `noor/core/save.py:27-35`, `noor/scenes/gameplay.py:503`.

`save_progress` dipanggil setiap transisi level, tetapi `load_progress` tidak punya pemanggil di seluruh repo. Tidak ada resume; `Game.__init__` hanya membaca settings.

**Dampak:** fitur checkpoint/progress seolah ada (file JSON ditulis) tetapi tidak berfungsi setelah restart. Checkpoint juga hanya berlaku dalam satu sesi.

**Saran:** muat progress di `Game.__init__`/Title, validasi versi & stage, lalu tawarkan "Lanjutkan" atau abaikan secara eksplisit.

---

### B-08 — `CreatureFactory` memakai ulang ID dan menimpa instance (Sedang)

**Lokasi:** `src/procedural-generation/prc-creature/creature_factory.py:111`.

```python
instance_id = f"creature_{archetype.value}_{len(self.active_instances) + 1}"
```

ID bergantung pada jumlah instance aktif, bukan penghitung monoton. Setelah despawn, ID bisa bertabrakan.

**Reproduksi:**

```
['creature_prey_1', 'creature_prey_2', 'creature_prey_3']
despawn creature_prey_2
spawn baru -> 'creature_prey_3'
aktif: ['creature_prey_1', 'creature_prey_3']   # creature lama tertimpa
```

**Dampak:** satu creature aktif hilang diam-diam dari dictionary; populasi/territory menjadi tidak konsisten.

**Saran:** gunakan counter `self._next_id` yang hanya bertambah, atau UUID deterministik dari seed + urutan spawn.

---

### B-09 — Parameter `stage` tidak mengubah level; transisi stage mengembalikan pemain ke awal (Sedang)

**Lokasi:** `src/procedural-generation/prc-platform/generator.py:18-55`, `noor/scenes/gameplay.py:360-368, 499-508`.

`generate_platforms(seed, length, difficulty, stage)` menerima `stage`, tetapi body-nya tidak memakainya. Untuk seed yang sama:

```
platforms identical across stage: True (27 platform)
```

Stage hanya mengubah jumlah fragment (5 vs 3). Selain itu, saat clock memaksa stage naik, `_go_to_level("procedural")` membuat scene baru dengan seed yang sama dan pemain kembali ke `spawn` (x=160).

**Dampak:** tingkat kesulitan tidak benar-benar naik, dan pemain kehilangan posisi/progress di tengah level saat stage berganti.

**Saran:** pakai `stage` untuk gap/lebar/tipe platform dan musuh; bawa posisi pemain (atau checkpoint terdekat) saat regenerasi stage.

---

### B-10 — `SanitySystem.set_stage` bisa menaikkan cap (Rendah)

**Lokasi:** `noor/systems/sanity.py:31-34`.

```python
if self.cap > C.CAP[self.stage][1]:
    self.cap = C.CAP[self.stage][0]
```

Dibandingkan dengan batas *bawah* stage, sehingga cap yang sudah rendah bisa dinaikkan kembali.

**Reproduksi:** `SanitySystem(stage=2); cap=70; set_stage(2)` → cap menjadi **88**.

**Dampak:** sanity bisa "sembuh" tanpa gameplay saat stage di-set ulang.

**Saran:** clamp cap ke rentang stage, jangan menaikkannya: `self.cap = min(max(self.cap, lo), hi)`.

---

### B-11 — `seamless_loop` crash untuk input mono dan tidak memperbaiki seam (Rendah)

**Lokasi:** `noor/audio/synth.py:120-133`.

`fade = np.linspace(...)[:, None]` membuat `mixed` berbentuk `(xf, xf)` untuk input 1-D:

```
ValueError: could not broadcast input array from shape (2205,2205) into shape (2205,)
```

Untuk input stereo, fungsi ini menyalin `mixed` ke kepala dan ekor, sehingga seam justru membesar:

```
before seam 0.0000  p99 0.0627
after  seam 0.8662  p99 0.0627
```

**Dampak:** fungsi publik tidak aman untuk mono; jika dipakai untuk loop, hasilnya klik. Saat ini belum ada pemanggil, jadi dampaknya laten.

**Saran:** tangani 1-D/2-D terpisah dan gunakan metode "render ekstra lalu crossfade ke kepala" seperti `dsp.detune(periodic=True)`.

---

### B-12 — `GlitchSystem._disabled` punya cabang mati (Rendah)

**Lokasi:** `noor/systems/glitch.py:49-50`.

```python
... or bool(self.accessibility.get("reduce_flash", False) and False)
```

Ekspresi `and False` membuat bagian `reduce_flash` tidak pernah berpengaruh. Selain itu `update` mengalikan `p *= 0.5` untuk `reduce_glitch` padahal `_disabled()` sudah mengembalikan lebih awal.

**Dampak:** opsi aksesibilitas `reduce_flash` tidak mengurangi glitch seperti yang mungkin diharapkan; kode membingungkan.

**Saran:** hapus `and False`, atau hubungkan `reduce_flash` ke sistem flash/blankout yang terpisah.

---

### B-13 — Cabang perilaku duplikat: `INTERCEPT`/`SHIELD` tidak pernah dievaluasi (Rendah)

**Lokasi:** `src/procedural-generation/prc-creature/behavior_engine.py:298` vs `:356` dan `:360`.

`INTERCEPT` dan `SHIELD` sudah ditangani di cabang gabungan `(PROTECT, SHIELD, INTERCEPT)` lebih atas, sehingga cabang khusus di bawahnya tidak pernah tercapai. Utility jarak-based untuk `INTERCEPT` (0.7 bila <300 px) dan `SHIELD` (0.8 bila ada creature lain) tidak pernah dipakai.

**Dampak:** perilaku guardian tidak sesuai desain; sulit di-debug karena terlihat "ada" di kode.

**Saran:** hapus cabang duplikat atau pindahkan `INTERCEPT`/`SHIELD` keluar dari cabang gabungan.

---

### B-14 — Hook vokal transisi tidak dikonsumsi; langkah monster memakai cue `land` (Rendah)

**Lokasi:** `src/procedural-generation/prc-creature/behavior_engine.py:195-203`, `noor/entities/creature.py:190-395`, `noor/scenes/gameplay.py:463-470`.

`BehaviorStateMachine` mengisi `pending_vocalization` saat transisi state dan menyediakan `take_vocalization()`, tetapi tidak ada pemanggil. `ProceduralMonster` memakai `pending_vocal` sendiri (cooldown 4–7 detik), sehingga vokal transisi tidak pernah berbunyi.

Selain itu:

```python
footstep = getattr(m, "pending_footstep", None)
if footstep and hasattr(self.audio, "cue"):
    self.audio.cue("land")
```

Semua material langkah kaki creature dipetakan ke suara `land` pemain; nilai `footstep` tidak dipakai.

**Dampak:** audio creature kurang reaktif, dan langkah creature berbunyi seperti pemain mendarat.

**Saran:** konsumsi `take_vocalization()` di `update` creature, dan petakan `pending_footstep` ke material/footstep cue yang sesuai.

---

### B-15 — Penempatan fragment mengabaikan seed level (Rendah)

**Lokasi:** `src/procedural-generation/prc-platform/generator.py:82-92`.

`place_fragments` memakai `random.Random(12345)` tetap, bukan seed level. Untuk seed level berbeda, posisi fragment tetap sama.

**Dampak:** variasi level berkurang; dua run dengan seed berbeda memiliki pola fragment identik.

**Saran:** teruskan `seed`/RNG level ke `place_fragments`.

---

### B-16 — Preview intensity ramp di tool audio saturasi terlalu cepat (Rendah)

**Lokasi:** `tools/generate_audio.py:31-47`.

```python
w = ambience.mix_weights(start / max(1.0, total_n - loop_n))
```

Dengan loop 8 detik dan total 30 detik, indeks sudah >1 pada loop kedua, sehingga `mix_weights` meng-clamp ke 1. Sweep 0→1 hanya terjadi di segmen pertama, bukan sepanjang file.

**Dampak:** file preview tidak merepresentasikan ramp intensity yang dimaksud.

**Saran:** normalisasi terhadap `total_n` (bukan `total_n - loop_n`) dan/atau interpolasi antar loop.

---

### B-17 — String `card.procedural` tidak ada (Rendah)

**Lokasi:** `src/procedural-generation/prc-platform/generator.py:120`, `data/strings/id.json`, `data/strings/en.json`.

Generator menulis `card_key: "card.procedural"`, tetapi key itu tidak ada di kedua file bahasa. Saat ini `card_key` belum dirender oleh gameplay (yang memakai `level.procedural`), jadi belum terlihat; begitu kartu level ditampilkan, yang muncul adalah nama key mentah.

**Saran:** tambahkan `card.procedural` di kedua bahasa atau hapus field jika tidak dipakai.

---

### B-18 — Anotasi `SizeClassParams` tidak terdefinisi (Info)

**Lokasi:** `src/procedural-generation/prc-creature/morphology_generator.py:204, 245, 456, 538`.

Ruff melaporkan `F821 Undefined name 'SizeClassParams'`. File memakai `from __future__ import annotations`, jadi aman saat runtime. Namun `typing.get_type_hints()` akan gagal, dan IDE/type-checker menganggapnya error.

**Saran:** impor `SizeClassParams` dari `archetype_definition` (hanya untuk anotasi).

---

### B-19 — Test root `test_prc_creature.py` sudah usang (Rendah)

**Lokasi:** `test_prc_creature.py:74`.

Test memakai `inst.vocal_audio_paths`, sedangkan `ProceduralCreatureInstance` sekarang menyimpan `vocal_audio` (array in-memory). Ini satu-satunya test yang gagal:

```
AttributeError: 'ProceduralCreatureInstance' object has no attribute 'vocal_audio_paths'
```

**Dampak:** suite selalu merah meski kode produksi benar; orang bisa mengira ada regresi.

**Saran:** perbarui test ke `vocal_audio`, atau pindahkan skrip manual ini keluar dari koleksi pytest.

---

## Hal yang dicek dan bukan bug (atau disengaja)

- **Collision platform memakai `max(h, 80)`** (`player.py:79`): platform tipis (h=20) tetap bisa dipijak dari sedikit di bawahnya. Ini longgar, tetapi konsisten antara player dan monster dan tidak menghasilkan crash; lebih tepat disebut tuning, bukan bug pasti.
- **Tidak ada collision dinding samping**: level berupa platform mengambang; pemain bisa menembus sisi platform. Ini desain level saat ini, bukan regresi.
- **`Engine.trigger_event` mengembalikan mono untuk `CREATURE_CALL`** padahal docstring menyebut stereo (`prc-audio/engine.py:116-158`). Perilakunya konsisten dan `AudioManager.play_array` menerima mono; hanya dokumentasi yang kurang tepat.
- **`AudioManager` tidak di-wire ke `noor`**: sesuai keputusan sebelumnya bahwa `prc-audio` masih standalone.
- **`validate_level` memakai `assert`**: aman selama dijalankan tanpa `python -O`; bukan bug runtime normal.
- **`DiseaseClock.forced_stage` punya cabang `CLOCK_FINAL` yang redundan** karena `CLOCK_FINAL > CLOCK_DEADLINE[4]`; tidak berbahaya.
- **`SpawnDirector`/`mercy` tidak terpakai**: `register_death`, `offer_calm`, `max_active`, `can_spawn` tidak dipanggil gameplay. Ini fitur yang belum diintegrasikan, bukan error.
- **Sistem mati lain**: `EventBus`, `LightingSystem`, `PhysicsWorld`, `PostFX`, `AssetCache`, `Trigger` tidak dipakai di jalur game. Kandidat pembersihan/implementasi.
- **Konfigurasi tak terpakai**: `CAMERA_DEADZONE_*`, `CAMERA_LOOKAHEAD`, `SHAKE_*`, `JUMP_CUT`, `LIT_ONLY_*`, `DARK_*`, `MERCY_*`, sebagian besar `FLARE_*`.
- **`MorphologyGenerator.generate` memakai RNG bersama** (`morphology_generator.py:154`): hasil berbeda bila generator yang sama dipakai berulang. `generate_creature()` membuat generator baru tiap panggilan sehingga deterministik, tetapi API kelasnya menyesatkan. `seed=override_seed or self.seed` juga memperlakukan `override_seed=0` sebagai "tidak di-set".
- **`Monster.reach`** tidak pernah di-reset setelah `True` (`monster.py:108`); saat ini tidak ada pembaca, jadi laten.

---

## Hasil test

| Perintah | Hasil |
|---|---|
| `python -m pytest -q` | **1 failed, 245 passed**; satu-satunya failure `test_prc_creature.py::test_factory_spawn` (test usang) |
| `PYTHONPYCACHEPREFIX=/tmp/... python -m pytest -q` | **245 passed** (tanpa failure) |
| `python -m pytest -q tests/test_gameplay.py` | 7 passed |
| `python -m pytest -q src/procedural-generation/prc-audio/tests` | 25 passed |
| `ruff check .` | 55 temuan; mayoritas unused import/gaya, plus 4 `F821` (B-18) |
| Smoke gameplay 600 frame | tanpa exception; respawn/death/jump/draw berjalan |

Catatan: kegagalan `test_exit_advances_level` dan `test_final_exit_goes_to_ending` yang sempat terlihat berasal dari cache bytecode lama (B-01), bukan source saat ini. Setelah cache segar, keduanya lulus.

## Batasan pemeriksaan

- Tidak bisa mendengar audio; kualitas hanya diukur numerik (peak, RMS, seam).
- Tidak menjalankan game secara interaktif dengan window asli; semua smoke test memakai `SDL_VIDEODRIVER=dummy`.
- Tidak menguji di Windows/macOS, hanya Linux.
- Tidak melakukan fuzzing menyeluruh; temuan berasal dari pembacaan kode, `ruff`, test suite, dan reproduksi terarah.

## Urutan perbaikan yang disarankan

1. **B-01** — bersihkan `.pyc` dari Git dan tambahkan `.gitignore`; ini mencegah hasil test menyesatkan.
2. **B-02/B-06/B-07** — benahi alur run: commit perbaikan exit, reset state saat run baru, dan muat progress.
3. **B-03/B-04/B-09** — sambungkan data level (tipe platform, stage) dan mekanik flare ke gameplay.
4. **B-05/B-08** — perbaiki state monster dan ID factory.
5. **B-10 s/d B-19** — perbaikan kecil, data string, dan pembersihan kode mati.
