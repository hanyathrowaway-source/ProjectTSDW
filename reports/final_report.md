# Laporan Akhir: Proyek Data Wrangling Spotify Songs

**Mata Kuliah:** Teknik Sampling dan Data Wrangling
**Dataset:** Spotify Genre Data (`spotify_songs.csv`)
**Kelompok:** George Eldzen Edison (5052241024) dan Mochammad Haikal Syahridzo Prayogo (5052251034)

## 1. Ringkasan

File lagu Spotify sekilas tampak seperti tabel bersih berisi 32.833 lagu (*tracks*), tetapi sebenarnya merupakan tabel *entri playlist*: 13,6% baris mengulang lagu yang sudah ada di dalam data. Proyek ini mendokumentasikan kualitas file tersebut, membersihkan dan merestrukturisasinya menjadi dua tabel yang saling berelasi, memvalidasi hasilnya dengan delapan pemeriksaan otomatis PASS/FAIL, serta menggunakannya untuk menjawab tiga pertanyaan analitis mengenai genre, popularitas, dan perubahan dari waktu ke waktu.

Hasil utama:

* Kesalahan data yang sebenarnya tergolong sedikit (6 baris dihapus, 7 ejaan nama artis diperbaiki, spasi ganda pada 1.257 nama playlist dirapikan, dan satu kolom tanggal bertipe teks dikonversi). Masalah struktural utamanya adalah bahwa genre dan playlist melekat satu sama lain, bukan melekat pada lagunya.

* Setiap genre memiliki profil audio yang dapat dikenali tetapi saling tumpang tindih; fitur audio hanya menjelaskan sangat sedikit variasi popularitas; lagu-lagu menjadi semakin keras (*louder*) dan (sejak tahun 1990-an) semakin pendek durasinya.

* Pemilihan unit analisis (baris entri playlist vs lagu unik) mengubah *besaran* hasil (2 hingga 4 poin pada rata-rata popularitas, hingga sekitar 0,04 pada korelasi), tetapi tidak mengubah arah maupun peringkatnya.

## 2. Data (Tugas A)

| Item | Nilai | 
| ----- | ----- | 
| Sumber | TidyTuesday 2020-01-21, dikumpulkan dari Spotify API menggunakan `spotifyr`; disediakan melalui repositori mata kuliah | 
| File | 1 (`data/raw/spotify_songs.csv`, dipertahankan tanpa perubahan) | 
| Ukuran | 32.833 baris x 23 kolom | 
| Unit observasi | Satu lagu pada satu playlist | 
| Pengidentifikasi (*Identifiers*) | `track_id`, `playlist_id`, `track_album_id` | 
| Isi | 28.356 lagu unik, 471 playlist, 22.545 album, 6 genre, 24 subgenre, tanggal rilis 1957 hingga 2020 | 

Kamus data (*data dictionary*, 43 entri) tersedia di `reports/data_dictionary.csv`. Diagram alur kerja (*workflow diagram*) tersedia di `figures/workflow_diagram.png`. Pertanyaan analitis:

1. Bagaimana perbedaan profil audio antar-genre dibandingkan dengan variasi di dalam masing-masing genre?

2. Fitur audio mana yang berhubungan dengan popularitas, dan apakah hubungan ini stabil di berbagai genre serta pilihan prapemrosesan (*preprocessing*)?

3. Bagaimana perubahan tingkat kenyaringan (*loudness*), durasi, dan tempo di setiap dekade rilis?

## 3. Penilaian Kualitas Data (Tugas B)

Tujuh kategori diperiksa dan 17 temuan dicatat dalam `reports/quality_issue_log.csv` (bukti, klasifikasi, usulan penanganan, keputusan akhir). Ringkasan hasil utama:

| Kategori | Temuan | Klasifikasi | Keputusan | 
| ----- | ----- | ----- | ----- | 
| Nilai hilang (*Missing values*) | 5 baris tanpa judul, artis, dan album (0,015%); tidak ada sel kosong lainnya | Kesalahan nyata (*Genuine error*) | Dihapus | 
| Duplikat | 0 duplikat persis; 4.477 baris (13,6%) mengulang `track_id` | Valid namun redundan | Dipisah menjadi `tracks` dan `track_playlist` | 
| Potensi duplikat | 631 lagu dengan ID berbeda tetapi judul, artis, dan nilai audio sama | Valid namun berpotensi redundan | Dipertahankan dan ditandai (*flagged*); diuji dalam analisis sensitivitas | 
| Nilai tidak valid | 1 baris dengan nilai audio serba nol (*placeholder*) | Kesalahan nyata | Dihapus | 
| Nilai tidak biasa | 6 lagu dengan *loudness* di atas 0 dB, 25 lagu berdurasi di bawah 60 detik, popularitas 0 pada 8,2% baris | Valid namun tidak biasa | Dipertahankan dan ditandai | 
| Tipe data | Tanggal rilis tersimpan sebagai teks dalam tiga format | Kesalahan nyata | Diurai (*parsed*), tingkat presisi dipertahankan | 
| Kategori tidak konsisten | 7 nama artis dengan variasi ejaan; 1.257 nama playlist dengan spasi berulang | Kesalahan nyata | Distandardisasi | 
| Pencilan (*Outliers*) | Aturan IQR menandai 11.781 lagu pada setidaknya satu kolom numerik | Valid namun tidak biasa | Dipertahankan, ditandai dengan `iqr_outlier_count` | 
| Struktur | Genre melekat pada playlist; 1.687 lagu berada di lebih dari satu genre; 5 playlist memiliki label beberapa genre | Struktural | `primary_genre`, `n_genres`, penanda konflik (*conflict flag*) | 

Lima indikator kualitas dihitung pada data mentah dan data hasil olahan (kelengkapan, validitas, kesesuaian tipe, konsistensi, keunikan); lihat bagian 6.

## 4. Pembersihan dan Transformasi Data (Tugas C)

**C1 - Penanganan data hilang.** File ini tidak memiliki nilai hilang yang relevan, sehingga dilakukan eksperimen terkontrol pada salinan data: 10% dan 20% nilai `loudness` disembunyikan secara acak (10 kali pengulangan) dan diisi menggunakan empat metode.

| Metode (20% disembunyikan) | RMSE (dB) | MAE (dB) | Rasio SD | Keterangan | 
| ----- | ----- | ----- | ----- | ----- | 
| Regresi pada fitur audio dan genre | 2,07 | 1,54 | 0,95 | **Dipilih**: galat terendah | 
| KNN (k = 5) | 2,18 | 1,62 | 0,95 | Terbaik kedua (selisih tipis) | 
| Median genre | 2,96 | 2,14 | 0,91 | Mengabaikan fitur lainnya | 
| Rata-rata keseluruhan (*Overall mean*) | 3,04 | 2,30 | 0,89 | Terburuk, paling menyusutkan varians | 

Regresi mengasumsikan hubungan yang kurang lebih linear antara *loudness* dan fitur lainnya serta nilai yang hilang secara acak (*missing at random*); keduanya masuk akal di sini (*loudness* berkorelasi kuat dengan *energy*). Tidak ada nilai pada data asli yang diimputasi.

**C2 - Pembersihan.** Spasi dinormalisasi; 5 baris tanpa identitas dan 1 baris gagal analisis dihapus (6 baris, 0,018%); ejaan artis diseragamkan; tanggal rilis diurai; konflik label ditandai. Rincian tersedia di `reports/cleaning_log.csv`.

**C3 - Transformasi (lebih dari empat).** Transformasi tanggal/waktu (tahun, dekade), konstruksi fitur (`duration_min`, `tempo_band`, `popularity_tier`, label *key* dan *mode*, penanda/*flags*), penskalaan (*z-score*), pengelompokan dan agregasi (genre utama, jumlah playlist, ringkasan genre), serta penandaan/pembagian subset (pencilan, *near-duplicates*).

**C4 - Integrasi.** Karena hanya ada satu tabel sumber, dua tabel berelasi diturunkan: `tracks` (28.351 baris, satu baris per `track_id`) dan `track_playlist` (32.827 baris, satu baris per pasangan lagu-playlist-label). Keduanya digabungkan kembali dengan *many-to-one join* yang diperiksa agar tidak mengubah jumlah baris (`spotify_processed.csv`).

**C5 - Analisis sensitivitas.** Rata-rata popularitas per genre dihitung dengan tiga cara: seluruh baris playlist, lagu unik, dan lagu unik tanpa *near-duplicates*. Peringkat genre identik, tetapi menghitung baris playlist menaikkan nilai rata-rata sekitar 2 hingga 4 poin. Notebook 04 mengulangi uji ini untuk korelasi popularitas dengan lima varian (bagian 7).

## 5. Validasi Data (Tugas D)

| Pemeriksaan | Hasil | 
| ----- | ----- | 
| V1 kolom wajib tersedia | PASS | 
| V2 tipe data sudah benar | PASS | 
| V3 nilai memenuhi batasan domain | PASS | 
| V4 pengidentifikasi unik di tempat yang diwajibkan | PASS | 
| V5 kolom identitas lengkap | PASS | 
| V6 variabel turunan konsisten secara internal | PASS | 
| V7 penggabungan (*merge*) menjaga struktur yang diharapkan | PASS | 
| V8 subgenre memetakan ke satu genre | PASS | 

## 6. Perbandingan Sebelum dan Sesudah

| Indikator | Sebelum | Sesudah | 
| ----- | ----- | ----- | 
| Kelengkapan kolom identitas (%) | 99,985 | 100 | 
| Validitas: baris yang lolos semua aturan domain (%) | 99,997 | 100 | 
| Kesesuaian tipe: tanggal rilis bertipe datetime (%) | 0 | 100 | 
| Konsistensi: spasi bersih dan ejaan artis tunggal (%) | 96,028 | 100 | 
| Keunikan: proporsi `track_id` unik pada tabel lagu (%) | 86,364 | 100 | 

Indikator-indikator ini mengukur hal-hal yang dapat diperbaiki oleh *pipeline*; indikator tersebut tidak membuktikan bahwa pengukuran audio dari Spotify sendiri sepenuhnya akurat.

## 7. Analisis Eksploratif Data (Tugas E)

Gambar tersimpan di `figures/` dan kode di `notebooks/04_validation_eda.ipynb`. Unit analisisnya adalah satu baris per lagu (28.351 lagu); genre yang digunakan adalah genre playlist yang paling sering muncul untuk lagu tersebut.

### Q1. Genre

*Danceability* dan *speechiness* menunjukkan perbedaan terbesar antar-genre (*eta-squared* 0,19 dan 0,21), *energy* lebih kecil (0,14), dan *tempo* hampir tidak berbeda (0,02).

| Genre | Danceability | Energy | Valence | Acousticness | 
| ----- | ----- | ----- | ----- | ----- | 
| edm | 0,657 | 0,803 | 0,402 | 0,082 | 
| latin | 0,712 | 0,708 | 0,606 | 0,214 | 
| pop | 0,635 | 0,698 | 0,503 | 0,174 | 
| r&b | 0,671 | 0,588 | 0,539 | 0,263 | 
| rap | 0,714 | 0,649 | 0,503 | 0,197 | 
| rock | 0,517 | 0,734 | 0,532 | 0,146 | 

**Temuan 1.** Genre memiliki profil yang dapat dikenali (rap dan latin paling *danceable*, EDM paling berenergi, rock paling rendah *danceability*-nya, r&b paling rendah energinya), tetapi setidaknya 79% varians setiap fitur berada di dalam genre, sehingga genre hanya menjadi petunjuk, bukan pengklasifikasi yang tegas. Menghapus 6% lagu multi-genre hanya mengubah rata-rata genre paling banyak sebesar 0,007.

### Q2. Popularitas

Korelasi Spearman dengan popularitas (lagu unik): *instrumentalness* -0,17, *acousticness* +0,12, durasi -0,12, *energy* -0,11, *danceability* +0,05, *loudness* +0,05, *valence* +0,03, *liveness* -0,03, *tempo* -0,01, *speechiness* 0,00.

**Temuan 2.** Fitur audio hanya menjelaskan sangat sedikit dari popularitas, dan arahnya berbeda antar-genre (misalnya *loudness* +0,19 di latin tetapi -0,04 di rap; *valence* +0,11 di EDM tetapi -0,13 di r&b). Di bawah lima varian prapemrosesan (seluruh baris playlist; tanpa lagu multi-pencilan; tanpa popularitas 0; tanpa *near-duplicates*), tanda korelasi dan empat fitur terkuat tidak berubah, serta besarannya bergeser paling banyak 0,04.

### Q3. Dekade

| Dekade | Jumlah Lagu | Median Loudness (dB) | Median Durasi (menit) | Median Tempo (BPM) | 
| ----- | ----- | ----- | ----- | ----- | 
| 1960-an | 132 | \-9,45 | 3,16 | 119,2 | 
| 1970-an | 783 | \-9,34 | 4,04 | 122,9 | 
| 1980-an | 1.089 | \-9,25 | 4,32 | 119,2 | 
| 1990-an | 2.081 | \-8,21 | 4,36 | 107,6 | 
| 2000-an | 3.807 | \-6,24 | 3,99 | 116,0 | 
| 2010-an | 19.830 | \-5,88 | 3,46 | 123,9 | 
| 2020-an (hanya Jan 2020) | 626 | \-6,41 | 3,15 | 122,0 | 

Dekade 1950-an (3 lagu) tidak diinterpretasikan.

**Temuan 3.** Median *loudness* meningkat sekitar 3,4 dB dari tahun 1960-an–80-an ke 2010-an, dengan lonjakan terbesar terjadi dari 1990-an ke 2000-an; median durasi turun dari 4,4 menjadi 3,5 menit antara tahun 1990-an dan 2010-an; tempo tidak menunjukkan tren yang jelas. Median per dekade hampir tidak berubah ketika hanya tanggal rilis lengkap yang digunakan atau ketika lagu yang ditandai sebagai pencilan dihapus.

### Dampak Prapemrosesan terhadap Hasil

| Keputusan | Dampak | 
| ----- | ----- | 
| Baris playlist vs lagu unik | Rata-rata popularitas per genre 2 hingga 4 poin lebih tinggi jika memakai baris playlist; korelasi hingga sekitar 0,03 lebih besar; peringkat dan tanda tetap sama | 
| Mempertahankan vs menghapus popularitas 0 | Korelasi durasi dan energi dengan popularitas menyusut sekitar sepertiga (lagu dengan popularitas nol rata-rata lebih panjang dan lebih berenergi) | 
| Mempertahankan vs menghapus lagu bertanda pencilan | Hampir tidak ada perubahan | 
| Lagu multi-genre disertakan atau tidak | Rata-rata genre berubah paling banyak 0,007 | 
| Hanya tanggal rilis lengkap (*exact*) | Median per dekade berubah paling banyak beberapa persepuluh dB | 

### Keterbatasan dan Potensi Bias Prapemrosesan

* Lagu-lagu berasal dari playlist terpilih dan sekitar 70% dirilis pada tahun 2010-an; dekade yang lebih lama hanya berisi lagu-lagu yang masih bertahan di playlist saat ini (*survivorship bias*). Hasilnya menggambarkan koleksi ini, bukan seluruh musik secara umum.

* Genre berasal dari playlist. Penentuan "genre utama" untuk lagu multi-genre (seri dipecahkan secara alfabetis) merupakan konvensi.

* Popularitas adalah potret sesaat (*snapshot*); nilai 0 dapat berarti "tidak populer" atau "tidak ada data". Kelompok 2020-an hanya berisi data Januari 2020.

* Tanggal dengan presisi hanya tahun (5,8% lagu) ditetapkan ke 1 Januari; tanggal album untuk rilisan ulang (*re-release*) bukanlah tanggal rilis lagu aslinya.

* Enam baris dihapus; baris-baris tersebut tidak dapat digunakan (bukan acak), tetapi jumlahnya terlalu kecil untuk memengaruhi hasil.

* Korelasi bersifat deskriptif, bukan kausal; dengan 28 ribu lagu, korelasi yang sangat kecil pun signifikan secara statistik, sehingga ukuran efek (*effect size*) dan stabilitas yang diinterpretasikan, bukan nilai *p-value*.

## 8. Reproduksibilitas

```
pip install -r requirements.txt
python -m src.pipeline                    # raw csv -> tabel olahan, laporan, tabel EDA
jupyter nbconvert --to notebook --execute --inplace notebooks/0[1-5]*.ipynb

```

Seluruh jalur file bersifat relatif terhadap direktori utama repositori. *Pipeline* hanya membaca `data/raw/spotify_songs.csv`. Notebook 05 adalah versi mandiri (*self-contained*) yang dipublikasikan di Kaggle.

## 9. Kontribusi dan Penggunaan AI

Lihat `README.md` untuk tabel kontribusi anggota. Asisten AI (Claude) digunakan untuk membantu menyusun draf kode, notebook, dan teks; kelompok telah meninjau, menjalankan, dan memverifikasi seluruh materi yang dikumpulkan.