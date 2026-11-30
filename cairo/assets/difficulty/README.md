# Ilustrasi otak untuk layar kesulitan

| Kartu gim | Ilustrasi asli Pycairo |
|---|---|
| Mudah | [`normal_brain.png`](normal_brain.png): otak tanpa Alzheimer. |
| Sedang | [`moderate_alzheimer_brain.png`](moderate_alzheimer_brain.png): Alzheimer sedang. |
| Sulit | [`severe_alzheimer_brain.png`](severe_alzheimer_brain.png): Alzheimer berat. |

Alzheimer dapat menyebabkan penyusutan jaringan yang makin luas, terutama pada tahap lanjut.[1][2] Ilustrasi menampilkan penyusutan dan pembesaran ventrikel, yaitu ruang berisi cairan di dalam otak.[3]

Ketiganya memakai potongan koronal rekaan dari sudut yang sama. Ukuran tidak berskala klinis, tidak berdasarkan pemindaian pasien, dan tidak dapat menentukan stadium seseorang. Stadium klinis bisa tumpang tindih.[4] Gambar tidak mengubah aturan kesulitan.

Pycairo menggambar kurva Bézier, transformasi, gradien, dan potongan transparan dari materi WEEK 1–7. Render ulang dari folder `Noor-Grafkom`:

```powershell
.\.venv\Scripts\python.exe cairo/src/difficulty_brains.py
```

Gunakan `--output-dir` untuk render uji di folder lain. Kode gambar ada di [`cairo/src/difficulty_brains.py`](../../src/difficulty_brains.py).

## Sources

[1] https://www.nia.nih.gov/health/alzheimers-causes-and-risk-factors/what-happens-brain-alzheimers-disease — NIA: What Happens to the Brain in Alzheimer's Disease?
    > "In Alzheimer’s, as neurons are injured and stop working properly throughout the brain, connections among networks of neurons may break down, and many brain regions begin to shrink."
[2] https://www.alz.org/alzheimers-dementia/what-is-alzheimers/brain-tour-part-2 — Alzheimer's Association: Inside the Brain
    > "The brain shrinks dramatically due to widespread cell death."
[3] https://www.alz.org/asian/about/brain/09.asp — Alzheimer's Association: More Brain Changes
    > "Ventricles (fluid-filled spaces within the brain) grow larger."
[4] https://www.alz.org/alzheimers-dementia/stages — Alzheimer's Association: Stages of Alzheimer's
    > "Be aware that it may be difficult to place a person with Alzheimer's in a specific stage as stages may overlap."
