# NUR v4 · The Long Way Home

Pengembangan terpisah dari `v3`: satu perjalanan panjang tentang ingatan,
cahaya yang dirawat, dan mesin yang masih bergerak. **Revisi setelah evaluasi
visual/gameplay; bukan klaim bahwa kualitas artistik sudah selesai.**

## Jalankan

Dari folder `Noor-Grafkom`:

```bash
python main.py
```

Tanpa argumen, perintah ini membuka menu. Launcher memakai Python dari `.venv-nur` jika tersedia, atau Python yang dipakai untuk menjalankan `main.py`. Argumen seperti `--room 3 --no-save` diteruskan ke gim. Lihat `python main.py --help` untuk daftar opsi.

Jika membuat lingkungan baru:

```bash
python3 -m venv .venv-nur
.venv-nur/bin/python -m pip install -r requirements-nur.txt
```

Di Windows, pilih Python yang mendukung dependensi gim, lalu jalankan:

```powershell
python -m venv .venv-nur
.\.venv-nur\Scripts\python.exe -m pip install -r requirements-nur.txt
```

**C** di menu melanjutkan checkpoint; `--continue` juga tersedia.
Kampanye pendek memakai `saves/nur-v4-short.json`. Checkpoint lama di `saves/nur-v4.json` tetap utuh, tetapi tidak dimuat karena rute dan koordinatnya berbeda.
`--no-save` menonaktifkan seluruh penulisan save.

Rute otomatis yang sama mencapai ending dalam **9:51**, sebelumnya **20:05**. Durasi pemain bisa berbeda. Empat wilayah pembuka, empat jenis teka-teki, fragmen utama, dan ending tetap ada.

## Kontrol

| Tombol | Fungsi |
|---|---|
| A/D atau ←/→ | Berjalan |
| Shift | Sprint 190 → 300 px/detik, menggunakan napas/stamina |
| Space / W / ↑ | Lompat; tahan saat turun untuk melayang setelah memakai stasiun sumbu |
| E / Ctrl | Rawat sumbu, mengingat jejak, mengambil pita, atau memegang peti/tali |
| W/S saat memegang tali | Naik/turun tali |
| Q | NYATA ↔ GAUNG: ubah persepsi dan platform yang benar-benar bisa diinjak |
| F (tahan) | Fokus cahaya: jangkauan bertambah, baterai lebih cepat berkurang |
| G | Letakkan lentera; tekan lagi di dekatnya untuk mengambil |
| E saat padam | Bara cadangan dan kembali ke stasiun terakhir |
| J | Atlas/jurnal; ←/→ mengganti halaman |
| M | Mute/unmute semua suara |
| Esc | Pause (Lanjutkan, Pengaturan, Ulangi ruangan, Menu utama) |

**Menu.** UI memakai kartu dan panel kertas: arahkan mouse lalu klik, atau
gunakan ↑/↓ (←/→ di layar kesulitan) dan Enter. Esc kembali/keluar. Layar
kesulitan (mudah/sedang/sulit), pengaturan suara, dan pause semuanya bisa
diakses dari menu utama; pilihan kesulitan ikut tersimpan di checkpoint.

**Papan Ingatan.** Di Rumah, jalan ke kanan melewati stasiun sumbu sampai
muncul petunjuk **E · Papan Ingatan**. Amati empat kotak yang menyala, lalu
klik kotak atau tekan **1 sampai 4** sesuai urutannya. Setiap sesi berisi dua
atau tiga ronde. Pilih **Ulangi ronde** jika salah; **Esc** menutup papan.
Papan bersifat opsional, dan waktu dunia berhenti selama papan terbuka.

## Mode Debug Noor

```bash
python main.py --debug
```

Saat bermain, tekan **F1** untuk membuka panel tujuan teka-teki. Simulasi
berhenti selama panel terbuka. **PageUp / PageDown** memilih tujuan secara
melingkar, **Enter** memindahkan Noor jika pendaratan aman, dan **F1 / Esc**
menutup panel. Jika tidak ada tempat mendarat yang aman, Noor tetap di tempat
dan panel tetap terbuka. Tombol angka tetap dipakai oleh teka-teki.

Sesi debug tidak menulis checkpoint. Tambahkan `--continue` untuk membaca
checkpoint yang ada. Pengembang dapat menimpa
`Game.on_teleport_to_puzzle(waypoint: PuzzleWaypoint) -> None` untuk menyiapkan
uji coba setelah Noor tiba. Hook bawaan tidak mengubah progres atau inventaris.

## Yang berubah dari v3

- **Dunia kontinu:** 17 wilayah, 61.720 px, terhubung dengan promenade terbuka.
  Pemain, peti, tali, puzzle, dan gerbang berada dalam satu Pymunk space.
  Melewati batas wilayah tidak memuat ulang ruang atau memindahkan pemain.
- **Empat lapisan, nomor depan ke belakang:** **1** foreground opak,
  **2** gameplay/interaksi, **3** hanya objek kecil (meja, kursi, pot, pohon kecil,
  batas 120 px), **4** rumah besar, bukit dan hutan jauh. Kamera masing-masing
  bergerak 1,12× / 1× / 0,82× / 0,12×. Objek ditambatkan ke posisi dunia;
  tidak ada cutout di sekitar pemain atau dissolve saat berganti wilayah.
- **Warna dan cahaya:** langit hangat, laut, viaduk, jendela, tanaman, partikel;
  desaturasi dan bayangan biru-ungu bertambah saat cahaya menipis.
  Saat charge nol, seluruh dunia hitam—hanya UI bantuan yang tetap terbaca.
- **Gerak:** enam set animasi delapan frame: idle, walk, run, jump, glide, focus.
- **Tanpa NPC:** stasiun sumbu tanpa penjaga memberi satu bara, napas baru,
  dan akses glide. Suara batin tetap ditandai `NUR · DALAM HATI`.
- **Loop opsional:** naik ke lookout, ambil pita, bawa ke stasiun berikutnya
  untuk sedikit cahaya tambahan. Glide dibatasi stamina.
- **Mesin mematikan:** 16 rintangan di rute utama, bergiliran presser bertombol,
  duri, semburan uap, balok jatuh berkawat, dan pendulum. Ada tanda bahaya,
  peringatan dan jendela untuk menghindar; lentera tidak membuat besi aman.
- **Monster bertambah:** delapan bentuk berbeda, maksimum delapan calon per
  wilayah. Terbuka bertahap pada 10 / 45 / 90 / 150 / 210 / 285 / 360 / 450 detik
  atau ketika charge melewati ambang masing-masing. Mengisi cahaya tidak
  menghapus variasi yang sudah terbuka. Serangan didahului peringatan 1,2 detik.
- **Audio:** musik original, jump berpitch naik, landing lembut, dan lapisan
  stereo angin/dissonansi/napas sintetis yang berubah mengikuti cahaya.
- **Puzzles dipertahankan:** apparition/absence, parallax, witness, fold; 72
  milestone. Gerbang yang telah dibuka tetap terbuka untuk perjalanan balik.
- **Checkpoint v4:** posisi global, puzzle, persepsi, peti yang dipindah, perawatan,
  pita, stamina, letak lentera, dan progres akhir disimpan.

### Aturan perlindungan lentera

**Monster tidak menyerang atau melukai NUR selama lentera dibawa, termasuk saat
charge nol.** Risiko serangan muncul setelah lentera diletakkan dan NUR keluar
dari jangkauan cahayanya. Presser, duri, uap, balok, pendulum, gergaji dan jatuh
tetap berbahaya. Pause dan jurnal menghentikan drain. Setiap stasiun memberi
kindling sekali; blackout memiliki jalan pemulihan tanpa menghapus puzzle.

## Konten & sistem hasil gabungan (O1–O3 + F1–F4)

Task dengan kontrak Unity dari `TASK_SPLIT_SPEC.md` diadaptasi ke checkout Python
ini; tidak ada proyek Unity tiruan di dalam repo.

- [Data konten](assets/content/README.md): 33 prefab platform, 32 prefab obstacle, dan
  26 spesifikasi puzzle sebagai JSON netral.
- [Status F1–F4](docs/PROJECT-STATUS.md): AI monster dan flee (`src/nur_game/monsters.py`,
  `src/nur_game/encounters.py`), spawn manager (`src/nur_game/spawn_manager/`),
  halusinasi/sanity (`src/nur_game/sanity/`, `src/nur_game/hallucinations/`), serta
  framework puzzle (`src/nur_game/puzzles/`, 22 komponen yang memetakan katalog puzzle).
  Paket F2–F4 memisahkan berkas per tanggung jawab; impor publik tetap
  `from nur_game.<nama> import ...`.
- [Penjelasan proyek](docs/01-overview.md), dengan arsitektur dan bukti verifikasi
  tetap berada di `docs/`.

```bash
# Regenerate data konten dari tabel sumber.
.venv-nur/bin/python src/scripts/generate_content.py

# Validasi O1-O3, termasuk kecocokan komponen dengan F4.
.venv-nur/bin/python src/scripts/validate_content.py
```

## Lihat dan verifikasi

- [Preview input nyata](docs/verification/captures/preview.png)
- [Arsitektur dan batas implementasi](docs/03-architecture.md)
- [Hasil, metode, dan bukti verifikasi](docs/07-testing.md)
- [Kredit aset/audio](assets/nur/CREDITS.md)

```bash
# Tes controller v4, termasuk kampanye lengkap berbasis input.
.venv-nur/bin/python -m pytest -q

# Dua rute kampanye tanpa menulis save pemain.
PYTHONPATH=src .venv-nur/bin/python src/scripts/playtest_continuum.py --output docs/verification/campaign-sprint.json
PYTHONPATH=src .venv-nur/bin/python src/scripts/playtest_continuum.py --walk --output docs/verification/campaign-walk.json

# Capture berdasarkan input, bukan posisi/charge yang diatur untuk screenshot.
PYTHONPATH=src .venv-nur/bin/python src/scripts/capture_v4.py

# Smoke test launcher.
.venv-nur/bin/python src/play_nur.py --headless --frames 120 --no-save --mute --report docs/verification/smoke.json
```

## Batas kualitas

Spiritfarer digunakan sebagai **arah referensi** untuk kehangatan, gerak, warna,
dan kedalaman—bukan sebagai sumber karakter, aset, atau musik. Art masih vector
storybook prosedural, bukan hand-painted animation berkelas studio. Efek cahaya
adalah compositing/array CPU dengan Pygame, **bukan shader GPU**. Tidak ada NPC,
sistem hubungan, atau voice acting. Semua kode/aset game ECHO di v4 dihapus;
fisika yang dibutuhkan NUR sekarang berada di `src/nur_game/engine/`.

Panjang kampanye diuji oleh pilot yang mengetahui solusi, menggunakan input
biasa dan menunggu mesin ketika perlu. Bukti ini tidak menggantikan playtest manusia untuk keterbacaan,
aksesibilitas, pacing, daya tarik, atau penilaian suara melalui headphone.
Ini bukan simulasi medis, dan rekonsiliasi di akhir bukan penyembuhan ajaib.

`src/nur_game/baseline_game.py` dan `tests/nur/` menyimpan controller/kontrak room-based
sebelumnya untuk regresi; launcher hanya memakai controller kontinu v4.
Folder `v3` tidak diubah oleh pengembangan ini.
