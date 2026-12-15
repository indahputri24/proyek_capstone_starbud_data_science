## Manajemen Proyek Sistem Informasi

Dokumentasi pengelolaan proyek **Capstone Data Science Starbud** dari perspektif *learning path Data Science* yang mencakup seluruh fase mulai dari pengolahan data, pemodelan prediktif, modul pendukung keputusan (`spk.py`), hingga antarmuka dasbor interaktif (`dashboard/`).

### 1. Piagam & Ruang Lingkup Proyek
- **Nama Proyek:** Sistem Prediksi Operasional & Dashboard Pendukung Keputusan Warkop Starbud
- **Peran & Tanggung Jawab:** Mahasiswa Magang (*Data Science & Dashboard Developer*) — bertanggung jawab atas perencanaan proyek, pengolahan data (`analisis_data/`, `penyediaan_data_ai/`), pemodelan prediktif (`model_prediksi/`), modul keputusan (`spk.py`), desain antarmuka dasbor (`dashboard/`), pengujian *deployment*, serta dokumentasi.
- **Pemangku Kepentingan:** Pengelola/Mitra Warkop Starbud dan Dosen Pembimbing Magang.
- **Pendekatan Sistem:** Mengelola proyek secara terintegrasi dari hulu ke hilir: lapisan data & pemodelan *machine learning* $\rightarrow$ lapisan logika pendukung keputusan $\rightarrow$ lapisan visualisasi & antarmuka dasbor.
- **Ruang Lingkup (*In-Scope*):** Analisis & penyediaan data AI, pemodelan prediktif, modul keputusan (SAW, logika *fuzzy*, dan tabel keputusan), serta dasbor interaktif berbasis Streamlit.
- **Batas Luar (*Out-of-Scope*):** Integrasi mesin kasir (POS) *real-time* otomatis dan pencatatan pembukuan keuangan/pajak formal.

### 2. WBS, Jadwal (Gantt / CPM), & Jalur Kritis
| Kode | Aktivitas / Paket Pekerjaan | Prasyarat | Durasi | Jadwal | Jalur Kritis |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **WBS 1** | Inisiasi, wawancara mitra & penetapan lingkup | - | 1 minggu | Minggu 1 | Ya |
| **WBS 2** | Analisis data (`analisis_data/`) & penyediaan data AI (`penyediaan_data_ai/`) | WBS 1 | 1–2 minggu | Minggu 2–3 | Ya |
| **WBS 3** | Pengembangan & evaluasi model prediksi (`model_prediksi/`) | WBS 2 | 2 minggu | Minggu 4–5 | Ya |
| **WBS 4** | Pengembangan modul keputusan (`spk.py`) & integrasi dasbor (`app.py`, `metrics.py`, `charts.py`) | WBS 3 | 2 minggu | Minggu 6–7 | Ya |
| **WBS 5** | Perancangan tema (`theme.py`), navigasi anti-*glitch* & akses (`akses.py`) | WBS 3 | 1–2 minggu | Minggu 6–7 *(paralel)* | Tidak |
| **WBS 6** | Pengujian, perbaikan & *deployment* dasbor | WBS 4, WBS 5 | 1 minggu | Minggu 8 | Ya |
| **WBS 7** | Dokumentasi repositori (`README.md`), serah terima & laporan magang | WBS 6 | 1 minggu | Minggu 9 | Ya |

### 3. Estimasi Biaya & Sumber Daya
- **Sumber Daya Manusia (SDM):** 1 mahasiswa magang + diskusi & validasi bersama pengelola mitra.
- **Perangkat & *Tools*:** Laptop pengembangan, ekosistem Python (`pandas`, `numpy`, `scipy`, `scikit-learn`, `plotly`, `streamlit`), basis data/layanan terkait, serta Git/GitHub.
- **Biaya & Infrastruktur:** Menyesuaikan paket *free tier* / layanan yang digunakan pada tahap pengembangan dan uji coba sehingga efisien untuk skala UMKM.

### 4. Risiko, Kualitas, & Komunikasi Pemangku Kepentingan
- **Risiko & Mitigasi:**
  - *Kendala pemuatan model/data di lingkungan deployment:* Ditangani melalui pengecekan dependensi serta mekanisme *fallback* agar dasbor tetap dapat menampilkan informasi.
  - *Istilah teknis menyulitkan pengguna operasional:* Ditangani dengan bahasa saran/prioritas yang mudah dipahami serta peletakan rincian teknis di *expander*.
  - *Tombol navigasi tidak stabil saat re-render:* Ditangani melalui pengaturan *key* statis dan tata letak yang konsisten.
- **Manajemen Kualitas:** Memastikan alur data bersih, perhitungan prediksi & keputusan konsisten, serta tampilan dasbor rapi dan mudah dibaca.
- **Komunikasi:** Diskusi kebutuhan dengan pengelola mitra, pembaruan progres, serta pelaporan kepada dosen pembimbing.

### 5. Pengendalian Perubahan (*Change Control*) & Penutupan Proyek
- **CR-01:** Penambahan modul `spk.py` (metode SAW, logika *fuzzy*, dan tabel keputusan) untuk melengkapi dukungan keputusan operasional.
- **CR-02:** Penyederhanaan bahasa keluaran pada dasbor dan perbaikan stabilitas navigasi berdasarkan evaluasi penggunaan.
- **Penutupan Proyek:** Seluruh *notebook*, modul kode, dan dokumentasi repositori tersusun rapi, dasbor siap digunakan sebagai pendukung keputusan operasional, serta laporan akhir magang diselesaikan.
