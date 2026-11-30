# Analisis Perbaikan Proyek Noor-Grafkom

## 1. Diagnosa Masalah vs RTM

Berdasarkan RTM, proyek dinilai dari **Penerapan Konsep Grafika (25%)** dan **Desain Sistem & Antarmuka (20%)**. Masalah yang dihadapi menunjukkan adanya *gap* pada dua aspek tersebut:

1. **Source Code Cairo (Masalah Penerapan/Penyampaian):** Kode yang tidak terbaca melanggar kriteria "Kemampuan Menjelaskan Ide". Agent/Dosen melihat kode bukan hanya sebagai implementasi, tapi sebagai **dokumentasi konsep**.
2. **UI (Masalah Desain):** Terkesan "AI-Slop" karena kurangnya konsistensi desain sistem (desain yang dibuat terpisah-pisah, bukan menggunakan *design system*).
3. **Gameplay (Masalah Kelayakan Teknis & Inovasi):** Kurang *polished* menandakan sistem *input/output* tidak responsif, kurangnya *feedback* visual pada interaksi, dan alur yang statis.

---

## 2. Rencana Perbaikan (Technical Debt Specification)

### Task 1: Refactoring Cairo Renderer (Aspek: Kejelasan Konsep)
* **Tujuan:** Kode harus menjadi dokumentasi grafika yang bisa dijelaskan.
* **Aksi:**
    * Ganti penamaan variabel `a`, `b`, `c` menjadi nama deskriptif (misal: `stroke_width`, `color_primary`, `path_radius`).
    * Implementasikan *Docstring* pada setiap fungsi render: jelaskan konsep grafika yang digunakan (misal: "Menggunakan *Cubic Bezier Curves* untuk membentuk pulau").
    * Kelompokkan fungsi render ke dalam kelas/modul berbasis *conceptual primitive* (misal: `CairoShapeUtils`, `EnvironmentRenderer`).

### Task 2: UI Overhaul (Aspek: Desain Sistem)
* **Tujuan:** Antarmuka yang konsisten dan profesional.
* **Aksi:**
    * **Design System:** Definisikan satu file `styles.py` berisi konstanta: `FONT_TITLE`, `FONT_BODY`, `COLOR_PALETTE`, `UI_PADDING`.
    * **Komponen:** Buat *base class* untuk UI (tombol, panel, teks) agar tidak membuat tombol satu per satu dari nol.
    * **Visual:** Hindari *placeholder* kasar. Gunakan *font* open-source yang sesuai tema (seperti *Cormorant Garamond* yang disarankan GDD).

### Task 3: Gameplay Polishing (Aspek: Kelayakan & Interaksi)
* **Tujuan:** Membuat game terasa hidup dan responsif.
* **Aksi:**
    * **Feedback Visual:** Implementasikan *Juice*: efek partikel sederhana saat pemain melompat, cahaya yang berdenyut (*pulse*) saat interaksi, atau *screen shake* ringan saat tertangkap.
    * **State Machine:** Pastikan transisi antar *game state* (menu → game → pause) memiliki *fade-in/fade-out* (bukan *hard cut*) agar tidak terasa statis.
    * **Responsivitas:** Pastikan *input handling* tidak *blocking*.
