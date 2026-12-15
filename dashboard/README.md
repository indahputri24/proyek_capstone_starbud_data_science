# Dashboard Analitik Starbud

Dashboard Analitik Starbud adalah aplikasi web interaktif berbasis **Streamlit** (dengan tema *Warm Coffee Editorial* dan visualisasi **Plotly**) yang diintegrasikan ke halaman admin website **Starbud** (`/admin/stat`) melalui `<iframe>` dengan autentikasi tiket akses admin. Seluruh riwayat transaksi disimpan di **Supabase PostgreSQL** dan dibaca secara terpusat oleh dashboard.

## Alur Kerja & Keamanan Akses

1. **Login & Tiket Akses:** Admin masuk melalui website Starbud, lalu sistem menerbitkan tiket akses JWT untuk membuka dashboard dan memvalidasi hak akses admin (`role = "admin"`).
2. **Unggah & Pembersihan CSV:** Admin mengunggah file CSV penjualan (satu bulan atau gabungan beberapa bulan). Data divalidasi, dinormalisasi (format kolom, teks, angka, tanggal, dan kategori), dihitung subtotal yang kosong bila memenuhi syarat, serta dicatat apabila ada baris duplikat atau ditolak beserta alasannya.
3. **Penyimpanan Atomik ke Database:** Data bersih disimpan ke **Supabase PostgreSQL** dengan mode **Tambah data baru** atau **Koreksi data sebelumnya** (mencatat riwayat koreksi serta riwayat unggahan).

## Fitur Utama Dashboard

* **Analisis Produk:** Ringkasan KPI produk (produk terlaris, omzet tertinggi, penjualan terendah, kontribusi Top 5), peringkat produk, *treemap* & bar kontribusi omzet, tren penjualan produk berdasarkan granularitas waktu & metrik, performa kategori, statistik permintaan harian menu, analisis penjualan terendah, serta tabel peringkat dengan pencarian, pengurutan, dan unduh CSV.
* **Analisis Penjualan:** KPI pendapatan, transaksi, dan unit terjual, kartu *insight* otomatis, tren omzet harian & rata-rata bergerak 7 hari, komposisi kategori, perbandingan bulanan/harian, distribusi metode pembayaran & tipe pesanan, serta pola waktu berdasarkan hari dan jam.
* **Rekomendasi AI:** Menghasilkan saran strategis berbasis data terfilter menggunakan **Google Gemini API** (`gemini-3.5-flash-lite`) sesuai fokus analisis dan pertanyaan tambahan opsional.
* **Detail Data:** Eksplorasi seluruh baris transaksi terfilter dengan fitur pencarian, pengurutan naik/turun, dan ekspor CSV.
* **Unggah Data:** Alur unggah file CSV bertahap (*Pilih file → Periksa → Konfirmasi → Hasil*) beserta tab **Riwayat unggahan**.

## Filter Global

Data pada halaman analisis dapat disaring secara dinamis berdasarkan:
* Rentang tanggal
* Tahun dan bulan
* Kategori dan produk
* Metode pembayaran dan tipe pesanan

## Struktur Modul Utama

* `app.py` — Tata letak utama, navigasi, filter global, unggah data, detail data, dan fitur Rekomendasi AI.
* `db.py` — Koneksi engine SQLAlchemy ke Supabase PostgreSQL, pengecekan admin, klasifikasi baris, dan penyimpanan transaksi atomik.
* `cleaning.py` — Validasi struktur CSV, normalisasi kolom/teks/angka/tanggal, deteksi periode, dan laporan pembersihan.
* `data_loader.py` — Penyiapan kolom turunan (`Tahun`, `Bulan`, `Periode`, `Hari`, `Tipe_Hari`, `Slot_Waktu`, `Kelompok`).
* `metrics.py` — Perhitungan KPI, agregasi penjualan, peringkat produk, kontribusi, tren, dan statistik menu.
* `charts.py` — Pembuatan visualisasi grafik interaktif menggunakan Plotly.
* `theme.py` — Palet warna *Warm Coffee Editorial*, CSS kustom, ikon SVG, komponen kartu, dan gaya grafik.
* `akses.py` — Gerbang verifikasi tiket akses dan otorisasi admin.

## Menjalankan Aplikasi

### 1. Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### 2. Konfigurasi Secrets / Environment
Siapkan konfigurasi rahasia pada *environment variables*, atau *Streamlit Cloud Secrets*:
* `SUPABASE_DB_URL` — Connection string PostgreSQL Supabase (Transaction Pooler).
* `DASHBOARD_TICKET_SECRET` — Kunci rahasia HS256 untuk verifikasi tiket akses admin dari website Starbud.
* `GEMINI_API_KEY` — API key Google Gemini untuk fitur Rekomendasi AI.

### 3. Menjalankan Dashboard Streamlit
```bash
python -m streamlit run app.py
```

## Pengujian (`tests/`)

Suite pengujian otomatis menggunakan **`pytest`** dan **`streamlit.testing.v1.AppTest`** untuk memastikan validasi data, gerbang keamanan akses admin, penyimpanan ke database, serta alur antarmuka dashboard berjalan sesuai spesifikasi tanpa menyentuh data produksi.

* **`tests/conftest.py`:** Menyediakan *fixture* dan fungsi bantu pengujian berbasis data sintetis:
  * `buat_csv`: Membangkitkan data CSV transaksi sintetis (opsi bersih maupun kotor dengan kesalahan format, nilai tidak valid, serta baris duplikat).
  * `pg_url` & `engine`: Menjalankan instans PostgreSQL sementara menggunakan `pgserver`, menginisialisasi skema tabel aplikasi, serta membuat tiruan tabel `auth.users` milik Supabase.
  * `buat_user` & `buat_tiket`: Membuat akun pengguna uji beserta tiket JWT HS256 untuk simulasi skenario otorisasi.
* **`tests/test_pipeline.py`:** Menguji *pipeline* validasi & pembersihan CSV (`cleaning.py`) serta penyimpanan transaksi (`db.py`), meliputi:
  * Validasi kolom wajib, normalisasi nama kolom, pembersihan data kotor, penghitungan subtotal otomatis, penolakan baris/periode yang tidak valid, dan penyelesaian konflik kunci ganda dengan mengambil baris terakhir.
  * Akumulasi unggahan multi-periode, pencegahan duplikasi saat file yang sama atau sebagian tumpang tindih diunggah ulang, serta perbedaan perilaku mode `tambah` dan `koreksi` (termasuk pencatatan jejak audit koreksi).
  * *Rollback* atomik apabila terjadi kegagalan di tengah proses penyimpanan, penolakan tanpa identitas/data tidak valid, penyeragaman ejaan berdasarkan referensi database, dan pemisahan agregasi bulan antar-tahun.
* **`tests/test_akses.py`:** Menguji gerbang keamanan akses admin (`akses.py`) dan verifikasi *role* ke database:
  * Penolakan akses tanpa tiket, tiket tidak sah (`alg: none`, kedaluwarsa, `aud`/`iss` salah, masa berlaku terlalu panjang, *role* bukan `admin`, tanpa klaim `jti`/`exp`), akun terblokir/dihapus, tiket sekali pakai (*anti-replay*), dan pemalsuan `session_state`.
  * Penerimaan admin yang sah, penghapusan parameter `tiket` dari URL setelah validasi, kedaluwarsa sesi, pencabutan *role* di tengah sesi saat mencoba menyimpan unggahan, serta dukungan pemeriksaan *role* dari `app_metadata` maupun `profiles`.
* **`tests/test_app_ui.py`:** Menguji alur *end-to-end* antarmuka `app.py` terhadap PostgreSQL menggunakan `AppTest`, mencakup tampilan saat database kosong, alur unggah & simpan data berulang, deteksi file yang sudah pernah diunggah, hingga kasus tepi pada interaksi filter.

### Menjalankan Pengujian
```bash
pytest
```

## Dokumentasi Pengujian

### Dashboard Keuangan Admin

Pengujian fungsional (*black-box testing*) dilakukan pada **Dashboard Keuangan Admin Starbud** untuk memverifikasi akurasi agregasi data, interaktivitas filter/grafik, validasi model prediksi, serta alur unggah data.

#### Ringkasan Skenario & Hasil Pengujian

| ID Uji | Modul / Tab | Skenario Pengujian | Hasil Aktual | Status |
| :--- | :--- | :--- | :--- | :---: |
| **AD-01** | Overview (Ringkasan) | Verifikasi KPI 30 hari terakhir, tren omzet harian, dan peringkat produk terlaris. | Metrik 2–31 Okt 2026 tampil akurat (Omzet Rp46.127.900; 1.191 transaksi; 2.356 porsi) beserta grafik tren & *toggle* peringkat. | ✅ Sesuai |
| **AD-02** | Overview (Prediksi ML) | Uji komposisi pembayaran/pesanan dan parameter **Model Prediksi Penjualan & Operasional**. | Komposisi tampil lengkap; kontrol prediksi (horizon 7 hari) aktif dan menampilkan validasi menu belum cukup riwayat (*Singkong Goreng*). | ✅ Sesuai |
| **AD-03** | Penjualan (Tren) | Verifikasi KPI periode penuh, filter analisis, tren harian, dan kontribusi kategori. | Data 304 hari aktif konsisten (Rp411.486.500; 10.700 transaksi; 20.933 porsi; kategori terbesar Kopi 47,4%). | ✅ Sesuai |
| **AD-04** | Penjualan (Perbandingan) | Verifikasi grafik omzet bulanan (Minuman vs Makanan), unit per kategori, dan pembayaran. | Grafik *stacked bar* bulanan, unit kategori, dan kartu *insight* otomatis tampil sesuai data. | ✅ Sesuai |
| **AD-05** | Penjualan (Pola Waktu) | Verifikasi grafik rata-rata omzet harian dan *heatmap* transaksi per hari dan jam. | Akhir pekan tersorot oranye (+44,5% vs hari kerja) dan *heatmap* menandai puncak Sabtu pukul 10.00 (4,5 transaksi). | ✅ Sesuai |
| **AD-06** | Produk (Peringkat) | Uji KPI produk dan *slider* **Jumlah produk** pada grafik peringkat terlaris & omzet. | 4 KPI produk akurat; *slider* nilai 8 menampilkan 8 produk teratas secara dinamis. | ✅ Sesuai |
| **AD-07** | Produk (Tren Produk) | Uji multi-pilih produk, rentang waktu (Harian/Mingguan/Bulanan), dan ukuran metrik. | Grafik perbandingan 3 produk mingguan responsif beserta ringkasan *insight* puncak penjualan. | ✅ Sesuai |
| **AD-08** | Detail Data | Uji pencarian, filter, pengurutan, paginasi, kustomisasi kolom, dan tombol **Unduh CSV**. | Ringkasan sinkron (17.003 baris; 10.700 transaksi unik), paginasi 25 baris/halaman aktif, dan tombol ekspor CSV tersedia. | ✅ Sesuai |
| **AD-09** | Unggah Data | Uji antarmuka alur 4 tahap unggah CSV, mode unggah, dan sub-tab **Riwayat unggahan**. | Alur *Pilih file → Periksa → Konfirmasi → Hasil*, opsi mode, dan *dropzone* CSV (maks. 200 MB) tampil lengkap. | ✅ Sesuai |

#### Lampiran Bukti Pengujian

> *Lampiran A-1 (AD-01) — Tampilan Tab Overview: KPI 30 Hari Terakhir, Tren Omzet Harian & Peringkat Produk Terlaris*
>
> <img width="1318" height="865" alt="image" src="https://github.com/user-attachments/assets/2d58328c-55e3-45a7-bd51-c574331226fb" />
>
---

> *Lampiran A-2 (AD-02) — Tampilan Tab Overview: Komposisi Pembayaran & Kontribusi Kategori*
>
> <img width="1313" height="575" alt="image" src="https://github.com/user-attachments/assets/6972a733-9237-4de0-aa6d-564029bb4963" />
>
---

> *Lampiran A-3 (AD-03) — Tampilan Tab Overview: Penerapan Model Prediksi pada dashboard*
>
> <img width="1320" height="895" alt="image" src="https://github.com/user-attachments/assets/3a08344d-7183-463f-9e8a-a0cab4927c13" />
>
---

> *Lampiran A-4 (AD-04) — Tampilan Tab Overview: Hasil Penerapan Model Prediksi & Saran Persiapan*
>
> <img width="1320" height="555" alt="image" src="https://github.com/user-attachments/assets/83181e8d-dfc4-45c5-ba12-618271a38537" />
>
> <img width="1318" height="817" alt="image" src="https://github.com/user-attachments/assets/aa3b6418-f6a1-430f-89e1-17944abca442" />
> 
---

> *Lampiran A-5 (AD-05) — Tampilan Tab Penjualan: KPI Pendapatan, transaksi, dan filter analisis*
>
> <img width="1320" height="552" alt="image" src="https://github.com/user-attachments/assets/ad41afd5-f047-4b30-8bae-a777908b20e4" />
>
---

> *Lampiran A-6 (AD-06) — Tampilan Tab Penjualan: Tren omzetdan Kategori*
>
> <img width="1321" height="567" alt="image" src="https://github.com/user-attachments/assets/326d3f3e-daf6-4089-92a0-d5e8a951032f" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-7 (AD-07) — Tampilan Tab Penjualan: Perbandingan omzet & jumlah unit terjual*
>
> <img width="1318" height="552" alt="image" src="https://github.com/user-attachments/assets/e24d7e63-8d2e-4158-968e-11a62b4b0819" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-8 (AD-08) — Tampilan Tab Penjualan: Pembayaran dan Pesanan*
>
> <img width="1321" height="488" alt="image" src="https://github.com/user-attachments/assets/e6e704d5-a913-46c3-b6c5-e99e8aed3c59" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-9 (AD-09) — Tampilan Tab Penjualan: Pola Waktu*
>
> <img width="1307" height="561" alt="image" src="https://github.com/user-attachments/assets/ff4eff67-d0b2-48be-93cc-dbe68a944c5f" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-10 (AD-10) — Tampilan Tab produk: KPI Produk, Peringkat Produk, dan Filter Analisis*
>
> <img width="1320" height="561" alt="image" src="https://github.com/user-attachments/assets/16350d97-739b-4953-92a7-204e4962c136" />
>
> 
---

> *Lampiran A-11 (AD-11) — Tampilan Tab produk: Peringkat Produk dengan Omzet Tertinggi dan Terlaris*
>
> <img width="1322" height="668" alt="image" src="https://github.com/user-attachments/assets/6ccd31f2-9cbe-4928-9d3c-42e5a41492a6" />
>
> _*Slider jumlah produk dan insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-12 (AD-12) — Tampilan Tab produk: Peringkat Produk dengan Omzet Tertinggi dan Terlaris*
>
> <img width="1317" height="886" alt="image" src="https://github.com/user-attachments/assets/b3decd10-a005-47d8-b0d4-d6c1a5ef25fe" />
>
> <img width="1305" height="107" alt="image" src="https://github.com/user-attachments/assets/99fe44d5-dbfa-44a5-9bad-d4ecd3b21577" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-13 (AD-13) — Tampilan Tab produk: Tren Produk*
>
> <img width="1320" height="722" alt="image" src="https://github.com/user-attachments/assets/2a851497-a7c7-4a1d-9134-73b41e1a89f0" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-13 (AD-13) — Tampilan Tab produk: Performa Kategori*
>
> <img width="1321" height="902" alt="image" src="https://github.com/user-attachments/assets/9a5d7a0c-f428-4c35-a2a8-d5420c80b3af" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-14 (AD-14) — Tampilan Tab produk: Permintaan harian menu*
>
> <img width="1317" height="666" alt="image" src="https://github.com/user-attachments/assets/28dc4c58-beaf-4fe7-aa98-be65eeaf564e" />
>
> <img width="1318" height="516" alt="image" src="https://github.com/user-attachments/assets/8c5268cd-401e-48d8-a138-4509a1c5b9b4" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-15 (AD-15) — Tampilan Tab produk: Penjualan terendah*
>
> <img width="1322" height="697" alt="image" src="https://github.com/user-attachments/assets/cfb96d0b-f3f0-4ed1-bbc6-7f2d52b71ea5" />
>
> _*Insight otomatis telah tampil akurat sesuai dengan data grafik._
---

> *Lampiran A-16 (AD-16) — Tampilan Tab produk: Tabel Peringkat*
>
> <img width="1317" height="831" alt="image" src="https://github.com/user-attachments/assets/d94b447e-983f-4bec-b965-ef28161b2bf9" />
>
> _*Tabel otomatis telah tampil akurat sesuai dengan data._
---

> *Lampiran A-17 (AD-17) — Tampilan Tab Detail Data: KPI Data & Filter Data*
>
> <img width="1326" height="406" alt="image" src="https://github.com/user-attachments/assets/04a170d7-a356-4518-a0d8-8db6ff8de9a1" />
>
> <img width="1315" height="807" alt="image" src="https://github.com/user-attachments/assets/0fa2412f-4f19-4540-9fcd-70f8ad407438" />
>
> _*Tabel otomatis telah tampil akurat sesuai dengan data yang ada._
---

> *Lampiran A-18 (AD-18) — Tampilan Tab Unggah Data: Menu Unggah Data & Riwayat Unggahan*
>
> <img width="1322" height="517" alt="image" src="https://github.com/user-attachments/assets/aed9472a-c567-49c1-b2cc-63f81f2e264f" />
>
> <img width="1320" height="505" alt="image" src="https://github.com/user-attachments/assets/f8166070-cc16-46b0-bba1-41b0c5b5b5b1" />
>
---
### 7. Pengujian Otomatis
Pengujian otomatis dilakukan menggunakan pytest untuk memeriksa fungsi dan komponen aplikasi.

![Hasil Pengujian](screenshots/hasil-pengujian.png)

