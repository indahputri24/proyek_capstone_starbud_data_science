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

### 1. Pengujian Hak Akses Admin

Pengujian dilakukan untuk memastikan bahwa dashboard hanya dapat diakses oleh pengguna dengan hak akses admin.

**Akses Admin**

Admin berhasil masuk dan mengakses halaman dashboard.

![Akses Admin](screenshots/akses-admin.png)

**Akses Non-Admin**

Pengguna tanpa hak akses admin tidak dapat mengakses halaman dashboard.

![Akses Non-Admin](screenshots/akses-non-admin.png)

### 2. Pengujian Overview
Memastikan informasi umum dari penjualan dan produk dapat ditampilkan dengan sesuai
![Overview](screenshots/overview.png)


![Overview Model-Prediksi](screenshots/overview-model-prediksi.png)


![Overview Hasil Model-Prediksi](screenshots/overview-hasil-prediksi.png)

### 3. Pengujian Analisis Penjualan
Memastikan visualisasi dan ringkasan data penjualan dapat ditampilkan dengan benar.

<img width="1317" height="512" alt="image" src="https://github.com/user-attachments/assets/cf07b336-bcae-4216-be8c-741a67aebe01" />


### 2. Pengujian Analisis Produk
Memastikan informasi dan visualisasi analisis produk dapat ditampilkan sesuai data.

![Analisis Produk](screenshots/analisis-produk.png)

### 4. Pengujian Detail Data
Memastikan data transaksi dapat ditampilkan dalam bentuk tabel.

![Detail Data](screenshots/detail-data.png)

### 5. Pengujian Upload Data
Memastikan proses pengunggahan data dapat berjalan sesuai fungsi.

![Upload Data](screenshots/upload-data.png)

### 6. Pengujian Riwayat Upload
Memastikan riwayat pengunggahan data dapat ditampilkan.

![Riwayat Upload](screenshots/riwayat-upload.png)

### 7. Pengujian Otomatis
Pengujian otomatis dilakukan menggunakan pytest untuk memeriksa fungsi dan komponen aplikasi.

![Hasil Pengujian](screenshots/hasil-pengujian.png)

