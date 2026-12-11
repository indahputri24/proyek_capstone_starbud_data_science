# Proyek Capstone Data Science Starbud

## 1. Gambaran Umum Proyek

Proyek Capstone Data Science Starbud merupakan pengembangan solusi berbasis data untuk mendukung pengelolaan operasional dan pengambilan keputusan bisnis pada UMKM kedai kopi tradisional Starbud. Proyek ini mencakup rangkaian proses ilmu data, mulai dari pengolahan dan analisis data penjualan serta stok, penyediaan data berbasis AI, pemodelan prediktif menggunakan pembelajaran mesin, hingga pengembangan dasbor interaktif untuk menyajikan informasi dan wawasan bisnis secara lebih terstruktur.

## 2. Tujuan Proyek

- **Analisis Performa Bisnis:** Mengidentifikasi tren penjualan, produk terlaris, pola metode pembayaran, serta informasi terkait aktivitas operasional berdasarkan data yang tersedia.
- **Pengolahan dan Penyediaan Data:** Melakukan pengolahan, pembersihan, dan penyiapan data secara terstruktur agar dapat dimanfaatkan untuk kebutuhan analisis dan pengembangan AI.
- **Pemodelan Prediksi:** Mengembangkan model prediktif berdasarkan data yang tersedia untuk memperoleh estimasi dan mendukung perencanaan bisnis.
- **Visualisasi Interaktif:** Mengembangkan dasbor analitik untuk menyajikan informasi penjualan dan produk melalui visualisasi yang informatif sehingga memudahkan pemantauan dan pengambilan keputusan berbasis data.

## 3. Alur Pengerjaan Proyek
Alur pengerjaan proyek ini dibagi menjadi empat tahapan utama yang saling berkaitan:

1. **Analisis Data (`analisis_data/`)**
   Melakukan pemeriksaan kualitas data, pembersihan inkonsistensi, serta analisis eksploratif untuk memahami karakteristik data penjualan dan stok serta memperoleh informasi dan wawasan bisnis.
2. **Penyediaan Data AI (`penyediaan_data_ai/`)**
   Melakukan pengolahan, transformasi, dan penyiapan kumpulan data agar lebih terstruktur dan dapat dimanfaatkan untuk kebutuhan pengembangan AI maupun analisis lanjutan.
3. **Pemodelan Prediksi (`model_prediksi/`)**
   Melakukan persiapan data, pengembangan, pelatihan, dan evaluasi model prediktif sesuai dengan kebutuhan dan tujuan pemodelan.
4. **Dasbor Interaktif (`dashboard/`)**
   Mengembangkan aplikasi dasbor berbasis Streamlit untuk menyajikan hasil analisis produk dan penjualan melalui visualisasi interaktif serta informasi yang mendukung pemantauan bisnis.

## 4. Struktur Repository

```text
proyek_capstone_starbud_data_science/
│
├── README.md                               # Dokumentasi utama proyek
│
├── analisis_data/                          # Tahap 1: Pengolahan dan analisis data
│   ├── README.md                           # Dokumentasi proses dan hasil analisis
│   └── notebook_analisis_data.ipynb        # Notebook pengolahan dan eksplorasi data
│
├── penyediaan_data_ai/                     # Tahap 2: Penyediaan data untuk AI
│   ├── README.md                           # Dokumentasi alur penyediaan data
│   └── notebook_penyediaan_data_AI.ipynb   # Notebook pengolahan dan penyiapan data
│
├── model_prediksi/                         # Tahap 3: Pengembangan model prediksi
│   ├── README.md                           # Dokumentasi pengembangan dan evaluasi model
│   └── notebook_model_prediksi.ipynb       # Notebook eksperimen dan pemodelan
│
└── dashboard/                              # Tahap 4: Pengembangan dasbor interaktif
    ├── README.md                           # Panduan instalasi dan penggunaan dasbor
    ├── app.py                              # Kode utama aplikasi Streamlit
    ├── charts.py                           # Fungsi visualisasi data
    ├── cleaning.py                         # Proses pembersihan data
    ├── data_loader.py                      # Pemuatan data
    ├── db.py                               # Koneksi database
    ├── metrics.py                          # Perhitungan metrik analisis
    ├── theme.py                            # Pengaturan tampilan dasbor
    ├── akses.py                            # Pengaturan akses aplikasi
    └──  requirements.txt                    # Daftar dependensi Python
```


## 5. Tools & Technologies

- **Bahasa Pemrograman:** Python
- **Pengolahan dan Analisis Data:** Pandas, NumPy
- **Visualisasi Data:** Matplotlib, Seaborn, Plotly
- **AI dan Machine Learning:** Scikit-learn, Google Gemini API (jika digunakan)
- **Dashboard dan Aplikasi Web:** Streamlit, Next.js
- **Database:** PostgreSQL, Supabase
- **Lingkungan Pengembangan:** Google Colab, Jupyter Notebook, Visual Studio Code
- **Version Control:** Git dan GitHub

