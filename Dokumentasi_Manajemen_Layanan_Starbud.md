# Manajemen Layanan Teknologi Informasi

## Daftar Isi

1. [Pendahuluan](#1-pendahuluan)
2. [Nilai Layanan dan Katalog Layanan](#2-nilai-layanan-dan-katalog-layanan)
   - [2.1 Nilai Layanan](#21-nilai-layanan)
   - [2.2 Katalog Layanan](#22-katalog-layanan)
   - [2.3 Pihak yang Terlibat](#23-pihak-yang-terlibat)
3. [Siklus Pengelolaan Layanan TI](#3-siklus-pengelolaan-layanan-ti)
   - [3.1 Pemetaan Siklus Hidup ITIL, Bukti Penerapan, dan Metrik Layanan](#31-pemetaan-siklus-hidup-itil-bukti-penerapan-dan-metrik-layanan)
   - [3.1.1 Pemetaan Siklus Hidup ITIL ke Bukti Proyek](#311-pemetaan-siklus-hidup-itil-ke-bukti-proyek)
   - [3.1.2 Tabel RACI](#312-tabel-raci)
   - [3.1.3 Metrik Pengelolaan Layanan](#313-metrik-pengelolaan-layanan)
4. [Service Level Agreement (SLA) dan Operational Level Agreement (OLA)](#4-service-level-agreement-sla-dan-operational-level-agreement-ola)
   - [4.1 Service Level Agreement (SLA)](#41-service-level-agreement-sla)
   - [4.2 Operational Level Agreement (OLA)](#42-operational-level-agreement-ola)
5. [Manajemen Perubahan, Rilis, dan Konfigurasi](#5-manajemen-perubahan-rilis-dan-konfigurasi)
   - [5.1 Catatan Versi dan Perubahan](#51-catatan-versi-dan-perubahan)
   - [5.2 Pengendalian Perubahan](#52-pengendalian-perubahan)
6. [Service Desk: Penanganan Insiden dan Permintaan Layanan](#6-service-desk-penanganan-insiden-dan-permintaan-layanan)
   - [6.1 Insiden (Incident)](#61-insiden-incident)
   - [6.2 Permintaan Layanan (Service Request)](#62-permintaan-layanan-service-request)
   - [6.3 Alur Penanganan Insiden dan Permintaan Layanan](#63-alur-penanganan-insiden-dan-permintaan-layanan)
7. [Continual Service Improvement (CSI) Register](#7-continual-service-improvement-csi-register)
   - [7.1 Daftar Peningkatan Layanan](#71-daftar-peningkatan-layanan)
   - [7.2 Mekanisme Evaluasi Peningkatan](#72-mekanisme-evaluasi-peningkatan)
8. [Evaluasi Pengelolaan Layanan](#8-evaluasi-pengelolaan-layanan)

## 1. Pendahuluan

Dokumentasi ini menjelaskan pengelolaan layanan analitik dan dashboard admin Warkop Starbud dari perspektif Manajemen Layanan Teknologi Informasi (MLTI). Pengelolaan layanan mengacu pada prinsip dan praktik ITIL secara proporsional sesuai dengan ruang lingkup proyek Capstone ASAH 2026.

Dashboard admin Starbud dikembangkan untuk membantu pengelola dalam memahami kondisi penjualan, memantau performa produk, memperkirakan kebutuhan operasional, serta mendukung pengambilan keputusan berdasarkan data. Oleh karena itu, pengelolaan layanan tidak hanya memperhatikan fungsionalitas aplikasi, tetapi juga kebutuhan pengguna, pembagian tanggung jawab, penanganan kendala, pengelolaan perubahan, dan evaluasi layanan.

Dokumentasi ini mencakup katalog layanan, rancangan Service Level Agreement (SLA), Operational Level Agreement (OLA), manajemen perubahan dan rilis, prosedur penanganan insiden dan permintaan layanan, serta Continual Service Improvement (CSI) Register.

## 2. Nilai Layanan dan Katalog Layanan

### 2.1 Nilai Layanan

Layanan dashboard analitik memberikan nilai bagi Warkop Starbud dengan menyediakan informasi yang membantu pengelola memahami kondisi usaha berdasarkan data. Informasi tersebut dapat digunakan untuk memantau performa menu, membaca tren penjualan, memperkirakan kebutuhan harian, serta mempertimbangkan prioritas menu dan penyiapan stok (*par stock*).

Nilai layanan yang diberikan meliputi:

- **Informasi penjualan:** membantu admin memahami perkembangan penjualan dan performa produk.
- **Dukungan perencanaan operasional:** menyediakan hasil prediksi omzet, potensi hari ramai, dan kebutuhan porsi siap.
- **Pengelolaan data:** menyediakan fasilitas untuk meninjau, memvalidasi, dan memperbarui data yang digunakan dalam analisis.
- **Dukungan pengambilan keputusan:** menyediakan hasil analisis dan metode pendukung keputusan sebagai bahan pertimbangan pengelola.

### 2.2 Katalog Layanan

Katalog layanan menjelaskan jenis layanan yang tersedia, pengguna yang dituju, dan cakupan fungsionalitasnya.

| Layanan | Pengguna | Cakupan Utama |
|---|---|---|
| Analisis Produk dan Penjualan | Admin / Pengelola Starbud | Ringkasan penjualan, tren waktu, dan performa menu. |
| Prediksi Omzet, Hari Ramai, dan Porsi Siap | Admin / Pengelola Starbud | Prakiraan omzet, transaksi, unit terjual, peluang hari ramai, dan estimasi kebutuhan porsi siap. |
| Detail Data dan Validasi | Admin / Analis Data | Peninjauan data historis, pemeriksaan data, dan informasi peringatan rentang prediksi. |
| Unggah Data | Admin / Pengelola Starbud | Pengunggahan data baru, validasi, proses pembersihan data, dan pemeriksaan hasil sebelum data digunakan. |
| Dokumentasi dan Dukungan Analitik | Admin / Tim Pengembang | Dokumentasi penggunaan, rancangan SLA/OLA, prosedur penanganan kendala, catatan perubahan, dan evaluasi layanan. |

### 2.3 Pihak yang Terlibat

Pengelolaan layanan melibatkan beberapa pihak dengan tanggung jawab yang berbeda.

| Pihak | Peran dan Tanggung Jawab |
|---|---|
| Pemilik / Pengelola Starbud | Menyampaikan kebutuhan bisnis, memberikan informasi operasional, dan menggunakan hasil analisis sebagai bahan pertimbangan keputusan. |
| Admin | Mengakses dashboard, meninjau informasi analitik, dan melakukan pengelolaan data melalui fitur yang tersedia. |
| Tim Data Science | Menyiapkan dan mengolah data, mengembangkan serta mengevaluasi model prediksi, dan menyusun metode pendukung keputusan. |
| Tim Full-Stack / Basis Data | Mengembangkan integrasi aplikasi dengan basis data dan mendukung penyajian fungsionalitas dashboard. |
| Mentor Capstone | Memberikan arahan, masukan, dan evaluasi terhadap proses pengembangan proyek. |

## 3. Siklus Pengelolaan Layanan TI

Pengelolaan layanan dashboard dilakukan melalui tahapan yang disesuaikan dengan proses pengembangan proyek. Tahapan ini menggambarkan penerapan pengelolaan layanan secara praktis dan tidak dimaksudkan sebagai implementasi seluruh tahapan formal ITIL.

<img width="616" height="1402" alt="mermaid-diagram (5)" src="https://github.com/user-attachments/assets/9e031527-64ac-4002-924a-0ed67a7ac3a4" />

## 3.1 Pemetaan Siklus Hidup ITIL, Bukti Penerapan, dan Metrik Layanan

Pemetaan berikut menghubungkan lima tahap siklus hidup layanan ITIL v3 dengan aktivitas dan dokumentasi yang telah disusun dalam pengembangan dashboard analitik Starbud.

### 3.1.1 Pemetaan Siklus Hidup ITIL ke Bukti Proyek

| Tahap Siklus Hidup ITIL | Penerapan pada Proyek Starbud | Bukti Dokumentasi |
|---|---|---|
| **Service Strategy** | Mengidentifikasi kebutuhan pengelola Starbud terhadap informasi penjualan, performa produk, dan prediksi kebutuhan stok. | Bagian 2.1 Nilai Layanan dan 2.2 Katalog Layanan. |
| **Service Design** | Merancang cakupan layanan dashboard, pembagian tanggung jawab, serta target tingkat layanan melalui SLA dan OLA. | Bagian 2.2 Katalog Layanan, 2.3 Pihak yang Terlibat, dan 4 SLA/OLA. |
| **Service Transition** | Mengintegrasikan dashboard dengan Supabase PostgreSQL, menguji fungsi layanan, serta mendokumentasikan perubahan dan versi komponen analitik. | Bagian 5 Manajemen Perubahan, Rilis, dan Konfigurasi. |
| **Service Operation** | Menyediakan dashboard untuk analisis produk, penjualan, prediksi, serta pengelolaan dan unggah data oleh admin. | Bagian 2.2 Katalog Layanan dan 6 Service Desk. |
| **Continual Service Improvement** | Mengevaluasi kualitas data, kinerja model, hasil analitik, dan kebutuhan peningkatan layanan secara berkala. | Bagian 7 CSI Register dan 8 Evaluasi Pengelolaan Layanan. |

### 3.1.2 Tabel RACI

Tabel RACI digunakan untuk memperjelas pembagian tanggung jawab setiap pihak dalam pengelolaan layanan dashboard Starbud.

Keterangan: **R** = Responsible (pelaksana), **A** = Accountable (penanggung jawab), **C** = Consulted (pihak yang dimintai masukan), dan **I** = Informed (pihak yang menerima informasi).

| Aktivitas | Data Science | Full-Stack / Basis Data | Pengelola / Admin Starbud | Mentor |
|---|:---:|:---:|:---:|:---:|
| Identifikasi kebutuhan layanan | R | C | A | C |
| Perancangan layanan dan struktur analitik | A/R | C | C | I |
| Pengelolaan data dan proses unggah | A/R | C | C | I |
| Integrasi dashboard dan database | C | A/R | I | I |
| Pengembangan dan evaluasi model | A/R | C | C | I |
| Pengujian fitur dan integrasi | R | A/R | C | I |
| Evaluasi dan peningkatan layanan | R | C | A | C |

### 3.1.3 Metrik Pengelolaan Layanan

Dua metrik berikut digunakan sebagai acuan untuk memantau kualitas layanan dashboard Starbud.

| Metrik | Definisi dan Pengukuran | Acuan |
|---|---|---|
| **Keberhasilan Unggah Data** | Persentase proses unggah yang berhasil dibandingkan dengan seluruh percobaan unggah. Rumus: (Jumlah unggah berhasil / Total percobaan unggah) × 100%. | Status proses dan riwayat unggahan pada dashboard. |
| **Waktu Respons Awal** | Waktu yang dibutuhkan tim untuk memberikan respons pertama setelah menerima laporan kendala layanan. | Maksimal 1 × 24 jam selama masa dukungan proyek, sesuai rancangan SLA pada Bagian 4.1. |

Kedua metrik tersebut dapat digunakan sebagai dasar evaluasi layanan. Keberhasilan unggah dipantau melalui riwayat unggahan, sedangkan waktu respons awal menjadi acuan dalam penanganan laporan kendala.

## 4. Service Level Agreement (SLA) dan Operational Level Agreement (OLA)

### 4.1 Service Level Agreement (SLA)

SLA merupakan rancangan target tingkat layanan yang digunakan sebagai acuan dalam pengelolaan dashboard analitik Starbud. Target berikut disusun berdasarkan kebutuhan layanan dan ruang lingkup dukungan proyek capstone, bukan merupakan hasil pengukuran ketersediaan sistem secara operasional.

| Aspek Layanan | Target / Ketentuan | Keterangan |
|---|---|---|
| Pembaruan Data | Dilakukan ketika data baru tersedia dan direncanakan secara berkala, misalnya bulanan. | Data yang diperbarui menjadi dasar analisis dan pemodelan berikutnya. |
| Pembaruan Model | Model dievaluasi dan diperbarui setelah tersedia data terbaru yang memadai. | Pembaruan mempertimbangkan hasil evaluasi model. |
| Rentang Prediksi | Peringatan ditampilkan ketika rentang prediksi melebihi 30 hari dari data terakhir. | Peringatan membantu pengguna mempertimbangkan keterbatasan hasil prediksi. |
| Penanganan Kendala | Target respons awal maksimal 1 × 24 jam selama masa dukungan proyek. | Target berlaku sebagai rancangan penanganan laporan kendala. |
| Akses Layanan | Dashboard ditujukan untuk pengguna admin yang memiliki akses melalui mekanisme autentikasi aplikasi. | Ketersediaan akses juga bergantung pada aplikasi dan koneksi basis data. |

Target respons awal tidak sama dengan target penyelesaian kendala. Waktu penyelesaian bergantung pada jenis gangguan, sumber masalah, dan kebutuhan perbaikan.

### 4.2 Operational Level Agreement (OLA)

OLA menjelaskan pembagian tanggung jawab internal antartim yang terlibat dalam pengelolaan layanan.

| Tim | Tanggung Jawab |
|---|---|
| Data Science | 	Menyiapkan dan mengolah dataset transaksi, melakukan validasi dan data cleaning, mengelola penyimpanan serta pembaruan dataset pada Supabase PostgreSQL, mengembangkan dan mengevaluasi model prediksi, membangun visualisasi analitik, serta mengintegrasikan dashboard ke dalam website utama. |
| Full-Stack / Basis Data | Mengembangkan antarmuka website utama, menangani autentikasi dan pengelolaan akses pengguna, serta mendukung integrasi antarkomponen aplikasi. |

Pembagian tanggung jawab tersebut membantu memastikan bahwa pengembangan dan pemeliharaan komponen layanan dilakukan sesuai dengan bidang pekerjaan masing-masing tim.

## 5. Manajemen Perubahan, Rilis, dan Konfigurasi

Manajemen perubahan dilakukan untuk mendokumentasikan perubahan pada komponen analitik yang dapat memengaruhi hasil layanan. Perubahan yang dimaksud mencakup pembaruan model, penyesuaian metode pendukung keputusan, perubahan parameter, serta penyesuaian struktur keluaran.

Setiap perubahan signifikan perlu dicatat agar versi yang digunakan dapat ditelusuri dan perbedaan hasil analisis dapat diperiksa kembali.

### 5.1 Catatan Versi dan Perubahan

| Versi | Perubahan / Konfigurasi | Status |
|---|---|---|
| v1.0 | Pengembangan model peramalan berbasis kalender dan tren, dengan evaluasi *rolling-origin* periode Juli–September 2026 serta pengujian Oktober 2026. | Aktif |
| v1.1 | Penambahan modul pendukung keputusan menggunakan metode SAW, logika *fuzzy*, dan tabel keputusan. | Aktif |
| v1.2 | Penyusunan dokumentasi pengelolaan layanan analitik yang mencakup katalog layanan, rancangan SLA/OLA, prosedur dukungan, dan CSI Register. | Aktif |

### 5.2 Pengendalian Perubahan

Perubahan pada layanan analitik perlu memperhatikan beberapa hal berikut:

1. Mengidentifikasi komponen yang akan diubah, seperti data, model prediksi, parameter, atau metode pendukung keputusan.
2. Memeriksa alasan perubahan dan dampaknya terhadap hasil analisis.
3. Melakukan pengujian terhadap komponen yang mengalami perubahan.
4. Mencatat versi, deskripsi perubahan, dan hasil pemeriksaan.
5. Menggunakan versi yang telah diperiksa pada alur layanan utama.

Pengendalian tersebut bertujuan menjaga keterlacakan perubahan dan mengurangi risiko penggunaan komponen yang belum diperiksa.

## 6. Service Desk: Penanganan Insiden dan Permintaan Layanan

Bagian ini menjelaskan rancangan prosedur dukungan layanan untuk membantu admin dan tim pengembang menangani kendala maupun permintaan terkait dashboard. Prosedur ini merupakan rancangan alur dukungan proyek, bukan klaim bahwa aplikasi telah memiliki sistem tiket atau service desk khusus.

### 6.1 Insiden (*Incident*)

Insiden merupakan gangguan yang menyebabkan layanan tidak berjalan sebagaimana mestinya. Contoh insiden pada dashboard Starbud meliputi:

- Dashboard gagal memuat data dari Supabase PostgreSQL.
- Halaman atau komponen visualisasi tidak berhasil ditampilkan.
- Proses unggah data mengalami kegagalan.
- Data yang ditampilkan tidak sesuai dengan data yang tersimpan.
- Terjadi kesalahan konfigurasi pada modul analitik atau model prediksi.

Penanganan insiden difokuskan pada pemulihan fungsi layanan dan pemeriksaan penyebab gangguan.

### 6.2 Permintaan Layanan (*Service Request*)

Permintaan layanan merupakan permintaan rutin dari pengguna yang tidak selalu disebabkan oleh gangguan sistem. Contohnya:

- Permintaan pembaruan data untuk periode terbaru.
- Permintaan pembaruan hasil prediksi setelah data baru tersedia.
- Permintaan pemeriksaan hasil analisis atau data historis.
- Permintaan penyesuaian tingkat layanan (*service level*) porsi siap untuk kebutuhan operasional.

### 6.3 Alur Penanganan Insiden dan Permintaan Layanan

Alur penanganan dirancang melalui tahapan berikut:

<img width="1056" height="2178" alt="mermaid-diagram (6)" src="https://github.com/user-attachments/assets/129e2a19-2909-4cef-a7a0-4194cedb6775" />

## 7. Continual Service Improvement (CSI) Register

<img width="1018" height="1818" alt="mermaid-diagram (7)" src="https://github.com/user-attachments/assets/0a7c5e24-9a7b-4ebc-853c-f80d4468a898" />

### 7.1 Daftar Peningkatan Layanan

| ID | Kondisi / Evaluasi Saat Ini | Tindakan Peningkatan Berkelanjutan | Target Evaluasi |
|---|---|---|---|
| CSI-01 | Data latih dan uji masih menggunakan data simulasi selama 10 bulan, yaitu Januari–Oktober 2026. | Melakukan pelatihan ulang dan evaluasi model secara berkala setelah data operasional riil terkumpul dalam periode yang lebih panjang. | Membandingkan metrik evaluasi model pada periode data terbaru. |
| CSI-02 | Permintaan unit per menu memiliki variasi harian yang tinggi. | Meninjau kembali pilihan tingkat layanan (*service level*) porsi siap berdasarkan pola permintaan dan kebutuhan operasional. | Menjaga keseimbangan antara tingkat pemenuhan stok (*fill rate*) dan jumlah sisa unit. |
| CSI-03 | Ekstrapolasi tren lebih dari 30 hari berpotensi menurunkan akurasi hasil prediksi. | Mempertahankan pembaruan data secara berkala dan menampilkan peringatan otomatis ketika rentang prediksi melebihi 30 hari dari data terakhir. | Mengurangi risiko penggunaan hasil prediksi yang sudah kurang relevan dengan kondisi terbaru. |

### 7.2 Mekanisme Evaluasi Peningkatan

Evaluasi terhadap tindakan peningkatan dilakukan dengan memperhatikan beberapa aspek berikut:

1. **Relevansi data:** memeriksa ketersediaan dan kualitas data terbaru yang digunakan untuk analisis dan pemodelan.
2. **Kinerja model:** membandingkan hasil evaluasi model menggunakan metrik yang sesuai dengan jenis prediksi.
3. **Kesesuaian hasil analitik:** meninjau apakah keluaran analisis dan prediksi masih relevan dengan kebutuhan operasional Starbud.
4. **Fungsionalitas layanan:** memeriksa apakah fitur dashboard berjalan sesuai dengan kebutuhan pengguna.
5. **Tindak lanjut:** mendokumentasikan hasil evaluasi dan menentukan kebutuhan perubahan atau peningkatan berikutnya.

CSI Register dapat diperbarui apabila ditemukan keterbatasan baru atau terdapat perubahan kebutuhan layanan.

## 8. Evaluasi Pengelolaan Layanan

Evaluasi dilakukan untuk meninjau kesesuaian layanan yang dikembangkan dengan kebutuhan pengguna dan ruang lingkup proyek.

| Aspek Evaluasi | Indikator | Hasil / Bukti |
|---|---|---|
| Nilai Layanan | Layanan menyediakan informasi yang mendukung pemantauan penjualan dan kebutuhan operasional. | Dashboard menyediakan analisis produk, penjualan, dan hasil prediksi. |
| Katalog Layanan | Jenis layanan, pengguna, dan cakupan fitur terdokumentasi. | Tersedia katalog layanan pada dokumentasi ini. |
| Pembagian Tanggung Jawab | Tanggung jawab pengembangan komponen layanan dibedakan berdasarkan bidang pekerjaan. | Tersedia rancangan OLA untuk tim Data Science dan Full-Stack / Basis Data. |
| Pengelolaan Perubahan | Perubahan komponen analitik memiliki catatan versi dan deskripsi. | Tersedia catatan versi dan perubahan pada dokumentasi. |
| Dukungan Layanan | Terdapat rancangan penanganan insiden dan permintaan layanan. | Tersedia prosedur penanganan pada bagian Service Desk. |
| Peningkatan Layanan | Keterbatasan dan peluang peningkatan layanan terdokumentasi. | Tersedia CSI Register beserta target evaluasi. |

Hasil evaluasi tersebut menunjukkan bahwa pengelolaan layanan analitik telah dirancang dengan memperhatikan kebutuhan pengguna, pembagian tanggung jawab, pengendalian perubahan, dukungan layanan, dan peningkatan berkelanjutan. Penerapan praktik manajemen layanan disesuaikan dengan skala dan kondisi proyek capstone.


Penerapan prinsip ITIL dalam proyek ini disesuaikan dengan ruang lingkup pengembangan dan kebutuhan operasional Starbud. Dokumentasi dapat dikembangkan lebih lanjut apabila layanan telah digunakan secara operasional, terutama dalam pengukuran ketersediaan layanan, pencatatan insiden aktual, evaluasi pencapaian SLA, dan pembaruan CSI Register.
