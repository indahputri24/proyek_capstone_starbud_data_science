## Dashboard Analitik Starbud

Dashboard Analitik Starbud adalah aplikasi web interaktif berbasis **Streamlit** (dengan tema *Warm Coffee Editorial* dan grafik **Plotly**) yang diintegrasikan ke halaman admin website **Starbud** (`/admin/stat`) melalui `<iframe>` dengan autentikasi tiket akses admin. Seluruh riwayat transaksi disimpan di **Supabase PostgreSQL** dan dibaca secara terpusat oleh dashboard.

### Alur Kerja & Keamanan Akses
1. **Login & Tiket Akses:** Admin masuk melalui website Starbud, lalu sistem menerbitkan tiket akses untuk membuka dashboard dan memvalidasi hak akses admin (`role = "admin"`).
2. **Unggah & Pembersihan CSV:** Admin dapat mengunggah file CSV transaksi (satu bulan atau gabungan beberapa bulan). Data melalui proses validasi, penyeragaman format/kategori, penghitungan subtotal yang kosong (bila memenuhi syarat), pencatatan baris ditolak/duplikat, serta pratinjau sebelum disimpan.
3. **Penyimpanan Atomik ke Database:** Data bersih disimpan ke **Supabase PostgreSQL** dengan mode **Tambah data baru** atau **Koreksi data sebelumnya** (mencatat riwayat koreksi dan riwayat unggahan).

### Fitur Utama Dashboard
* **Analisis Produk:** Ringkasan KPI produk (produk terlaris, omzet tertinggi, penjualan terendah, kontribusi Top 5), peringkat produk, *treemap* & bar kontribusi omzet, tren penjualan produk berdasarkan granularitas waktu & metrik, performa per kategori, statistik permintaan harian menu, analisis penjualan terendah, serta tabel peringkat yang dapat dicari, diurutkan, dan diunduh ke CSV.
* **Analisis Penjualan:** KPI pendapatan, transaksi, dan unit terjual, kartu *insight* otomatis, tren omzet harian & rata-rata bergerak 7 hari, komposisi kategori, perbandingan bulanan/harian, distribusi metode pembayaran & tipe pesanan, serta pola waktu (hari dan jam).
* **Rekomendasi AI:** Menghasilkan saran strategis berbasis data terfilter menggunakan **Google Gemini API** (`gemini-3.5-flash-lite`) dengan pilihan fokus analisis dan pertanyaan tambahan opsional.
* **Detail Data:** Eksplorasi seluruh baris transaksi terfilter dengan fitur pencarian, pengurutan naik/turun, dan ekspor CSV.
* **Unggah Data:** Alur unggah file CSV bertahap (*Pilih file → Periksa → Konfirmasi → Hasil*) beserta tab **Riwayat unggahan**.

### Filter Global
Data pada halaman analisis dapat disaring secara dinamis berdasarkan:
* Rentang tanggal
* Tahun dan bulan
* Kategori dan produk
* Metode pembayaran dan tipe pesanan

### Struktur Modul Utama
* `app.py` — Tata letak utama, navigasi, filter global, unggah data, detail data, dan fitur Rekomendasi AI.
* `db.py` — Koneksi engine SQLAlchemy ke Supabase PostgreSQL, pengecekan admin, klasifikasi baris, dan penyimpanan transaksi atomik.
* `cleaning.py` — Validasi struktur CSV, normalisasi kolom/teks/angka/tanggal, deteksi periode, dan laporan pembersihan.
* `data_loader.py` — Penyiapan kolom turunan (`Tahun`, `Bulan`, `Periode`, `Hari`, `Tipe_Hari`, `Slot_Waktu`, `Kelompok`).
* `metrics.py` — Perhitungan KPI, agregasi penjualan, peringkat produk, kontribusi, tren, dan statistik menu.
* `charts.py` — Pembuatan visualisasi grafik interaktif menggunakan Plotly.
* `theme.py` — Palet warna *Warm Coffee Editorial*, CSS kustom, ikon SVG, komponen kartu, dan gaya grafik.
* `akses.py` — Gerbang verifikasi tiket akses dan otorisasi admin.
