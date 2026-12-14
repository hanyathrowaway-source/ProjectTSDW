# Proyek Akhir Data Wrangling: Spotify Songs

Proyek akhir untuk mata kuliah **Teknik Sampling dan Data Wrangling**, S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS).
Dataset: **Spotify Genre Data** (`spotify_songs.csv`).

> **Status: versi final.** Seluruh tugas (A-F) telah selesai: pemahaman data, penilaian kualitas, pembersihan, transformasi, integrasi, validasi, analisis eksploratif, laporan akhir, dan notebook Kaggle. Bagian yang masih perlu diisi oleh kelompok ditandai *isi* (nama, kontribusi, serta tautan Kaggle).

## Tujuan

1. Mendeskripsikan struktur file lagu Spotify dan mendokumentasikannya (kamus data).
2. Menemukan dan mengukur masalah kualitas data serta memisahkan kesalahan nyata dari nilai yang valid namun tidak biasa.
3. Membangun *pipeline* pembersihan dan transformasi yang *reproducible* serta membandingkan alternatif pilihan prapemrosesan.
4. Memvalidasi hasil secara otomatis dan menyiapkan tabel yang siap dianalisis.

Pertanyaan analitis (dijawab di `notebooks/04_validation_eda.ipynb`): (1) bagaimana perbedaan profil audio antar-genre, (2) fitur audio mana yang berhubungan dengan popularitas, (3) bagaimana perubahan *loudness*, durasi, dan tempo di setiap dekade rilis.

## Dataset

| Item | Nilai |
|---|---|
| Sumber | TidyTuesday 2020-01-21, dikumpulkan dari Spotify API menggunakan paket R `spotifyr`. Disediakan melalui repositori dataset mata kuliah. |
| File | `data/raw/spotify_songs.csv` (dipertahankan tanpa perubahan) |
| Ukuran | 32.833 baris x 23 kolom, 1 file |
| Unit observasi | Satu lagu pada satu playlist (28.356 lagu unik, 471 playlist, 22.545 album) |
| Genre | 6 genre playlist, 24 subgenre, tanggal rilis dari 1957 hingga 2020 |

## Metodologi

| Tahap | Yang Dilakukan | Lokasi |
|---|---|---|
| Pemahaman data | *profiling*, pengidentifikasi, kamus data, tiga pertanyaan, diagram alur kerja | `notebooks/01_data_understanding.ipynb` |
| Penilaian kualitas | 7 kategori diperiksa, 17 item di *issue log*, indikator kualitas | `notebooks/02_quality_assessment.ipynb`, `reports/quality_issue_log.csv` |
| Pembersihan | spasi, 6 baris tidak layak dihapus, ejaan artis, penguraian tanggal, penanda konflik label | `src/cleaning.py` |
| Data hilang | eksperimen terkontrol: *mean*, median genre, regresi, KNN pada `loudness` yang disembunyikan | notebook 03, `reports/missing_data_comparison.csv` |
| Transformasi | fitur tanggal, variabel turunan, *z-score*, genre tingkat lagu, agregasi | `src/transformation.py` |
| Integrasi | tabel `tracks` dan `track_playlist` digabungkan kembali dan diperiksa | `src/transformation.py` |
| Sensitivitas | tiga cara menangani lagu berulang dibandingkan pada popularitas genre | `reports/sensitivity_genre_popularity.csv` |
| Validasi | 8 pemeriksaan PASS/FAIL, indikator kualitas sebelum/sesudah | `src/validation.py`, `reports/validation_results.csv`, `reports/quality_comparison.csv` |
| EDA | 5 grafik, 3 tabel ringkasan, 3 temuan, sensitivitas hasil terhadap prapemrosesan | `notebooks/04_validation_eda.ipynb`, `src/eda.py`, `reports/eda_*.csv` |
| Publikasi | notebook Kaggle mandiri (*self-contained*) dan laporan akhir | `notebooks/05_kaggle_publication.ipynb`, `reports/final_report.md` |

## Temuan Utama

- File ini adalah tabel entri playlist, bukan tabel lagu: 13,6% baris mengulang `track_id`, dan genre melekat pada playlist sehingga sekitar 6% lagu berada di lebih dari satu genre.
- Kesalahan nyata sedikit: 5 baris tanpa judul atau artis, 1 baris dengan nilai audio *placeholder* serba nol, 7 nama artis dengan variasi ejaan, spasi ganda pada 1.257 nama playlist, dan kolom tanggal bertipe teks dengan tiga format.
- Uji imputasi *loudness*: regresi menghasilkan galat terendah (RMSE sekitar 2,07 dB) dibandingkan sekitar 3,0 dB untuk pengisian *mean* atau median genre.
- Menghitung baris playlist alih-alih lagu unik menaikkan rata-rata popularitas per genre sekitar 2-4 poin (lagu populer muncul di lebih banyak playlist), tetapi peringkat genre tidak berubah.
- Setelah pembersihan, seluruh 8 pemeriksaan validasi menghasilkan status PASS.
- **Genre** memiliki profil audio yang dapat dikenali namun saling tumpang tindih: *danceability* dan *speechiness* paling berbeda (*eta-squared* sekitar 0,2), *tempo* hampir tidak berbeda, dan setidaknya 79% varians setiap fitur berada di dalam genre.
- **Popularitas** hanya berhubungan lemah dengan fitur audio (seluruh korelasi Spearman berada di rentang +/-0,17; *instrumentalness* -0,17, *acousticness* +0,12, durasi -0,12, *energy* -0,11). Tanda dan peringkat stabil di bawah lima varian prapemrosesan; besarannya bergeser hingga 0,04.
- **Waktu:** median *loudness* naik sekitar 3,4 dB dari 1960-an-80-an ke 2010-an dan median durasi turun dari 4,4 menjadi 3,5 menit antara 1990-an dan 2010-an; tempo tidak menunjukkan tren.

## Struktur Repositori

```text
data/raw/          csv asli (tidak diubah)
data/interim/      file hasil pembersihan tingkat baris
data/processed/    tracks.csv, track_playlist.csv, spotify_processed.csv
notebooks/         01 pemahaman data, 02 penilaian kualitas, 03 pembersihan & transformasi,
                   04 validasi & EDA, 05 publikasi Kaggle (mandiri)
src/               cleaning.py, transformation.py, validation.py, quality.py, eda.py, pipeline.py
reports/           data_dictionary, quality_issue_log, quality_comparison, validation_results,
                   final_report.md, presentation_slides.pdf, eda_*.csv dan tabel lainnya
figures/           grafik yang digunakan di notebook dan slide
```

## Reproduksibilitas

Diuji pada Python 3.12, pandas 3.0, scikit-learn 1.9. Dari direktori utama repositori:

```bash
pip install -r requirements.txt
python -m src.pipeline          # csv mentah -> tabel olahan + laporan (semua relative path)
jupyter notebook notebooks/     # jalankan notebook 01-04 berurutan (05 versi Kaggle)
# atau jalankan seluruh notebook secara headless:
jupyter nbconvert --to notebook --execute --inplace notebooks/0[1-5]*.ipynb
```

*Pipeline* hanya membaca `data/raw/spotify_songs.csv` dan menulis ulang seluruh keluaran di `data/interim/`, `data/processed/`, dan `reports/`.

## Kontribusi Anggota

| Anggota | NRP | Kontribusi |
|---|---|---|
| George Eldzen Edison | 5052241024 | *isi* |
| *Nama Anggota 2* | *NRP* | *isi* |

Kontribusi masing-masing anggota juga terlihat pada riwayat *commit* GitHub.

## Notebook Kaggle

Tautan: *isi setelah publikasi* (notebook berada di `notebooks/05_kaggle_publication.ipynb`; tambahkan `spotify_songs.csv` sebagai input Kaggle).

Repositori GitHub: https://github.com/hanyathrowaway-source/ProjectTSDW

## Penggunaan Alat AI

Asisten AI (Claude) digunakan untuk membantu menyusun sebagian kode, notebook, dan dokumentasi. Kelompok bertanggung jawab penuh untuk meninjau, menjalankan, dan memverifikasi seluruh materi yang dikumpulkan.

## Sumber Data dan Lisensi

Data berasal dari repositori TidyTuesday (rfordatascience/tidytuesday, 2020-01-21), yang awalnya dikumpulkan menggunakan paket `spotifyr` oleh Charlie Thompson, Josiah Parry, Donal Phipps, dan Tom Wolff. Silakan periksa repositori asli untuk ketentuan penggunaan.
