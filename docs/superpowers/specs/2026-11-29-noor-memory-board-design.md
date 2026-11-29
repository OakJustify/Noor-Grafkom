# Papan Ingatan Noor

Integrasikan puzzle 2×2 yang sudah disetujui ke gim Pygame Noor-Grafkom. Arahan pengguna terbaru mengganti HTML mandiri dengan papan di wilayah awal Rumah, sesuai kontrak `tests/v4/test_memory_board.py`.

- Temukan papan di jalur lantai Rumah dan tekan E untuk membukanya. Papan opsional, tanpa mengubah gerbang, inventaris, atau format save. Waktu dunia dan lentera berhenti selama papan dibuka.
- Setiap permainan mengundi 2 atau 3 ronde. Pada setiap ronde, keempat kotak menyala bergantian dalam urutan teracak sebelum menerima input. Perulangan ronde dimulai dengan urutan baru setelah jawaban benar. Kesalahan memungkinkan pemutaran ulang urutan yang sama.
- Klik atau tekan 1 sampai 4 untuk menjawab; navigasi menu bawaan dan Esc juga berlaku. Setelah ronde terakhir, catat Papan Ingatan di atlas; tutup papan untuk kembali ke posisi semula. Papan dapat dimainkan lagi.
- Design Read: puzzle pengamatan untuk pemain Noor, dalam panel atlas batu tulis, ENERGY 1 / RHYTHM 1 / MOTION 1. Gunakan tipografi dan panel atlas yang ada. Amber dan bingkai dalam menandai kotak yang menyala; tanpa aset baru atau animasi selain petunjuk permainan.

Pendekatan: satu state modal pada controller dan model urutan tanpa Pygame. Gunakan jalur hit test dan letterbox yang sudah dipakai atlas, alih-alih membuka halaman HTML atau membuat input paralel. Koordinat marker tetap di world space.
