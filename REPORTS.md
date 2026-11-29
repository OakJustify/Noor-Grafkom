# Laporan Pemeriksaan Bug — NOOR (v7)

Tanggal: 29 November 2026
Sifat pemeriksaan: **read-only**. Tidak ada source code yang diubah. Satu-satunya file yang ditulis adalah laporan ini.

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

**Catatan penting:** working tree saat ini sudah menambal baris itu menjadi `ex.get("to_level") or "procedural"` (terlihat di `git diff`), dan dengan source itu test exit lulus. Jadi bug ini ada di commit, bukan di working tree. Namun perbaikan tersebut belum tercatat di Git.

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
