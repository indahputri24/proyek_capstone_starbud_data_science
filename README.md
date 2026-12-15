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

### 2. WBS & Alur Pengerjaan (*Workstream* Data Science)
| Kode | Paket Pekerjaan | Keterangan / Keterlibatan | Prasyarat |
| :--- | :--- | :--- | :---: |
| **WBS 1** | Pemahaman konteks bisnis UMKM Starbud & penentuan lingkup data | Kolaborasi tim | - |
| **WBS 2** | Penyusunan dataset *dummy* penjualan & stok | Individual (Saya) | WBS 1 |
| **WBS 3** | *Data wrangling* & pembersihan data (`analisis_data/`, `penyediaan_data_ai/`) | Bersama anggota tim | WBS 2 |
| **WBS 4** | Analisis eksploratif, visualisasi & penyusunan *insight* bisnis | Bagian Data Science (Saya) | WBS 3 |
| **WBS 5** | Pengembangan & evaluasi model prediksi / *forecasting* (`model_prediksi/`) | Individual (Saya) | WBS 3 |
| **WBS 6** | Integrasi dashboard Streamlit & koneksi Supabase PostgreSQL (`dashboard/`) | Individual (Saya) | WBS 4, WBS 5 |
| **WBS 7** | Pengujian tampilan, penyusunan dokumentasi (`README.md`) & laporan | Individual & tim | WBS 6 |

### 3. Sumber Daya, Kualitas, & Risiko Teknis
- **Sumber Daya & *Tools*:** Python, `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`, SQL, PostgreSQL/Supabase, Streamlit, Google Colab, dan Git/GitHub.
- **Manajemen Kualitas Data & Dashboard:** Pemeriksaan duplikasi, *missing values*, konsistensi format dan identitas produk/bahan sebelum analisis dan pemodelan; serta pembatasan akses dashboard khusus untuk admin.
- **Risiko & Mitigasi:**
  - *Keterbatasan catatan transaksi aktual UMKM tradisional:* Dimitigasi dengan menyusun dataset *dummy* yang representatif terhadap karakter operasional Starbud (dan menyatakannya secara transparan sebagai data simulasi).
  - *Ketergantungan antar-anggota tim:* Dipisahkan dengan pembagian modul yang jelas antara jalur *Data Science* dan jalur *AI Full-Stack*.
