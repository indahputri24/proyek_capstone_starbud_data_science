# Analisis Data Produk dan Penjualan Starbud

Notebook ini menganalisis data penjualan dan stok warung kopi **Starbud** periode **1 Januari - 31 Oktober 2026** untuk membantu pemilik mengambil keputusan: menu mana yang diprioritaskan, kapan toko paling ramai, dan seberapa besar persiapan stok yang diperlukan.

> **Catatan penting:** data yang dipakai adalah **data simulasi (dummy)** untuk pengujian, bukan transaksi aktual Starbud. Temuan di bawah menggambarkan pola di dalam dataset ini, bukan kondisi bisnis yang sebenarnya.

## Pertanyaan bisnis

1. Sepuluh menu apa yang menyumbang omzet terbesar dan berapa persen kontribusinya terhadap total omzet?
2. Kategori mana yang menyumbang omzet terbesar, dan bagaimana perbandingan omzet minuman vs makanan tiap bulan?
3. Berapa selisih rata-rata omzet harian antara akhir pekan dan hari kerja, serta hari apa yang rata-rata omzetnya tertinggi?
4. Pada slot jam mana (pagi 06-10, siang 11-14, sore 15-17, malam 18-21) jumlah transaksi terbanyak, dan apakah berbeda antara hari kerja dan akhir pekan?
5. Sepuluh menu mana yang rata-rata dan simpangan baku unit terjualnya per hari paling tinggi, sebagai dasar prioritas persiapan stok?

## Data

**Data mentah** (diletakkan di folder `data/`):

| File | Isi |
|---|---|
| `dataset_penjualan_starbud.csv` | Penjualan per baris produk per transaksi (17.587 baris, 10.792 transaksi) |
| `dataset_stok_starbud.csv` | Catatan stok harian per bahan baku (7.214 baris) |

**Data hasil olahan** (dibuat otomatis oleh notebook di folder `data_bersih/`):

| File | Isi |
|---|---|
| `penjualan_bersih.csv`, `stok_bersih.csv` | Data setelah cleaning |
| `penjualan_transformed.csv`, `stok_transformed.csv` | Data setelah transformasi (fitur kalender, slot waktu, metrik stok) |
| `harian_penjualan.csv` | Agregat harian: omzet, transaksi, unit, dan promo |
| `stat_menu.csv` | Statistik permintaan per menu (rata-rata, simpangan baku, CV, patokan stok awal) |
| `integrated_harian.csv`, `integrated_menu_stok.csv` | Hasil integrasi penjualan dengan stok |

## Struktur notebook

| Bagian | Isi |
|---|---|
| Menentukan Pertanyaan Bisnis | Lima pertanyaan di atas |
| Import Semua Packages/Library | Library yang dipakai |
| **Data Wrangling:** Gathering, Assessing, Cleaning | Memuat data, menilai kualitas (nilai kosong, duplikat, format, nilai tidak wajar), dan membersihkannya |
| Data Transformation | Menambah fitur kalender, kelompok minuman/makanan, slot waktu, serta metrik stok |
| Data Integration | Menggabungkan data penjualan dan stok pada level harian dan level menu |
| **Exploratory Data Analysis (EDA)** | Eksplorasi tabel menu, transaksi, penjualan, dan stok, termasuk penyimpanan data untuk dashboard |
| **Visualization & Explanatory Analysis** | Jawaban visual untuk Pertanyaan 1 sampai 5, masing-masing disertai insight |
| Analisis Lanjutan (Opsional) | Segmentasi menu ABC-XYZ |
| Conclusion & Recommendation | Kesimpulan per pertanyaan dan rekomendasi tindakan |

## Ringkasan pembersihan data

- Penjualan: 17.587 menjadi **17.003 baris** (584 baris dibuang: duplikat, produk di luar katalog, dan jumlah tidak valid). Stok: 7.214 menjadi **7.004 baris** (210 duplikat).
- Data bersih mencakup **33 menu** dan **24 bahan**. Satu menu baru (Singkong Goreng) hanya memiliki 12 hari penjualan.
- Harga acuan per produk diseragamkan (Rp10.000 - Rp36.000). Sebanyak 448 baris dengan potongan tepat 10% dipertahankan sebagai promo.
- Nilai kosong yang tersisa hanya pada kolom `Waktu` dan `Jam` (62 transaksi).

## Temuan utama

- **Omzet total Rp411.486.500** dari 10.700 transaksi dan 20.933 unit (rata-rata Rp1.353.574 per hari).
- **Pertanyaan 1:** 10 menu teratas menyumbang **54,24%** omzet (Kopi Susu Es 7,33%, Kopi Susu (Kecil) 7,29%, Kopi Susu (Besar) 6,34%). Isinya 7 menu Kopi dan 3 menu Makanan. Dibutuhkan 20 dari 33 menu untuk mencapai 80% omzet, jadi omzet cukup tersebar.
- **Pertanyaan 2:** Kopi terbesar (47,4%), disusul Makanan (24,1%), Teh (17,6%), Milo (7,0%), dan Jeruk (3,9%). Minuman unggul di seluruh 10 bulan (74,6% - 77,8%). Dari Januari ke Oktober, omzet makanan tumbuh sekitar 33,9%, minuman sekitar 19,0%.
- **Pertanyaan 3:** Rata-rata omzet akhir pekan Rp1.734.684 vs hari kerja Rp1.200.779 (**+44,5%**, uji Welch p < 0,001). Sabtu tertinggi (Rp1.744.286), Selasa terendah (Rp1.093.840). Selisih terutama berasal dari jumlah transaksi (sekitar 44 vs 32 per hari), bukan nilai per transaksi.
- **Pertanyaan 4:** Slot pagi terbanyak (3.935 dari 10.638 transaksi bertanda jam, sekitar 37%). Pada hari kerja pagi dominan (puncak jam 07-08), sedangkan pada akhir pekan siang hampir setara pagi (puncak jam 10 dan 12).
- **Pertanyaan 5:** Menu dengan rata-rata unit per hari tertinggi adalah Kopi Susu (Kecil) (4,30), Kopi Hitam Ori (Kecil) (4,04), dan Kopi Susu Es (3,99). Fluktuasi harian besar (CV 0,52 - 0,73), sehingga menu terlaris juga memerlukan stok pengaman terbesar.
- **Analisis lanjutan (ABC-XYZ):** 9 menu kelas A (50,57% omzet) seluruhnya relatif stabil (AX), sedangkan 9 menu kelas CZ (12,80% omzet, rata-rata 1,05 unit per hari) menjadi kandidat evaluasi.

## Rekomendasi (ringkas)

1. Jaga ketersediaan 10 menu andalan, dengan angka siap awal harian berbasis rata-rata + 1 simpangan baku.
2. Bedakan persiapan Senin-Kamis, Jumat, dan akhir pekan.
3. Sesuaikan tenaga dan persiapan dengan jam sibuk (pagi hari kerja, siang akhir pekan).
4. Naikkan nilai transaksi lewat paket kopi + makanan (rata-rata baru 1,59 menu per transaksi).
5. Arahkan promo ke hari dan jam yang lemah (Senin-Selasa dan sore hari kerja), lalu ukur dampaknya.
6. Rapikan pembelian bahan yang sering habis dan terbuang (Roti Tawar, Pisang, Jeruk Peras, Es Batu).
7. Evaluasi menu berkinerja rendah secara terukur dan beri Singkong Goreng waktu 1-2 bulan.

Rincian langkah praktis ada di bagian **Conclusion & Recommendation** pada notebook.

## Cara menjalankan

1. Pasang library:
   ```bash
   pip install pandas numpy matplotlib seaborn scipy jupyter
   ```
2. Letakkan `dataset_penjualan_starbud.csv` dan `dataset_stok_starbud.csv` di folder yang sama dengan notebook.
3. Buka notebook, lalu jalankan semua sel secara berurutan (**Run All**). Folder `data_bersih/` dibuat otomatis.

## Struktur repositori

```
.
├── README.md
├── notebook_analisis_data.ipynb           # notebook utama eksplorasi, pembersihan, dan visualisasi
├── data/                                  # folder data mentah (simulasi/dummy)
│   ├── dataset_penjualan_starbud.csv      # log transaksi penjualan mentah per item
│   └── dataset_stok_starbud.csv           # catatan stok mentah per menu/hari
└── data_bersih/                           # folder keluaran hasil pembersihan & transformasi
    ├── penjualan_bersih.csv               # data transaksi penjualan setelah pembersihan (deduplikasi & format)
    ├── stok_bersih.csv                    # data stok setelah pembersihan dan penyesuaian tipe data
    ├── penjualan_transformed.csv          # data penjualan per item siap pakai untuk model permintaan menu
    ├── stok_transformed.csv               # data stok terstruktur setelah penambahan fitur/agregasi
    ├── harian_penjualan.csv               # agregasi omzet, transaksi, dan unit per hari
    ├── stat_menu.csv                      # ringkasan statistik penjualan dan hari aktif per menu
    ├── integrated_harian.csv              # gabungan data harian penjualan dan ringkasan stok harian
    └── integrated_menu_stok.csv           # gabungan data penjualan dan stok per menu per hari
```

## Keterbatasan

- Data bersifat simulasi sehingga pola dan angkanya tidak boleh dianggap mewakili bisnis nyata.
- Data stok belum konsisten dengan data penjualan: estimasi biaya bahan terpakai mencapai 128,1% dari omzet. Karena itu data stok hanya dipakai untuk melihat pola relatif (bahan yang sering habis atau terbuang), bukan untuk menghitung biaya pokok atau margin.
- Penjualan hanya mencatat permintaan yang terlayani. Pada hari stok habis, permintaan sebenarnya bisa lebih tinggi daripada yang tercatat.
- Hubungan antarvariabel pada analisis (misalnya korelasi) tidak dapat dibaca sebagai hubungan sebab-akibat.
- Data hanya 10 bulan, sehingga pola tahunan seperti Ramadan, Lebaran, atau libur akhir tahun belum teramati.

