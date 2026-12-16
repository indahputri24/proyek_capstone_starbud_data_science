## Manajemen Proyek Sistem Informasi

Dokumentasi pengelolaan bagian pekerjaan **Data Science & Dashboard Admin** dalam proyek kelompok **Capstone ASAH 2026 – Starbud** (digitalisasi UMKM warung kopi tradisional Starbud). Dalam struktur tim lintas jalur, tanggung jawab saya berfokus pada *workstream* **Data Science Specialist**, sementara pengembangan website profil UMKM, *AI Chatbot*, dan fitur *AI Full-Stack* dikerjakan oleh anggota tim lain.

### 1. Piagam & Ruang Lingkup (*Workstream* Data Science)
- **Proyek Kelompok:** Digitalisasi UMKM Warung Kopi Tradisional Starbud (Studi Independen ASAH 2026).
- **Fokus Pekerjaan Individual:** Penyusunan Dataset Dummy, *Data Wrangling*, Analisis Data, Model Prediksi (*Forecasting*), dan Dashboard Admin Streamlit.
- **Pemangku Kepentingan:** Mitra UMKM Starbud, rekan satu tim lintas *learning path* (*AI Full-Stack*), dan Dosen Pembimbing / Mentor ASAH 2026.
- **Ruang Lingkup Pekerjaan Saya (*In-Scope*):**
  - Penyusunan dataset *dummy* penjualan dan stok yang sesuai konteks operasional Starbud.
  - *Data wrangling* (bersama tim), analisis produk/penjualan/persediaan, dan visualisasi *insight*.
  - Pengembangan model prediksi (*forecasting*) dan integrasi ke dashboard Streamlit (*Analisis Produk*, *Analisis Penjualan*, *Detail Data*, *Model Prediksi*) dengan basis data Supabase PostgreSQL.
- **Batas Luar Pekerjaan Saya (*Out-of-Scope*):** Pengembangan *Website Profil UMKM*, *AI Chatbot*, dan arsitektur *full-stack* di luar modul dashboard Data Science.

### Work Breakdown Structure (WBS) — Jalur Data Science

| Kode WBS | Paket Kerja | Rincian Aktivitas | Masukan | Keluaran | Ketergantungan |
|---|---|---|---|---|---|
| **DS-1.0** | Pemahaman Kebutuhan Analitik | Diskusi operasional harian & kebutuhan stok bersama pengelola Starbud | Informasi operasional UMKM Starbud | Rumusan target prediksi (omzet, transaksi, unit, hari ramai, & porsi siap) | - |
| **DS-2.0** | Penyiapan & Pembersihan Data | Ekstraksi data dari Supabase PostgreSQL, agregasi harian/per menu, & filter menu aktif (≥ 100 hari terjual) | Data simulasi historis (Jan–Okt 2026) | Dataset harian dan per menu siap latih | DS-1.0 |
| **DS-3.0** | Pemodelan & Evaluasi Prediksi | Pelatihan model Ridge Regression, Logistic Regression, & Regresi Poisson dengan fitur kalender + tren | Dataset bersih (DS-2.0) | Model tervalidasi (*rolling-origin* Jul–Sep & uji Okt 2026) | DS-2.0 |
| **DS-4.0** | Aturan Pendukung Keputusan | Perhitungan peringkat prioritas menu (SAW), klasifikasi level permintaan (*fuzzy*), & tabel keputusan *par stok* | Keluaran prediksi & parameter bisnis | Rekomendasi prioritas menu dan saran porsi siap | DS-3.0 |
| **DS-5.0** | Ekspor & Integrasi Dashboard | Pembentukan struktur keluaran JSON, penambahan peringatan horizon > 30 hari, & integrasi ke *dashboard* admin Streamlit | Hasil prediksi & aturan keputusan (DS-4.0) | Berkas keluaran JSON & tampilan analitik pada *dashboard* admin | DS-4.0 |

### 3. Sumber Daya, Kualitas, & Risiko Teknis
- **Sumber Daya & *Tools*:** Python, `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`, SQL, PostgreSQL/Supabase, Streamlit, Google Colab, dan Git/GitHub.
- **Manajemen Kualitas Data & Dashboard:** Pemeriksaan duplikasi, *missing values*, konsistensi format dan identitas produk/bahan sebelum analisis dan pemodelan; serta pembatasan akses dashboard khusus untuk admin.
- **Risiko & Mitigasi:**
  - *Keterbatasan catatan transaksi aktual UMKM tradisional:* Dimitigasi dengan menyusun dataset *dummy* yang representatif terhadap karakter operasional Starbud (dan menyatakannya secara transparan sebagai data simulasi).
  - *Ketergantungan antar-anggota tim:* Dipisahkan dengan pembagian modul yang jelas antara jalur *Data Science* dan jalur *AI Full-Stack*.

## Manajemen layanan TI

Bagian ini merangkum pengelolaan layanan analitik dan *dashboard* admin Warkop Starbud dari sudut pandang Manajemen Layanan Teknologi Informasi (mengacu pada prinsip ITIL secara proporsional untuk skala proyek capstone).

### 1. Nilai layanan & katalog layanan

Layanan ini membantu pengelola/admin Warkop Starbud membaca kondisi penjualan, memperkirakan kebutuhan harian, serta menyusun prioritas menu dan penyiapan stok (*par stok*).

| Layanan | Pengguna | Cakupan Utama |
|---|---|---|
| Analisis Produk & Penjualan | Admin / Pengelola Starbud | Ringkasan penjualan, tren waktu, dan performa menu |
| Prediksi Omzet, Ramai & Porsi Siap | Admin / Pengelola Starbud | Prakiraan harian, peluang hari ramai, rekomendasi porsi siap, dan saran keputusan |
| Detail Data & Validasi | Admin / Analis Data | Peninjauan data historis dan status peringatan rentang prediksi |
| Dokumentasi & Dukungan Analitik | Admin / Tim Pengembang | Katalog layanan, SLA/OLA, alur insiden/permintaan, catatan rilis, dan CSI register |

### 2. SLA dan OLA

- **SLA Pembaruan Data & Model:** Pembaruan dilakukan secara berkala ketika data baru tersedia (misalnya bulanan), disertai peringatan otomatis bila rentang prediksi melebihi 30 hari dari data terakhir.
- **SLA Penanganan Kendala:** Respons awal atas laporan kendala ditargetkan maksimal 1x24 jam pada masa dukungan proyek.
- **OLA (Pembagian Peran Internal):**
  - *Data Science:* menyiapkan data, melatih dan mengevaluasi model prediksi, menjalankan modul keputusan, serta mengekspor keluaran.
  - *Full-Stack / Basis Data:* menghubungkan antarmuka aplikasi dengan basis data Supabase PostgreSQL dan menampilkan keluaran ke pengguna.

### 3. Manajemen perubahan, rilis, dan konfigurasi

Setiap perubahan signifikan pada fitur model, ambang kelayakan menu, modul keputusan, atau struktur keluaran dicatat versinya sebelum digunakan pada alur utama agar mudah ditelusuri bila terjadi perbedaan hasil.

| Versi | Perubahan / Konfigurasi | Status |
|---|---|---|
| v1.0 | Model peramalan kalender + tren, evaluasi *rolling-origin* (Jul–Sep) & uji (Okt 2026) | Aktif |
| v1.1 | Penambahan modul pendukung keputusan (SAW, logika *fuzzy*, tabel keputusan) | Aktif |
| v1.2 | Dokumentasi tata kelola layanan analitik (katalog layanan, SLA/OLA, service desk, CSI register) | Aktif |

### 4. Service desk (insiden dan permintaan layanan)

- **Insiden (*Incident*):** Gangguan yang menghambat layanan berjalan normal, seperti gagal memuat data dari basis data, tampilan gagal dimuat, atau munculnya peringatan batas horizon prediksi. Penanganannya fokus pada pemulihan fungsi serta pengecekan sumber data dan konfigurasi.
- **Permintaan Layanan (*Service Request*):** Permintaan rutin atau penyesuaian konfigurasi, seperti pembaruan prediksi untuk periode baru atau penyesuaian tingkat layanan (*service level*) porsi siap.

### 5. Continual Service Improvement (CSI) register

| ID | Kondisi / Evaluasi Saat Ini | Tindakan Peningkatan Berkelanjutan | Target Evaluasi |
|---|---|---|---|
| CSI-01 | Data latih/uji masih berupa data simulasi 10 bulan (Jan–Okt 2026) | Melakukan pelatihan ulang model secara berkala setelah data operasional riil terkumpul lebih panjang | Perbandingan metrik evaluasi pada periode data terbaru |
| CSI-02 | Permintaan unit per menu memiliki variasi harian yang tinggi | Meninjau ulang pilihan tingkat layanan (*service level*) porsi siap berdasarkan kebutuhan operasional | Keseimbangan tingkat pemenuhan stok (*fill rate*) dan sisa unit |
| CSI-03 | Ekstrapolasi tren > 30 hari berpotensi menurunkan akurasi | Menjaga pembaruan rutin dan menampilkan peringatan otomatis saat melebihi 30 hari | Pengurangan risiko penggunaan prediksi kedaluwarsa |

## Tata kelola TI

Bagian ini merangkum penyelarasan tujuan operasional UMKM Warkop Starbud dengan kontrol analitik dan layanan *dashboard* (ditinjau secara proporsional menggunakan sudut pandang kerangka kerja COBIT 2019 untuk skala proyek capstone).

### 1. Pemangku kepentingan & penyelarasan tujuan (*goal cascade*)

- **Pemangku Kepentingan:** Pengelola UMKM Starbud (penentu arah kebutuhan usaha & pengguna utama), Tim Pengembang (*Data Science* & *Full-Stack* sebagai pelaksana teknis), serta Mentor Capstone ASAH 2026.
- **Penyelarasan Tujuan:** Kebutuhan pengelola Starbud untuk memantau tren penjualan dan menekan risiko kelebihan maupun kekurangan stok diterjemahkan menjadi sasaran analitik (prediksi omzet, transaksi, unit harian, peluang hari ramai, serta rekomendasi porsi siap per menu) dengan mempertimbangkan skala usaha kecil dan keterbatasan data historis simulasi 10 bulan (Jan–Okt 2026) sebagai batasan desain.

### 2. Pemetaan kontrol & rekomendasi domain COBIT 2019

| Domain COBIT 2019 | Penerapan Saat Ini pada Proyek Starbud | Rekomendasi Tata Kelola Lanjutan |
|---|---|---|
| **EDM** (*Evaluate, Direct, Monitor*) | Penetapan batasan keandalan prediksi melalui peringatan otomatis saat rentang prediksi melebihi 30 hari dari data terakhir. | Pengelola meninjau kesesuaian rekomendasi stok dengan kondisi lapangan secara berkala sebelum mengambil keputusan pembelian bahan. |
| **APO** (*Align, Plan, Organize*) | Pembagian peran yang jelas antara jalur *Data Science* (data, model, aturan keputusan) dan *Full-Stack* (aplikasi & basis data Supabase). | Penetapan penanggung jawab tunggal di pihak pengelola Starbud untuk pengelolaan akun admin dan pembaruan data pascaproyek. |
| **BAI** (*Build, Acquire, Implement*) | Penyaringan menu aktif ($\ge 100$ hari terjual) serta pencatatan versi setiap perubahan model dan aturan keputusan sebelum diterapkan. | Dokumentasi singkat setiap kali dilakukan pembaruan ambang kelayakan menu atau penyesuaian bobot keputusan. |
| **DSS** (*Deliver, Service, Support*) | Pembatasan akses fitur unggah dan pengelolaan analitik melalui autentikasi admin pada *dashboard* Streamlit serta alur penanganan kendala. | Cadangan (*backup*) berkala data transaksi pada Supabase PostgreSQL dan prosedur pembaruan data bulanan yang terjadwal. |
| **MEA** (*Monitor, Evaluate, Assess*) | Evaluasi performa model secara *out-of-sample* (MAE, WAPE, $R^2$, AUC, *Brier score*) serta simulasi tingkat pemenuhan stok (*fill rate*). | Pelatihan ulang (*retraining*) model secara berkala setelah data transaksi riil Starbud terkumpul lebih panjang. |
