# Debug Mode untuk Noor

## Tujuan

Pengembang dapat menguji puzzle kampanye tanpa menempuh ulang rute. Fitur ini khusus sesi pengujian lokal; save kampanye tidak boleh ditulis dan alur pemain biasa tidak berubah.

## Pendekatan

Pertahankan `--room` untuk memilih wilayah saat peluncuran. Debug Mode menambahkan navigasi saat bermain karena opsi peluncuran tidak bisa memindahkan pemain di tengah sesi. Gunakan panel dengan `PageUp` dan `PageDown`, bukan tombol angka: seluruh 13 waypoint bisa dijangkau tanpa memakai tombol angka yang tersedia untuk puzzle. Koordinat diambil dari data kampanye aktif supaya ikut bergeser jika wilayah berubah.

## Perilaku

- `python main.py --debug` mengizinkan overlay dan mencegah seluruh penulisan save sepanjang sesi. Tanpa `--debug`, hotkey debug tidak aktif. `--continue` tetap boleh membaca save.
- Saat bermain, `F1` membuka atau menutup panel. `PageUp` dan `PageDown` memilih tujuan secara melingkar, `Enter` memindahkan pemain, dan `Esc` menutup panel. Dunia berhenti selama panel terbuka. Setelah teleport berhasil, panel menutup agar puzzle bisa langsung dicoba.
- Daftar berisi ID, nama, dan koordinat dunia untuk awal setiap puzzle kampanye yang aktif, termasuk pelat beban Dapur. Katalog puzzle yang tidak ditempatkan di dunia tidak ikut didaftarkan.
- Teleport mempertahankan Pymunk space yang sama. Periksa ruang bebas dan pijakan aman di sekitar waypoint. Jika tidak ada, tampilkan penolakan, biarkan panel terbuka, dan jangan pindahkan pemain. Jika ada, lepas pegangan tali atau peti, kosongkan momentum dan kontak lama, lalu sinkronkan wilayah, puzzle aktif, dan kamera.
- `Game.on_teleport_to_puzzle(waypoint)` berjalan setelah kedatangan berhasil agar pengembang dapat menyiapkan prasyarat. Implementasi baku tidak mengubah inventaris, progres puzzle, atau gerbang.

## Arah visual dan batas

Design Read: panel pengujian untuk pengembang Noor, dengan bahasa visual atlas batu tulis, ENERGY 1 / RHYTHM 1 / MOTION 1.

Panel statis memakai sudut terpotong dan huruf atlas yang sudah ada agar terbaca sebagai bagian dari gim. Aksen amber hanya menunjukkan tujuan terpilih. Nama dan urutan tujuan dapat dibaca tanpa mengandalkan warna. Tidak perlu aset, tema, atau kontrol mouse baru.

Tidak termasuk membuat puzzle baru, memindahkan save, atau mengubah sistem fisika normal di luar teleport debug.
