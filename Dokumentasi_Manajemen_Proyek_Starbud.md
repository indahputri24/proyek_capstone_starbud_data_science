# Dokumentasi Manajemen Proyek Sistem Informasi
## Capstone ASAH 2026 – Starbud

Dokumentasi ini menjelaskan penerapan prinsip Manajemen Proyek Sistem Informasi dalam pengelolaan *workstream* Data Science pada proyek Capstone ASAH 2026 – Starbud. Proyek berfokus pada pengembangan sistem analisis penjualan dan pendukung keputusan persediaan untuk UMKM warung kopi tradisional Starbud.

Dokumentasi mencakup identifikasi proyek, pemangku kepentingan, ruang lingkup pekerjaan, Work Breakdown Structure (WBS), tahapan pelaksanaan, pengelolaan sumber daya, risiko, kualitas, komunikasi, serta pengendalian perubahan.

---

## 1. Identitas Proyek

| Komponen | Keterangan |
|---|---|
| Nama Proyek | Digitalisasi UMKM Warung Kopi Tradisional Starbud |
| Program | Capstone ASAH 2026 – Studi Independen |
| Mitra | UMKM Warung Kopi Starbud |
| Bidang Pekerjaan | Data Science & Dashboard Admin |
| Peran Individual | Data Science Specialist |
| Periode Data | Januari–Oktober 2026 |
| Jenis Data | Data simulasi (*dummy*) |
| Teknologi Utama | Python, PostgreSQL/Supabase, Streamlit |
| Repositori | GitHub |

### 1.1 Latar Belakang

Starbud merupakan UMKM warung kopi tradisional yang menjalankan kegiatan penjualan dan pengelolaan persediaan secara sederhana. Informasi penjualan dapat dimanfaatkan untuk membantu pengelola memahami pola permintaan, mengetahui performa produk, serta memperkirakan kebutuhan operasional.

Melalui proyek Capstone ASAH 2026, dikembangkan sistem digitalisasi UMKM yang mencakup website profil, AI Chatbot, dan dashboard analitik. Pada bagian Data Science, pengembangan difokuskan pada pengolahan data penjualan, analisis produk dan penjualan, pemodelan prediksi, serta penyajian hasil analisis melalui dashboard admin berbasis Streamlit.

### 1.2 Tujuan Proyek

1. Menyiapkan dataset penjualan dan stok yang sesuai dengan konteks operasional Starbud.
2. Melakukan pengolahan dan analisis data untuk memperoleh informasi mengenai pola penjualan dan performa produk.
3. Mengembangkan model prediksi untuk memperkirakan omzet, transaksi, jumlah unit, peluang hari ramai, dan kebutuhan porsi per menu.
4. Menerapkan metode pendukung keputusan untuk membantu penentuan prioritas menu dan penyiapan stok.
5. Mengintegrasikan hasil analisis dan pemodelan ke dalam dashboard admin.
6. Menyediakan informasi analitik yang dapat digunakan sebagai bahan pertimbangan pengelola Starbud.

---

## 2. Organisasi dan Pemangku Kepentingan Proyek

### 2.1 Pemangku Kepentingan

| Pemangku Kepentingan | Peran dan Tanggung Jawab |
|---|---|
| Pengelola UMKM Starbud | Menyampaikan kebutuhan operasional dan memberikan informasi mengenai proses bisnis UMKM. |
| Tim Data Science | Menyiapkan dan mengolah data, melakukan analisis, mengembangkan model prediksi, serta menyediakan hasil analitik. |
| Tim AI Full-Stack | Mengembangkan website, AI Chatbot, dan komponen aplikasi serta mengintegrasikan layanan dengan basis data. |
| Dosen Pembimbing/Mentor ASAH 2026 | Memberikan arahan, pendampingan, dan evaluasi selama pelaksanaan proyek. |

### 2.2 Struktur Organisasi Proyek

Proyek dilaksanakan melalui kolaborasi tim lintas *learning path*. Pengelola UMKM berperan sebagai pihak yang memberikan kebutuhan bisnis, tim pengembang menjalankan pekerjaan teknis sesuai bidang masing-masing, sedangkan mentor memberikan arahan dan evaluasi.

Struktur tanggung jawab pada *workstream* Data Science dibagi sebagai berikut:

- **Pengelola Starbud:** memberikan informasi dan kebutuhan analitik.
- **Data Science Specialist:** bertanggung jawab atas penyiapan dataset, *data wrangling*, analisis, pemodelan prediksi, metode pendukung keputusan, dan dashboard analitik.
- **Tim AI Full-Stack:** menangani pengembangan website profil UMKM, AI Chatbot, dan integrasi aplikasi di luar modul Data Science.
- **Mentor:** memberikan pendampingan dan evaluasi terhadap perkembangan proyek.

### 2.3 Pendekatan Sistem

Pengembangan sistem analitik Starbud menggunakan pendekatan sistem yang menghubungkan kebutuhan bisnis, proses organisasi, dan teknologi.

| Lingkup | Penjelasan |
|---|---|
| Bisnis | Kebutuhan pengelola untuk memahami penjualan, performa menu, dan kebutuhan persediaan. |
| Organisasi | Pembagian tanggung jawab antara pengelola UMKM, tim Data Science, tim AI Full-Stack, dan mentor. |
| Teknologi | Pemanfaatan Python, PostgreSQL/Supabase, model prediksi, dan Streamlit untuk menghasilkan informasi analitik. |

Alur sistem terdiri atas masukan berupa data penjualan dan stok, proses pengolahan serta pemodelan, keluaran berupa analisis dan prediksi, kemudian evaluasi hasil sebagai bahan perbaikan.

---

## 3. Siklus Hidup dan Ruang Lingkup Proyek

### 3.1 Siklus Hidup Proyek

Pelaksanaan *workstream* Data Science mengikuti tahapan pengelolaan proyek berikut:

| Tahap | Aktivitas |
|---|---|
| Inisiasi | Memahami kebutuhan operasional Starbud dan menentukan fokus pekerjaan Data Science. |
| Perencanaan | Menentukan ruang lingkup, membagi paket pekerjaan, menyusun WBS, dan mengidentifikasi kebutuhan sumber daya. |
| Pelaksanaan | Menyiapkan data, melakukan analisis, mengembangkan model prediksi, dan membangun dashboard. |
| Pemantauan dan Pengendalian | Melakukan evaluasi perkembangan melalui checkpoint, konsultasi, pengujian, dan penyesuaian pekerjaan. |
| Penutupan | Menyelesaikan dokumentasi, mengevaluasi hasil, dan menyusun laporan akhir proyek. |

### 3.2 Ruang Lingkup Pekerjaan

**In-Scope**

Pekerjaan yang termasuk dalam tanggung jawab *workstream* Data Science meliputi:

1. Penyusunan dataset simulasi penjualan dan stok.
2. *Data wrangling* dan pemeriksaan kualitas data.
3. Analisis produk, penjualan, dan persediaan.
4. Visualisasi data dan penyusunan *insight*.
5. Pengembangan dan evaluasi model prediksi.
6. Penerapan metode pendukung keputusan.
7. Pengembangan dashboard analitik berbasis Streamlit.
8. Integrasi dashboard dengan basis data Supabase PostgreSQL.
9. Dokumentasi dan pengujian modul Data Science.

**Out-of-Scope**

Pekerjaan yang berada di luar tanggung jawab individual Data Science meliputi:

1. Pengembangan website profil UMKM Starbud.
2. Pengembangan AI Chatbot.
3. Pengembangan fitur AI Full-Stack.
4. Pengelolaan arsitektur aplikasi di luar modul dashboard Data Science.

---

## 4. Project Charter

Piagam proyek digunakan untuk mendokumentasikan tujuan, ruang lingkup, pemangku kepentingan, dan batasan pekerjaan sebagai dasar pelaksanaan *workstream* Data Science.

| Komponen | Deskripsi |
|---|---|
| Nama Proyek | Sistem Analisis Penjualan dan Pendukung Keputusan Starbud |
| Latar Belakang | Kebutuhan informasi analitik untuk memahami pola penjualan dan membantu pengelolaan persediaan UMKM. |
| Tujuan | Menghasilkan analisis, prediksi, dan informasi pendukung keputusan melalui dashboard admin. |
| Ruang Lingkup | Penyiapan data, analisis, pemodelan prediksi, metode keputusan, dan dashboard. |
| Luaran | Dataset olahan, notebook analisis, model prediksi, modul keputusan, dashboard, dan dokumentasi. |
| Pemangku Kepentingan | Pengelola Starbud, tim Data Science, tim AI Full-Stack, dan mentor. |
| Asumsi | Dataset simulasi disusun untuk merepresentasikan konteks operasional Starbud. |
| Kendala | Keterbatasan data transaksi aktual dan ketergantungan integrasi dengan komponen aplikasi lainnya. |
| Kriteria Keberhasilan | Analisis dapat ditampilkan, model berhasil dievaluasi, modul keputusan berjalan, dan dashboard dapat menyajikan informasi sesuai fungsinya. |

### 4.1 Manajemen Integrasi

Integrasi pekerjaan Data Science dilakukan melalui penyelarasan kebutuhan data, struktur keluaran model, dan kebutuhan dashboard. Hasil pemodelan disiapkan dalam format yang dapat digunakan oleh modul dashboard, sedangkan koordinasi dengan tim AI Full-Stack dilakukan untuk menyesuaikan kebutuhan integrasi aplikasi dan basis data.

Dokumentasi kode, struktur proyek, serta perubahan pekerjaan digunakan untuk membantu menjaga konsistensi antarbagian.

---

## 5. Work Breakdown Structure (WBS)

WBS digunakan untuk menguraikan pekerjaan Data Science menjadi paket-paket aktivitas yang lebih terstruktur sehingga proses pelaksanaan dan pemantauan dapat dilakukan secara sistematis.

| Kode WBS | Paket Kerja | Rincian Aktivitas | Masukan | Keluaran | Ketergantungan |
|---|---|---|---|---|---|
| DS-1.0 | Pemahaman Kebutuhan Analitik | Identifikasi kebutuhan operasional dan kebutuhan informasi penjualan serta stok. | Informasi operasional Starbud | Rumusan kebutuhan analitik dan target prediksi | - |
| DS-2.0 | Penyiapan dan Pembersihan Data | Penyusunan dataset, pemeriksaan duplikasi, *missing values*, konsistensi format, dan pengolahan data. | Dataset simulasi penjualan dan stok | Dataset siap analisis dan pemodelan | DS-1.0 |
| DS-3.0 | Analisis Data | Analisis produk, penjualan, tren, dan visualisasi *insight*. | Dataset hasil pengolahan | Hasil analisis dan visualisasi | DS-2.0 |
| DS-4.0 | Pemodelan Prediksi | *Feature engineering*, pelatihan model, dan evaluasi prediksi. | Dataset siap latih | Model prediksi tervalidasi | DS-2.0 |
| DS-5.0 | Metode Pendukung Keputusan | Penerapan SAW, logika *fuzzy*, dan tabel keputusan. | Hasil prediksi dan parameter bisnis | Prioritas menu dan saran porsi siap | DS-4.0 |
| DS-6.0 | Pengembangan Dashboard | Implementasi fitur analisis produk, analisis penjualan, detail data, dan model prediksi. | Hasil analisis dan model | Dashboard admin berbasis Streamlit | DS-3.0, DS-5.0 |
| DS-7.0 | Integrasi dan Pengujian | Integrasi dengan Supabase PostgreSQL dan pengujian fungsi dashboard. | Dashboard dan basis data | Modul dashboard yang terintegrasi dan teruji | DS-6.0 |
| DS-8.0 | Dokumentasi dan Evaluasi | Penyusunan dokumentasi, evaluasi pekerjaan, dan laporan. | Hasil pelaksanaan proyek | Dokumentasi dan laporan akhir | DS-7.0 |

---

## 6. Jadwal dan Ketergantungan Aktivitas

### 6.1 Urutan Pelaksanaan

Urutan pekerjaan disusun berdasarkan ketergantungan antaraktivitas. Penyiapan data menjadi dasar analisis dan pemodelan, sedangkan hasil analisis dan prediksi menjadi masukan bagi pengembangan dashboard.

| Urutan | Aktivitas | Ketergantungan |
|---|---|---|
| 1 | Pemahaman kebutuhan analitik | - |
| 2 | Penyiapan dan pembersihan data | Pemahaman kebutuhan |
| 3 | Analisis data dan visualisasi | Penyiapan data |
| 4 | Pengembangan model prediksi | Penyiapan data |
| 5 | Penerapan metode keputusan | Model prediksi |
| 6 | Pengembangan dashboard | Analisis dan metode keputusan |
| 7 | Integrasi dan pengujian | Pengembangan dashboard |
| 8 | Dokumentasi dan evaluasi | Penyelesaian pekerjaan |

### 6.2 Timeline Proyek

Pelaksanaan proyek mengikuti timeline kegiatan Capstone ASAH 2026 dan pembagian pekerjaan tim.

<img width="1056" height="1230" alt="image" src="https://github.com/user-attachments/assets/112125f7-4a4e-4600-9fe8-6aaf8c65e17f" />

---

## 7. Pengelolaan Sumber Daya

### 7.1 Sumber Daya Manusia

| Pihak | Tanggung Jawab |
|---|---|
| Data Science Specialist | Penyiapan data, analisis, pemodelan, metode keputusan, dan dashboard analitik. |
| Tim AI Full-Stack | Pengembangan website, AI Chatbot, dan integrasi aplikasi di luar modul Data Science. |
| Pengelola Starbud | Penyedia informasi kebutuhan operasional dan masukan terhadap hasil proyek. |
| Mentor ASAH 2026 | Pendampingan dan evaluasi perkembangan proyek. |

### 7.2 Perangkat dan Teknologi

| Perangkat/Tools | Fungsi |
|---|---|
| Laptop | Perangkat utama pelaksanaan pekerjaan. |
| Python | Pengolahan data dan pengembangan model. |
| Pandas dan NumPy | Manipulasi serta pengolahan dataset. |
| Matplotlib dan Seaborn | Visualisasi data. |
| Scikit-learn | Pelatihan dan evaluasi model machine learning. |
| SQL | Pengelolaan dan pengambilan data. |
| PostgreSQL/Supabase | Penyimpanan dan pengelolaan basis data. |
| Streamlit | Pengembangan dashboard analitik. |
| Google Colab | Lingkungan pengembangan dan eksperimen data science. |
| Git dan GitHub | Pengelolaan versi kode dan dokumentasi proyek. |

### 7.3 Pengelolaan Biaya

Selama pelaksanaan proyek Capstone ASAH 2026 – Starbud, tidak terdapat pengeluaran biaya khusus karena pengembangan memanfaatkan perangkat pribadi serta layanan dan perangkat lunak yang tersedia secara gratis. Dengan demikian, pelaksanaan proyek pada tahap pengembangan tidak memerlukan anggaran operasional khusus.

Namun, apabila sistem diterapkan dan digunakan secara berkelanjutan oleh Starbud, terdapat potensi biaya tambahan, terutama untuk kebutuhan hosting aplikasi, penyimpanan dan pengelolaan basis data, serta pemeliharaan sistem.

| Komponen | Kondisi Selama Pengembangan | Potensi Biaya Penerapan |
|---|---|---|
| Perangkat keras | Menggunakan laptop pribadi | Tidak ada biaya tambahan jika perangkat yang tersedia tetap digunakan. |
| Perangkat lunak | Menggunakan Python dan pustaka *open-source* | Tidak ada biaya lisensi untuk perangkat lunak yang digunakan. |
| Google Colab | Menggunakan layanan gratis | Berpotensi berbayar apabila membutuhkan kapasitas komputasi tambahan. |
| Supabase | Menggunakan layanan gratis | Berpotensi berbayar apabila kebutuhan basis data melebihi batas paket gratis. |
| Hosting aplikasi | Belum menggunakan layanan hosting berbayar | Memerlukan biaya apabila aplikasi dipublikasikan menggunakan layanan hosting berbayar. |
| Internet | Menggunakan koneksi internet yang tersedia | Mengikuti biaya layanan internet yang digunakan. |

---

## 8. Manajemen Risiko dan Kualitas

### 8.1 Identifikasi Risiko

| ID | Risiko | Dampak | Mitigasi |
|---|---|---|---|
| R-01 | Data transaksi aktual UMKM terbatas. | Hasil analisis tidak dapat langsung menggambarkan kondisi transaksi aktual. | Menggunakan dataset simulasi dan menjelaskan keterbatasannya dalam dokumentasi. |
| R-02 | Terdapat duplikasi dan nilai kosong pada dataset. | Mengganggu proses analisis dan pemodelan. | Melakukan pemeriksaan kualitas data dan *data wrangling*. |
| R-03 | Format dan identitas produk tidak konsisten. | Menyebabkan kesalahan agregasi dan analisis. | Melakukan normalisasi identitas produk dan pemeriksaan format. |
| R-04 | Perubahan dataset selama pengerjaan. | Hasil analisis dan model dapat berbeda dari versi sebelumnya. | Memeriksa ulang hasil analisis dan memperbarui keluaran berdasarkan dataset terbaru. |
| R-05 | Ketergantungan integrasi dengan tim lain. | Menghambat penyelesaian dashboard. | Menentukan batas tanggung jawab dan menyelaraskan format keluaran data. |
| R-06 | Prediksi pada rentang waktu terlalu jauh memiliki ketidakpastian lebih tinggi. | Hasil prediksi berpotensi kurang relevan. | Menambahkan peringatan ketika rentang prediksi melebihi 30 hari dari data terakhir. |
| R-07 | Kesalahan fungsi dashboard. | Informasi tidak dapat ditampilkan atau digunakan sebagaimana mestinya. | Melakukan pengujian filter, tabel, unggah data, autentikasi, dan tampilan prediksi. |

### 8.2 Pengelolaan Kualitas Data

Pemeriksaan kualitas data dilakukan sebelum dataset digunakan untuk analisis dan pemodelan.

| Aspek | Pemeriksaan |
|---|---|
| Duplikasi | Memeriksa baris duplikat dan identitas transaksi. |
| Missing Values | Mengidentifikasi nilai kosong pada kolom yang digunakan. |
| Konsistensi Format | Memeriksa format tanggal, waktu, angka, dan kategori. |
| Identitas Produk | Memastikan identitas dan nama produk konsisten. |
| Kelayakan Data | Menyaring data yang tidak sesuai dengan kebutuhan analisis. |

### 8.3 Pengelolaan Kualitas Dashboard

Kualitas dashboard diperiksa melalui pengujian fungsi dan kesesuaian informasi yang ditampilkan.

| Aspek | Kriteria Pemeriksaan |
|---|---|
| Tampilan Analisis Produk | Informasi performa produk dapat ditampilkan sesuai data. |
| Tampilan Analisis Penjualan | Ringkasan dan tren penjualan dapat diakses. |
| Detail Data | Data historis dapat ditinjau oleh admin. |
| Model Prediksi | Hasil prediksi dapat ditampilkan sesuai keluaran model. |
| Unggah Data | Berkas diperiksa sebelum disimpan ke basis data. |
| Autentikasi | Fitur pengelolaan dibatasi untuk admin. |

---

## 9. Manajemen Komunikasi dan Koordinasi

Koordinasi dilakukan untuk menjaga kesesuaian pekerjaan Data Science dengan kebutuhan proyek secara keseluruhan.

| Pemangku Kepentingan | Informasi yang Dikoordinasikan | Media | Frekuensi |
|---|---|---|---|
| Pengelola Starbud | Kebutuhan operasional dan masukan terhadap sistem | Diskusi dan komunikasi proyek | Sesuai kebutuhan |
| Tim AI Full-Stack | Format data, integrasi dashboard, dan kebutuhan aplikasi | Komunikasi tim dan dokumentasi teknis | Sesuai kebutuhan |
| Mentor ASAH 2026 | Perkembangan, kendala, dan evaluasi pekerjaan | Checkpoint dan konsultasi | Sesuai jadwal program |
| Anggota tim Data Science | Pembagian aktivitas dan perkembangan pekerjaan | Diskusi dan koordinasi tim | Sesuai kebutuhan |

---

## 10. Pengendalian Perubahan

Pengendalian perubahan dilakukan untuk memastikan penyesuaian pekerjaan tidak menimbulkan ketidaksesuaian antara data, model, dan dashboard.

Setiap perubahan yang memengaruhi hasil pekerjaan perlu diperiksa dampaknya terhadap aktivitas lain. Perubahan kemudian diterapkan dengan memperbarui kode, data, konfigurasi, atau dokumentasi yang berkaitan.

### 10.1 Log Perubahan

| ID | Perubahan | Dampak terhadap Proyek | Status |
|---|---|---|---|
| CR-01 | Pembaruan dataset penjualan dan stok. | Memerlukan pemeriksaan ulang hasil pengolahan dan analisis. | Selesai |
| CR-02 | Penyesuaian proses *data wrangling*. | Mengubah struktur atau jumlah data yang digunakan. | Selesai |
| CR-03 | Penyesuaian model prediksi dan evaluasi. | Memengaruhi hasil prediksi dan keluaran model. | Selesai |
| CR-04 | Penyesuaian integrasi hasil prediksi ke dashboard. | Memerlukan penyesuaian format keluaran dan tampilan. | Selesai |
| CR-05 | Penyesuaian tampilan dan komponen dashboard. | Memengaruhi tata letak dan penyajian informasi. | Selesai |

*Seluruh perubahan telah diterapkan dan disesuaikan dengan kebutuhan pengembangan modul Data Science pada proyek Starbud.*

### 10.2 Pelaporan Perkembangan

Perkembangan proyek dipantau melalui checkpoint, konsultasi, dan evaluasi berkala. Pelaporan mencakup:

1. Aktivitas yang telah diselesaikan.
2. Pekerjaan yang sedang berlangsung.
3. Kendala yang ditemukan.
4. Penyesuaian pekerjaan yang diperlukan.
5. Rencana aktivitas berikutnya.

<img width="612" height="418" alt="image" src="https://github.com/user-attachments/assets/e5340f8f-512e-476d-bfc6-375eff088545" />

<img width="614" height="322" alt="image" src="https://github.com/user-attachments/assets/01540c28-cd23-4469-b905-f33839458a4a" />

<img width="612" height="314" alt="image" src="https://github.com/user-attachments/assets/63239d0d-8b98-4389-91f7-729d1888bcda" />

<img width="618" height="314" alt="image" src="https://github.com/user-attachments/assets/753912d9-30c9-4c09-b799-7a0dcc7ade01" />

---

## 11. Hasil dan Evaluasi Proyek

### 11.1 Luaran Proyek

Luaran dari *workstream* Data Science meliputi:

| No. | Luaran | Deskripsi |
|---|---|---|
| 1 | Dataset Penjualan dan Stok | Dataset simulasi yang disiapkan untuk kebutuhan analisis dan pemodelan. |
| 2 | Hasil Data Wrangling | Data yang telah diperiksa, dibersihkan, dan disiapkan untuk analisis. |
| 3 | Analisis Data | Informasi mengenai performa produk, tren penjualan, dan pola transaksi. |
| 4 | Model Prediksi | Model untuk memperkirakan omzet, transaksi, jumlah unit, peluang hari ramai, dan kebutuhan porsi. |
| 5 | Metode Pendukung Keputusan | Penerapan SAW, logika fuzzy, dan tabel keputusan. |
| 6 | Dashboard Admin | Aplikasi Streamlit yang menyediakan fitur analisis produk, analisis penjualan, detail data, model prediksi, dan unggah data. |
| 7 | Dokumentasi | Dokumentasi teknis, pengujian, dan pengelolaan proyek. |

### 11.2 Evaluasi Pelaksanaan

Evaluasi dilakukan dengan membandingkan hasil pekerjaan terhadap tujuan dan ruang lingkup yang telah ditetapkan.

| Aspek | Indikator Evaluasi | Hasil |
|---|---|---|
| Penyiapan Data | Dataset dapat digunakan untuk analisis dan pemodelan. | Dataset simulasi penjualan dan stok telah melalui proses data wrangling, termasuk pemeriksaan duplikasi, nilai kosong, konsistensi format, dan penyesuaian data agar siap digunakan. |
| Analisis Data | Hasil analisis dan visualisasi sesuai dengan data yang diolah. | Analisis dilakukan terhadap data penjualan dan produk untuk menghasilkan informasi mengenai performa produk, tren penjualan, serta pola transaksi yang disajikan melalui visualisasi. |
| Model Prediksi | Model berhasil dilatih dan dievaluasi. | Model Ridge Regression, Logistic Regression, dan Poisson Regression telah dikembangkan untuk menghasilkan prediksi omzet, transaksi, jumlah unit, peluang hari ramai, dan kebutuhan porsi menu. Evaluasi dilakukan menggunakan MAE, WAPE, dan R² sesuai jenis model. |
| Metode Keputusan | Metode dapat menghasilkan keluaran sesuai parameter yang ditetapkan. | Metode SAW, logika fuzzy, dan tabel keputusan diterapkan untuk menghasilkan informasi prioritas menu dan kebutuhan porsi sebagai pendukung pengambilan keputusan. |
| Dashboard | Fitur analisis dan prediksi dapat diakses sesuai fungsinya. | Dashboard admin berbasis Streamlit telah dikembangkan dengan fitur Analisis Produk, Analisis Penjualan, Detail Data, Model Prediksi, dan Unggah Data yang terintegrasi dengan Supabase PostgreSQL. |
| Dokumentasi | Dokumentasi proyek tersedia dan sesuai dengan hasil pelaksanaan. | Dokumentasi mencakup struktur pekerjaan, proses pengolahan data, analisis, pemodelan, pengembangan dashboard, serta pengelolaan proyek melalui repositori GitHub. |

### 11.3 Pelajaran dari Proyek

Beberapa hal yang menjadi pembelajaran selama pengelolaan pekerjaan Data Science:

1. Pembagian ruang lingkup pekerjaan membantu memperjelas tanggung jawab dalam tim lintas *learning path*.
2. WBS membantu menguraikan pekerjaan menjadi aktivitas yang lebih terstruktur.
3. Pemeriksaan kualitas data diperlukan sebelum melakukan analisis dan pemodelan.
4. Perubahan dataset perlu diikuti dengan pemeriksaan ulang hasil analisis dan prediksi.
5. Koordinasi antaranggota tim diperlukan agar keluaran Data Science dapat diintegrasikan dengan dashboard.
6. Pengujian dan dokumentasi membantu menjaga konsistensi hasil pekerjaan.

---

## 12. Penutup

Penerapan prinsip Manajemen Proyek Sistem Informasi pada *workstream* Data Science Capstone ASAH 2026 – Starbud dilakukan melalui identifikasi kebutuhan, penentuan ruang lingkup, penyusunan WBS, pengelolaan sumber daya, identifikasi risiko, koordinasi tim, serta pengendalian perubahan dan evaluasi pekerjaan.

Dokumentasi ini menjadi dasar penelusuran aktivitas dan hasil pekerjaan Data Science selama pengembangan sistem analitik Starbud. Seluruh informasi mengenai jadwal, biaya, status, dan perubahan perlu disesuaikan dengan bukti pelaksanaan aktual sebelum digunakan sebagai dokumentasi akhir proyek.
