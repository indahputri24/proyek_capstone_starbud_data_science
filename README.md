# Dashboard Analisis Penjualand dan Produk Warkop Starbud

Dashboard interaktif berbasis **Streamlit** untuk menganalisis penjualan produk Warkop Starbud. Dashboard ini bagian dari proyek Capstone ASAH 2026 (tim Starbud) dan terintegrasi ke dashboard admin website Starbud pada menu **Analisis Website**.

> **Penting: data bersifat dummy.** Seluruh data penjualan dan stok dibuat oleh tim sebagai simulasi. Nama produk dan harga mengacu pada menu asli Starbud, tetapi jumlah dan waktu transaksi dibuat tim. Hasil analisis **belum menggambarkan kondisi operasional Starbud yang sesungguhnya**.

---

## Daftar Isi

1. [Latar Belakang dan Peran Data](#1-latar-belakang-dan-peran-data)
2. [Pertanyaan Bisnis](#2-pertanyaan-bisnis)
3. [Data yang Digunakan](#3-data-yang-digunakan)
4. [Kamus Data](#4-kamus-data)
5. [Tahapan Pengolahan Data (Data Wrangling)](#5-tahapan-pengolahan-data-data-wrangling)
6. [Analisis, Indikator Bisnis, dan Visualisasi](#6-analisis-indikator-bisnis-dan-visualisasi)
7. [Temuan dan Rekomendasi](#7-temuan-dan-rekomendasi)
8. [Fitur Dashboard](#8-fitur-dashboard)
9. [Struktur Proyek](#9-struktur-proyek)
10. [Struktur Database](#10-struktur-database)
11. [Keamanan dan Akses Admin](#11-keamanan-dan-akses-admin)
12. [Penggunaan Data oleh Anggota Tim Lain](#12-penggunaan-data-oleh-anggota-tim-lain)
13. [Keterbatasan](#13-keterbatasan)

---

## 1. Latar Belakang dan Peran Data

Starbud merupakan warung kopi tradisional yang memiliki proses pengolahan biji kopi menggunakan kayu bakar dan menyajikan kopi dalam kondisi segar setelah dipesan. Dalam menjalankan usahanya, pencatatan transaksi telah menghasilkan data penjualan, tetapi data tersebut belum dimanfaatkan secara optimal sebagai dasar pengambilan keputusan bisnis. Pemilik masih mengalami kesulitan dalam mengetahui produk yang paling diminati, waktu penjualan tertinggi, serta perubahan pola penjualan dari waktu ke waktu. Akibatnya, keputusan terkait prioritas menu, pengelolaan stok, dan strategi penjualan belum sepenuhnya didukung oleh informasi yang terukur.

Melalui proyek ini, Data Science berperan mengolah data transaksi menjadi informasi yang dapat digunakan pemilik untuk memahami kondisi dan kinerja usaha. Data dianalisis untuk menghasilkan indikator bisnis, menemukan pola penjualan, membangun model prediksi, serta menyusun rekomendasi yang mendukung pengambilan keputusan.

Peran data dalam solusi ini:

- Menghasilkan indikator kinerja penjualan seperti omzet, jumlah transaksi, dan unit terjual.
- Mengidentifikasi produk dan kategori dengan kontribusi omzet tertinggi.
- Menganalisis pola penjualan berdasarkan hari, jam, dan bulan.
- Memprediksi tren penjualan sebagai bahan perencanaan usaha.
- Memberikan rekomendasi berbasis data untuk mendukung keputusan pemilik.

## 2. Pertanyaan Bisnis

- **Pertanyaan 1:** Sepuluh menu apa yang menyumbang omzet terbesar dan berapa persen kontribusinya terhadap total omzet selama Januari-Oktober 2026?
- **Pertanyaan 2:** Kategori mana yang menyumbang omzet terbesar, dan bagaimana perbandingan omzet minuman vs makanan tiap bulan selama Januari-Oktober 2026?
- **Pertanyaan 3:** Berapa selisih rata-rata omzet harian antara akhir pekan dan hari kerja, serta hari apa yang rata-rata omzetnya tertinggi, selama Januari-Oktober 2026?
- **Pertanyaan 4:** Pada slot jam mana (pagi 06-10, siang 11-14, sore 15-17, malam 18-21) jumlah transaksi terbanyak, dan apakah berbeda antara hari kerja dan akhir pekan, selama Januari-Oktober 2026?
- **Pertanyaan 5:** Sepuluh menu mana yang rata-rata dan simpangan baku unit terjualnya per hari paling tinggi selama Januari-Oktober 2026, sebagai dasar prioritas persiapan stok?

## 4. Kamus Data

Kolom pada tabel penjualan (satu baris = satu item pada satu transaksi):

| Kolom | Tipe | Keterangan |
|---|---|---|
| `ID_Transaksi` | teks | Pengenal transaksi. Satu transaksi dapat memiliki beberapa baris. |
| `Tanggal` | tanggal | Tanggal transaksi (`YYYY-MM-DD`). |
| `Jam` | bilangan bulat 0 sampai 23 | Jam transaksi. Boleh kosong. |
| `Waktu` | teks | Waktu lengkap (misalnya `09:15`), opsional. |
| `Nama_Produk` | teks | Nama menu. |
| `Kategori` | teks | Kategori menu (misalnya Kopi, Teh, Makanan). |
| `Varian` | teks | Varian produk. Kosong bila tidak ada. |
| `Jumlah` | bilangan bulat > 0 | Unit terjual. |
| `Harga_Satuan_Rp` | angka > 0 | Harga per unit dalam rupiah. |
| `Subtotal_Rp` | angka ≥ 0 | Nilai baris setelah promo. Dipakai sebagai **omzet**. |
| `Is_Promo` | boolean | Apakah baris memakai promo (diskon 10%). |
| `Metode_Pembayaran` | teks | Tunai, QRIS, dan sebagainya. |
| `Tipe_Pesanan` | teks | Dine-in, takeaway, dan sebagainya. |

Kolom turunan yang dibuat saat analisis (`data_loader.py`): `Tahun`, `Bulan`, `Periode` (`YYYY-MM`), `Label_Bulan`, `Hari`, `Tipe_Hari` (Hari Kerja / Akhir Pekan), `Slot_Waktu` (Pagi 06-10, Siang 11-14, Sore 15-17, Malam 18-21), dan `Kelompok` (Makanan / Minuman).

## 5. Tahapan Pengolahan Data (Data Wrangling)

Pembersihan dilakukan oleh `cleaning.py` dan dijalankan otomatis setiap kali CSV diunggah atau diimpor. Prinsipnya: **perbaiki bila nilai yang benar dapat dipastikan, tolak (dengan alasan tercatat) bila tidak.** Setiap baris tercatat: `n_awal = n_akhir + n_duplikat + n_ditolak`.

| Tahap | Perlakuan |
|---|---|
| Validasi struktur | Kolom wajib dicek. Nama kolom dengan huruf besar/kecil atau pemisah berbeda dikenali. File kosong atau tanpa kolom wajib ditolak. |
| Penulisan teks | Spasi ganda dirapikan; nama produk, kategori, metode pembayaran, dan tipe pesanan diseragamkan (tidak peduli huruf besar/kecil). |
| Kategori | Disamakan per produk. |
| Tanggal | Mendukung `YYYY-MM-DD`, `dd/mm/yyyy`, `dd-mm-yyyy`, dan format lain. Tanggal tidak dikenali ditolak. |
| Angka | Format `Rp 15.000`, `1.250.000`, `1,250,000` dirapikan. Jumlah harus bilangan bulat positif, harga harus positif. |
| Subtotal kosong | Dihitung dari jumlah × harga (× 0,9 bila promo). |
| Jam | Diisi dari kolom `Waktu` bila kosong. Jam di luar 0 sampai 23 dikosongkan (baris tetap dipakai). |
| Nilai kosong | Metode pembayaran dan tipe pesanan kosong diisi `Tidak Diketahui`. ID transaksi, nama produk, dan kategori yang kosong ditolak. |
| Duplikat | Baris identik dihapus. Kunci `(ID_Transaksi, Nama_Produk, Varian)` yang sama dengan nilai berbeda: baris terakhir dipakai, sisanya dicatat sebagai ditolak. |
| Galat fatal | Bila lebih dari separuh baris ditolak, atau tidak ada baris valid, file tidak disimpan. |

Hasil pembersihan data dummy proyek ini: 17.587 baris mentah menjadi 17.004 baris. Rincian proses ada di folder repository analisis_data

## 6. Analisis, Indikator Bisnis, dan Visualisasi

Perhitungan ada di `metrics.py` dan grafik di `charts.py` (Plotly). Omzet dihitung dari `Subtotal_Rp` setelah promo.

**Indikator bisnis (KPI):** total pendapatan, total transaksi, total produk terjual, rata-rata nilai transaksi, rata-rata omzet per hari, dan item per transaksi.

**Visualisasi:**

- Tren omzet harian dengan rata-rata bergerak 7 hari
- Omzet bulanan: minuman vs makanan
- Peringkat produk menurut unit dan omzet, serta peta kontribusi omzet (treemap)
- Kontribusi omzet per produk dan per kategori
- Kurva Pareto kontribusi menu
- Rata-rata omzet menurut hari, dan sebaran hari kerja vs akhir pekan
- Rata-rata transaksi per slot jam dan heatmap hari × jam
- Tren penjualan produk pilihan (harian, mingguan, bulanan)

> Fungsi analisis permintaan menu (ABC-XYZ, simpangan baku unit) masih ada di `metrics.py` dan `charts.py` tetapi tidak dipanggil di dashboard final.

## 8. Fitur Dashboard

- Dashboard interaktif dengan filter (tahun, bulan, rentang tanggal, produk, metode pembayaran).
- Panel **Kelola data**: admin mengunggah CSV bulanan, sistem memvalidasi dan membersihkan, menampilkan laporan (baris awal, bersih, duplikat, diperbaiki, ditolak beserta alasan), lalu menyimpan ke database setelah dikonfirmasi.
- Pesan jelas bila format file tidak sesuai, data tidak valid, atau penyimpanan gagal.
- Riwayat unggahan (nama file, periode, pengunggah, jumlah baris, status).
- Mode **Tambah** (data baru saja, data lama tidak pernah dihapus) dan **Koreksi periode sebelumnya** (baris berbeda diperbarui dengan jejak audit di `koreksi_transaksi`).
- Unggah ulang file yang sama tidak menggandakan data.

## 9. Struktur Proyek

```
.
├── app.py                  # Halaman dashboard + panel Kelola data
├── data_loader.py          # Kolom turunan (hari, bulan, slot jam)
├── metrics.py              # Perhitungan KPI dan analisis
├── charts.py               # Pembuat grafik Plotly
├── cleaning.py             # Validasi dan cleaning CSV
├── db.py                   # Koneksi dan operasi database
├── akses.py                # Gerbang akses admin (tiket dari website)
├── theme.py                # Tema dan CSS
├── import_awal.py          # Impor satu kali CSV riwayat ke database
├── supabase_schema.sql     # Skema tabel dan RLS
├── requirements.txt
├── requirements-dev.txt
├── .streamlit/             # config.toml dan secrets.toml.example
├── data/                   # Dataset dummy dan data dictionary
├── notebooks/              # Notebook cleaning dan analisis
└── tests/                  # conftest.py, test_pipeline.py, test_akses.py, test_app_ui.py
```

## 10. Struktur Database

Database: PostgreSQL (Supabase).

- **`sb_transaksi`**: satu baris = satu item pada satu transaksi. Kunci unik `(id_transaksi, nama_produk, varian)`. Ada `CHECK` (jumlah > 0, harga > 0, jam 0 sampai 23).
- **`sb_riwayat_upload`**: nama file, periode, mode, waktu, pengunggah, checksum, baris awal/bersih, ditambahkan, diperbarui, duplikat, ditolak, status (`berhasil`/`gagal`), catatan.
- **`sb_koreksi_transaksi`**: nilai lama dan baru (JSON) untuk setiap baris yang dikoreksi.

Penyimpanan berjalan dalam **satu transaksi** dengan advisory lock per periode. Bila ada kegagalan di tengah proses, semua dibatalkan dan kegagalan dicatat di `riwayat_upload`.

## 11. Keamanan dan Akses Admin

Dashboard hanya untuk admin. Pengunjung tidak dapat melihat maupun mengubah data.

```
Admin login di website (Supabase Auth)
  → server website memverifikasi sesi dan role admin
  → menerbitkan tiket JWT HS256: berlaku singkat, sekali pakai (jti), aud=starbud-dashboard
  → iframe dashboard menerima tiket lewat parameter URL
  → Streamlit memverifikasi tanda tangan, kedaluwarsa, audience, penerbit, dan jti
  → role admin dicek langsung ke database (auth.users)
  → sesi di memori server (maks 8 jam, cek ulang role tiap 5 menit)
  → setiap penulisan data: cek ulang role ke database
```

- Tanpa tiket sah, dashboard hanya menampilkan "Akses ditolak"; tidak ada data dibaca dan widget unggah tidak dirender.
- Role pada tiket tidak dipercaya sendirian; yang menentukan adalah database.
- Tabel memakai RLS tanpa policy sehingga anon key tidak dapat mengakses tabel lewat API Supabase.
- Batasan: tiket sekali pakai dicatat di memori satu proses Streamlit (cukup untuk Streamlit Community Cloud).

## 12. Penggunaan Data oleh Anggota Tim Lain

- Dataset dan kamus data ada di folder `data/`.
- Untuk memuat CSV ke DataFrame: `data_loader.muat_penjualan("data/all_data.csv")`.
- Untuk membaca dari database: `db.muat_transaksi(engine)`, lalu `data_loader.siapkan_penjualan(df)`.
- Fungsi perhitungan di `metrics.py` menerima DataFrame hasil `siapkan_penjualan` dan dapat dipakai ulang.

## 13. Keterbatasan

- Data penjualan dan stok adalah **dummy**; temuan tidak boleh dibaca sebagai kondisi usaha sebenarnya.
- Data stok belum dipakai pada dashboard.
- Dampak bisnis (misalnya peningkatan omzet atau efisiensi) belum diukur pada operasional Starbud.
- Dashboard memakai layanan gratis (Streamlit Community Cloud dan Supabase free tier) untuk keperluan demonstrasi, bukan sistem produksi.

## Tim

Tim STARBUD, Capstone ASAH 2026. Bagian Data Science: Indah Putri Lestari & Larry Polin Anugrah.
