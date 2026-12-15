# Model Prediksi Starbud

Model prediksi untuk fitur aplikasi/dashboard Starbud: memperkirakan **omzet, transaksi, dan unit harian**, **peluang hari ramai**, serta **porsi yang perlu disiapkan per menu**. Seluruhnya dibangun dari data penjualan; data stok tidak dipakai.

> **Catatan penting:** data yang dipakai adalah **data simulasi (dummy)** Januari - Oktober 2026, bukan transaksi aktual Starbud. Angka akurasi di bawah menggambarkan kinerja model pada dataset ini, bukan jaminan untuk bisnis sebenarnya.

## Apa yang diprediksi

| Fitur aplikasi | Jenis model | Keluaran |
|---|---|---|
| Prakiraan omzet, transaksi, dan unit harian | Peramalan (forecasting) dengan regresi kalender + tren | Nilai prediksi dan **interval prediksi 80%** per hari |
| Peluang hari ramai | Klasifikasi (Logistic Regression) | Peluang 0-1 dan label `Ramai` / `Tidak ramai` |
| Porsi siap per menu | Regresi Poisson per menu | Prediksi rata-rata unit dan **porsi siap** sesuai tingkat layanan (misalnya 90%) |

## Data yang dipakai dan aturan validasi

| File | Dipakai untuk |
|---|---|
| `harian_penjualan.csv` | Peramalan omzet/transaksi/unit harian dan klasifikasi hari ramai |
| `penjualan_transformed.csv` | Model permintaan per menu |

Kedua file dihasilkan oleh notebook analisis data (folder `data_bersih/`). File stok dan hasil integrasi tidak dibutuhkan.

Aturan validasi dan pemrosesan data:
* Data harian divalidasi agar berurutan per hari tanpa tanggal duplikat, tanpa tanggal bolong, dan tanpa nilai kosong (`NaN`) pada target.
* Menu dengan jumlah hari aktif (`Unit > 0`) kurang dari ambang minimum (`100` hari aktif secara default) dikecualikan dari pemodelan menu.

## Cara pengujian

- **Pembagian berdasarkan waktu**, tanpa pengacakan, agar model hanya melihat masa lalu.
- **Validasi rolling-origin:** Juli, Agustus, dan September 2026. Setiap lipatan dilatih pada seluruh data sebelum bulan tersebut. Dari sini model dipilih.
- **Data uji akhir: Oktober 2026**, tidak dipakai untuk memilih model.
- **Model akhir** dilatih ulang pada seluruh data (1 Jan - 31 Okt 2026).
- **Metrik:** MAE (rata-rata selisih absolut), WAPE (MAE sebagai persen dari total aktual), R², dan Bias untuk regresi. AUC dan Brier score (makin kecil makin baik) untuk klasifikasi.

## Feature engineering

Fitur terpilih: **hari dalam pekan (one-hot), akhir pekan, Jumat, dan tren hari** (urutan hari sejak 1 Januari). Fitur ini tidak memakai nilai target sehingga bisa dihitung untuk tanggal masa depan.

Pengaruhnya diuji pada MAE omzet dengan model Ridge:

| Skenario fitur | Horizon 30 hari (validasi / uji) | Horizon 7 hari (validasi / uji) |
|---|---|---|
| 1. Dasar (hari-ke, bulan-ke, tanggal) | Rp213.023 / Rp180.918 | Rp213.318 / Rp175.763 |
| **2. + Kalender dan tren (dipakai)** | **Rp206.319 / Rp160.549** | **Rp202.684 / Rp147.490** |
| 3. + Awal/akhir bulan | Rp207.835 / Rp151.313 | Rp201.921 / Rp145.205 |
| 4. + Interaksi akhir pekan x tren | Rp205.192 / Rp164.544 | Rp202.100 / Rp153.185 |
| 5. + Lag 7, lag 14, rata-rata 4 minggu | (tidak sah untuk 30 hari) | Rp202.773 / Rp150.231 |
| 6. Hanya lag | (tidak sah untuk 30 hari) | Rp214.782 / Rp172.323 |

- **Kalender dan tren konsisten membantu:** MAE turun sekitar 3-5% pada validasi dan 11-16% pada data uji dibanding fitur dasar.
- **Skenario 3 sampai 5 tidak dipakai:** selisihnya di bawah 1% pada validasi dan arahnya tidak konsisten antara validasi dan data uji (misalnya skenario 3 lebih baik di uji, tetapi sedikit lebih buruk di validasi 30 hari). Model dibiarkan sederhana.
- **Fitur lag** hanya sah untuk horizon sampai 7 hari dan tidak memberi perbaikan, sehingga tidak dipakai.

## Perbandingan model peramalan

MAE omzet harian (Rp), makin kecil makin baik. Model dipilih dari **validasi**:

| Model | Validasi (Jul-Sep) | Uji (Okt) | R² uji |
|---|---|---|---|
| **Ridge Regression (dipakai)** | **206.319** | **160.549** | **0,64** |
| Holt-Winters ETS | 214.652 | 184.370 | 0,49 |
| Rata-rata per hari (8 minggu terakhir) | 222.053 | 175.447 | 0,53 |
| Rata-rata per hari (semua data latih) | 222.586 | 203.008 | 0,38 |
| SARIMA(1,0,1)(1,1,1,7) | 234.957 | 198.521 | 0,39 |
| Random Forest | 241.940 | 174.880 | 0,57 |
| Naif musiman (7 hari terakhir) | 278.946 | 265.958 | -0,01 |
| Gradient Boosting | 280.697 | 219.998 | 0,46 |

Ridge juga terbaik untuk **transaksi** (MAE uji 5,70) dan **unit** (MAE uji 7,64). Pada unit harian, ETS hampir sama di validasi (MAE 10,26 vs 10,29), tetapi Ridge jauh lebih baik di data uji.

**Mengapa Ridge menang:** pola data ini terutama pola mingguan yang stabil ditambah tren naik pelan, dan data hanya 10 bulan. Model linear sederhana menangkap pola itu tanpa kelebihan parameter, sedangkan model yang lebih kompleks (Random Forest, Gradient Boosting) cenderung menyesuaikan diri pada fluktuasi harian yang acak. Ini kesimpulan dari data ini; pada data yang lebih panjang hasilnya bisa berbeda.

## Interval prediksi 80%

Batas bawah dan atas dihitung dari kuantil 10% dan 90% galat prediksi di luar sampel, dipisah untuk hari kerja dan akhir pekan.

- Cakupan pada data uji: **transaksi 80,6%** (sesuai target 80%) dan **omzet 90,3%** (lebih lebar dari yang diperlukan, karena Oktober lebih mudah diprediksi daripada Juli - September).
- Pada akhir pekan intervalnya lebih lebar karena variasinya memang lebih besar.

## Klasifikasi: peluang hari ramai

**Definisi:** hari ramai = omzet harian >= **Rp1.589.750** (persentil ke-75 seluruh data).

| Model | AUC (validasi / uji) | Brier (validasi / uji) |
|---|---|---|
| **Logistic Regression (dipakai)** | **0,871 / 0,910** | **0,149 / 0,088** |
| Random Forest | 0,862 / 0,917 | 0,156 / 0,104 |
| Gradient Boosting | 0,845 / 0,840 | 0,177 / 0,326 |
| Aturan sederhana "akhir pekan = ramai" | 0,798 / 0,846 | 0,177 / 0,136 |

- Pada data uji, akurasi dan F1 Logistic Regression **sama dengan aturan sederhana** (akurasi 87%). Keunggulannya ada pada **peluang yang lebih terkalibrasi** (Brier lebih kecil), sehingga aplikasi dapat menampilkan "peluang ramai 92%", bukan hanya label.
- Random Forest sedikit lebih tinggi di AUC uji, tetapi Logistic Regression dipilih karena lebih baik di validasi dan lebih sederhana.
- **Klasifikasi tiga kelas (Sepi/Normal/Ramai) dicoba dan ditinggalkan:** fitur kalender tidak mampu membedakan hari sepi dari hari normal, sehingga kelas Sepi tidak pernah tertebak.

## Permintaan per menu dan porsi siap

- Model: **Regresi Poisson** dengan one-hot menu + kalender + tren, untuk **32 menu**. Singkong Goreng dikecualikan karena baru punya 12 hari penjualan.
- Prediksi rata-rata unit per menu per hari dipakai untuk menentukan **porsi siap** = persentil ke-q dari distribusi Poisson (q = tingkat layanan, bisa diatur 0,5 - 0,99).

| Model | MAE (unit per menu-hari), validasi / uji | WAPE uji |
|---|---|---|
| **Poisson GLM (dipakai)** | **1,277 / 1,281** | 52,7% |
| Rata-rata menu x tipe hari | 1,270 / 1,290 | 53,1% |
| Rata-rata menu | 1,308 / 1,322 | 54,4% |
| HistGradientBoosting Poisson | 1,332 / 1,313 | 54,0% |

Semua model hampir sama akurat. Permintaan per menu per hari memang sangat acak (angka kecil), jadi gunakan hasil ini untuk **menentukan porsi siap berbasis peluang**, bukan sebagai angka pasti.

Perbandingan kebijakan porsi siap (data uji Oktober):

| Kebijakan | Menu-hari kehabisan | Terpenuhi (fill rate) | Sisa unit per menu-hari |
|---|---|---|---|
| **Poisson persentil 90** | **8,6%** | **95,2%** | 2,02 unit |
| Poisson persentil 80 | 15,8% | 89,7% | 1,35 unit |
| Rata-rata + 1 simpangan baku (patokan lama) | 10,2% | 93,2% | 1,92 unit |

Persentil 90 lebih jarang kehabisan daripada patokan lama dengan tambahan sisa yang kecil (sekitar 0,1 unit). Persentil 80 lebih hemat tetapi lebih sering kehabisan.

## Hasil ringkas (data uji Oktober 2026)

| Tugas | Model | Hasil |
|---|---|---|
| Omzet harian | Ridge | MAE Rp160.550, WAPE 10,5%, R² 0,64 |
| Transaksi harian | Ridge | MAE 5,70, WAPE 14,4%, R² 0,48 |
| Unit harian | Ridge | MAE 7,64, WAPE 9,8%, R² 0,66 |
| Hari ramai | Logistic Regression | AUC 0,91, Brier 0,088, akurasi 87% |
| Unit per menu | Poisson GLM | MAE 1,28 unit per menu-hari |

Sebagai gambaran, prediksi November 2026 rata-rata Rp1,52 juta per hari, hanya 0,6% di bawah rata-rata aktual Oktober (Rp1,53 juta), jadi ekstrapolasi tren tidak berlebihan.

## Cara menjalankan

**Di Google Colab (disarankan):**
1. Simpan `harian_penjualan.csv` dan `penjualan_transformed.csv` di satu folder Google Drive.
2. Buka `Model_Prediksi_Starbud_Revisi.ipynb` di Colab.
3. Pada bagian **2. Membaca data**, sesuaikan `FOLDER_DATA` dengan alamat folder Drive Anda.
4. Jalankan semua sel (**Run all**) dan izinkan akses Drive saat diminta.
5. Unduh `prediksi_starbud.json` dan `artefak_model_starbud.zip` di sel terakhir.

**Di komputer sendiri (opsional):**
```bash
pip install -r requirements.txt
python latih_model.py --harian harian_penjualan.csv --penjualan penjualan_transformed.csv --out artefak
python ekspor_prediksi.py --out prediksi_starbud.json
```

Opsi CLI yang berguna:
- `latih_model.py`: `--bulan-validasi` (default `3`), `--tanpa-deret-waktu` (melewati ETS dan SARIMA), `--tanpa-menu` (melewati model per menu).
- `prediksi.py` & `ekspor_prediksi.py`: `--mulai`, `--hari` (maksimal `90` hari per permintaan), `--layanan` (`0.5` - `0.99`, default `0.9`), `--menu`, dan `--format` (`tabel` atau `json` pada `prediksi.py`).

Sistem akan memunculkan peringatan otomatis jika jarak prediksi melebihi 30 hari dari tanggal data terakhir atau menyentuh periode *in-sample*.

Notebook Colab memuat kode yang sama dengan berkas `.py` di repo. Setelah data baru masuk, jalankan ulang (misalnya tiap bulan) agar model dan JSON diperbarui.

## Keluaran dan integrasi ke aplikasi

Aplikasi (Next.js) **tidak menjalankan Python**. Alurnya: model dilatih dan diekspor di Python, lalu hasilnya berupa berkas JSON yang dibaca aplikasi. Jika suatu saat layanan prediksi perlu dipanggil dinamis lewat HTTP API (misalnya untuk percobaan atau *microservice*), tersedia contoh FastAPI pada `api_contoh.py`.

| Langkah | Siapa | File |
|---|---|---|
| Latih model dan ekspor JSON | Analis | Notebook Colab atau `latih_model.py` + `ekspor_prediksi.py` |
| Taruh di proyek Next.js | Full-stack | `data/prediksi_starbud.json` |
| Endpoint dan tipe data | Full-stack | `nextjs_contoh/app/api/prediksi/route.ts`, `nextjs_contoh/types/prediksi.ts` |

Struktur berkas `prediksi_starbud.json` terdiri dari informasi `meta` dan daftar prediksi `harian`:

```json
{
  "meta": {
    "data_terakhir": "2026-10-31",
    "tingkat_layanan": 0.9,
    "ambang_ramai": 1589750,
    "peringatan": null
  },
  "harian": [
    {
      "tanggal": "2026-11-07", "hari": "Sabtu", "tipe_hari": "Akhir Pekan",
      "omzet":     {"prediksi": 1895000, "bawah": 1643000, "atas": 2331000},
      "transaksi": {"prediksi": 48, "bawah": 38, "atas": 62},
      "unit":      {"prediksi": 96, "bawah": 83, "atas": 120},
      "peluang_ramai": 0.924, "kategori_keramaian": "Ramai",
      "menu": [
        {"menu": "Kopi Susu (Kecil)", "prediksi_unit": 6.12, "porsi_siap": 9},
        {"menu": "Kopi Hitam Ori (Kecil)", "prediksi_unit": 5.76, "porsi_siap": 9}
      ]
    }
  ]
}
```

Endpoint contoh: `GET /api/prediksi?mulai=2026-11-01&hari=7&menu=true`. Bidang `meta.peringatan` perlu ditampilkan ke pengguna bila tidak kosong (misalnya saat tanggal terlalu jauh dari data terakhir). Berkas JSON hanya memuat tanggal yang sudah diekspor (default 60 hari ke depan), jadi perlu diperbarui berkala.

## Struktur folder dan artefak

```
model_prediksi/
├── README.md
├── notebook_model_prediksi.ipynb         # notebook Colab (berisi seluruh kode)
├── fitur.py                              # feature engineering bersama & validasi data
├── latih_model.py                        # pelatihan, evaluasi, penyimpanan model
├── prediksi.py                           # fungsi prediksi_harian() & CLI
├── ekspor_prediksi.py                    # membuat prediksi_starbud.json
├── api_contoh.py                         # opsional: contoh API FastAPI
├── requirements.txt
├── nextjs_contoh/                        # contoh route handler dan tipe TypeScript
└── artefak/                              # dibuat otomatis saat latih_model.py dijalankan
    ├── model_omzet.joblib
    ├── model_transaksi.joblib
    ├── model_unit.joblib
    ├── model_klasifikasi_ramai.joblib
    ├── model_menu_poisson.joblib
    ├── metadata_model.json
    ├── evaluasi_feature_engineering.csv
    ├── evaluasi_perbandingan_model.csv
    ├── evaluasi_klasifikasi.csv
    ├── evaluasi_menu.csv
    ├── evaluasi_par_stok.csv
    ├── prediksi_data_uji.csv
    └── grafik_aktual_vs_prediksi_uji.png
```

## Modul pendukung keputusan (SPK)

Selain keluaran model prediktif di atas, hasil proyeksi harian dan per menu dapat dimanfaatkan pada lapisan pendukung keputusan operasional (`spk.py` / alur keputusan aplikasi) untuk membantu pengelola Warkop Starbud menyusun rencana harian:

| Kebutuhan operasional | Dasar perhitungan / masukan | Keluaran keputusan |
|---|---|---|
| Prioritas menu (SAW) | Skor multi-kriteria (misalnya proyeksi unit/porsi siap, potensi omzet/margin, atau tingkat permintaan menu) dengan bobot kriteria yang dinormalisasi | Urutan peringkat prioritas menu |
| Saran penyiapan stok (*fuzzy*) | Variabel linguistik dari hasil prediksi & kondisi operasional (misalnya peluang hari ramai dan proyeksi kebutuhan unit/porsi) melalui aturan *fuzzy* | Rekomendasi level penyiapan stok (*par stok* / porsi siap) |
| Panduan keputusan harian | Tabel keputusan berbasis kombinasi kondisi (misalnya status `Ramai` / `Tidak ramai`, rentang omzet/unit, dan tingkat layanan `q`) | Arahan tindakan operasional harian yang ringkas |

### Hubungan model prediksi dan modul SPK
- **Model prediksi (`fitur.py`, `latih_model.py`, `prediksi.py`, `ekspor_prediksi.py`)** bertugas menghitung estimasi kuantitatif berbasis data historis (1 Jan – 31 Okt 2026): proyeksi omzet, transaksi, unit harian, peluang hari ramai, serta prediksi unit/porsi siap per menu.
- **Modul keputusan (SAW, logika *fuzzy*, dan tabel keputusan)** mengolah estimasi dan parameter tersebut menjadi urutan prioritas, saran level stok, serta panduan keputusan agar lebih mudah dibaca saat operasional harian tanpa mencampuradukkan metode peramalan statistik/*machine learning* dengan metode SPK.
- **Catatan integrasi:** Jika modul SPK dijalankan bersamaan dengan ekspor atau pemanggilan layanan prediksi, pastikan berkas artefak model (`artefak/`) dan struktur keluaran harian/menu (`prediksi_starbud.json` atau keluaran `prediksi_harian()`) tersedia dan valid.
  
## Keterbatasan

- Data simulasi 10 bulan: belum memuat pola tahunan (Ramadan, Lebaran, libur akhir tahun) dan tidak mengenal cuaca, acara lokal, atau promo besar.
- Tren diekstrapolasi secara linear, sehingga akurasi menurun untuk prediksi lebih dari 30 hari. Aplikasi memberi peringatan otomatis.
- Variasi harian yang tersisa (WAPE 10 - 15%) sebagian besar acak. Lonjakan ekstrem seperti 4 dan 10 Oktober tidak dapat dijelaskan oleh kalender.
- Evaluasi memakai satu bulan uji (31 hari) sehingga hasilnya bisa berubah pada periode lain. Interval omzet pada data uji lebih lebar dari yang diperlukan.
- Permintaan per menu sangat berisik; gunakan sebagai porsi siap berbasis peluang, bukan angka pasti.
- Penjualan hanya mencatat permintaan yang terlayani, sehingga pada hari stok habis permintaan sebenarnya bisa lebih tinggi.
- Model perlu dilatih ulang berkala saat data baru masuk.
