# Pipeline Data & Knowledge Base AI Chatbot Starbud

Notebook `Penyediaan_Data_AI_Starbud.ipynb` berfungsi untuk mengolah data penjualan historis (`penjualan_transformed.csv`, berisi 17.003 baris transaksi untuk 33 produk unik) menjadi dataset terstruktur, *knowledge base*, dan kamus data (*data dictionary*) yang siap digunakan oleh anggota tim lain (seperti tim *Backend*, *Frontend*, dan *AI/LLM Engineer*) di dalam direktori `data_ai_chatbot/`.

## Daftar Isi

1. [Alur Pemrosesan Notebook](#alur-pemrosesan-notebook)
   - [Pemuatan Data & Inisialisasi Direktori](#1-pemuatan-data--inisialisasi-direktori)
   - [Agregasi & Pelabelan Fitur Pembeli (Feature Engineering)](#2-agregasi--pelabelan-fitur-pembeli-feature-engineering)
   - [Pembuatan Deskripsi Menu & Validasi Katalog](#3-pembuatan-deskripsi-menu--validasi-katalog)
   - [Penyusunan Profil Toko & FAQ](#4-penyusunan-profil-toko--faq-profiltokodanfaqstarbudjson)
   - [Ekspor Artefak & Kamus Data](#5-ekspor-artefak--kamus-data)
2. [Daftar File Keluaran](#daftar-file-keluaran-dataaichatbot)
3. [Kamus Data (Data Dictionary)](#kamus-data-data-dictionary)
   - [Dataset Katalog Menu](#1-dataset-katalog-menu-katalogmenustarbudcsv--katalogmenustarbudjson)
   - [Dokumen Profil Toko & FAQ](#2-dokumen-profil-toko--faq-profiltokodanfaqstarbudjson)
4. [Panduan Penggunaan Data untuk Anggota Tim](#panduan-penggunaan-data-untuk-anggota-tim)
   - [Tim AI / LLM Engineer](#tim-ai--llm-engineer-sistem-prompt--rag-chatbot)
   - [Tim Backend & Frontend](#tim-backend--frontend-api--tampilan-katalog-web)
   - [Catatan Validasi Sebelum Produksi](#catatan-validasi-sebelum-produksi)
5. [Prasyarat & Cara Menjalankan Ulang Notebook](#prasyarat--cara-menjalankan-ulang-notebook)
   
## Alur Pemrosesan Notebook

1. **Pemuatan Data & Inisialisasi Direktori**
   * Membaca dataset utama `penjualan_transformed.csv` menggunakan `pandas` dan memverifikasi jumlah baris serta keunikan `ID_Produk` (33 menu).
   * Membuat folder keluaran `data_ai_chatbot/` secara otomatis.

2. **Agregasi & Pelabelan Fitur Pembeli (*Feature Engineering*)**
   * Menghitung ringkasan performa per produk (`Harga_Satuan_Rp` median, `Total_Omzet`, `Total_Unit`, dan `Rata2_Unit_Harian`) serta menentukan daftar 10 produk teratas berdasarkan omzet maupun unit harian.
   * Menambahkan atribut kontekstual (`Varian_Suhu`, `Is_Best_Seller`, `Label_Popularitas`, `Rentang_Harga`, dan `Saran_Pasangan`) untuk mempermudah sistem chatbot memberikan rekomendasi kepada pelanggan.

3. **Pembuatan Deskripsi Menu & Validasi Katalog**
   * Menghasilkan `Deskripsi_Menu` otomatis berdasarkan kategori, nama produk, varian, dan suhu penyajian, disertai metadata `Sumber_Deskripsi`.
   * Menjalankan validasi ketat (*assertion*) untuk memastikan katalog berjumlah tepat **33 menu resmi** tanpa nilai kosong (`NaN`).

4. **Penyusunan Profil Toko & FAQ (`profil_toko_dan_faq_starbud.json`)**
   * Menggabungkan informasi primer toko (alamat, jam operasional `06.00 - 17.00`, layanan, fasilitas, suasana, parkir) dengan ringkasan operasional dari data transaksi (rentang harga, daftar *best seller*, opsi catatan pesanan, promo 10%, panduan jam ramai/santai) serta daftar tanya jawab umum (`faq_pembeli`).

5. **Ekspor Artefak & Kamus Data**
   * Menyimpan seluruh file hasil analisis beserta `data_dictionary_chatbot.csv` ke direktori `data_ai_chatbot/`.

## Daftar File Keluaran (`data_ai_chatbot/`)

| Nama File | Format | Deskripsi |
| :--- | :--- | :--- |
| `katalog_menu_starbud.csv` | CSV | Tabel katalog 33 menu lengkap dengan harga, label popularitas, varian suhu, rentang harga, saran pasangan, dan deskripsi. |
| `katalog_menu_starbud.json` | JSON | Representasi *records* JSON dari katalog menu untuk kebutuhan *retrieval* / konteks LLM chatbot. |
| `profil_toko_dan_faq_starbud.json` | JSON | Dokumen profil operasional toko, ringkasan layanan/keramaian, dan daftar FAQ pembeli. |
| `data_dictionary_chatbot.csv` | CSV | Dokumentasi skema kolom, tipe data, deskripsi, dan asal sumber data untuk seluruh file keluaran. |

## Kamus Data (*Data Dictionary*)

Penjelasan detail struktur kolom dan isi dataset hasil olahan (juga tersedia secara terprogram di `data_ai_chatbot/data_dictionary_chatbot.csv`):

### 1. Dataset Katalog Menu (`katalog_menu_starbud.csv` & `katalog_menu_starbud.json`)

| Nama Kolom | Tipe Data | Deskripsi & Contoh Nilai | Sumber Data |
| :--- | :--- | :--- | :--- |
| `ID_Produk` | `string` | Kode unik produk resmi (`P001` s.d. `P033`). | Dataset Utama (Simulasi) |
| `Nama_Produk` | `string` | Nama resmi menu yang tampil ke pembeli (contoh: `Kopi Susu Es`). | Dataset Utama (Simulasi) |
| `Kategori` | `string` | Kategori menu: `Kopi`, `Makanan`, `Teh`, `Milo`, `Jeruk`. | Dataset Utama (Simulasi) |
| `Varian` | `string` | Varian penyajian/ukuran: `Kecil`, `Besar`, `Es`, `Hangat`, `Standar`, `1-3 Telur`. | Dataset Utama (Simulasi) |
| `Kelompok` | `string` | Pengelompokan besar menu: `Minuman` atau `Makanan`. | Dataset Utama (Simulasi) |
| `Harga_Satuan_Rp` | `integer` | Harga jual satuan dalam Rupiah (rentang `10000` – `36000`). | Dataset Utama (Simulasi) |
| `Varian_Suhu` | `string` | Label suhu penyajian: `Dingin`, `Panas/Hangat`, `Dingin/Standar`, `Tidak Berlaku`. | Feature Engineering |
| `Is_Best_Seller` | `boolean` | Penanda (`True`/`False`) apakah menu masuk 10 besar omzet atau unit harian. | Feature Engineering |
| `Label_Popularitas` | `string` | Klasifikasi popularitas: `Best Seller Utama`, `Favorit Pelanggan`, atau `Menu Reguler`. | Feature Engineering |
| `Rentang_Harga` | `string` | Kelompok harga: `Ekonomis (<= Rp19.000)`, `Menengah (Rp20.000-Rp25.000)`, `Premium (>= Rp26.000)`. | Feature Engineering |
| `Saran_Pasangan` | `string` | Rekomendasi menu pendamping (*cross-selling*) untuk pelanggan. | Feature Engineering |
| `Deskripsi_Menu` | `string` | Penjelasan singkat menu untuk prototipe chatbot *(perlu validasi pemilik toko)*. | Dummy |
| `Sumber_Data_Katalog` | `string` | Penanda asal data katalog utama (`Dataset Utama Proyek...`). | Metadata |
| `Sumber_Deskripsi` | `string` | Penanda asal data deskripsi menu (`Dummy...`). | Metadata |

### 2. Dokumen Profil Toko & FAQ (`profil_toko_dan_faq_starbud.json`)

| Kunci Objek (*Key*) | Tipe Data | Deskripsi & Isi | Sumber Data |
| :--- | :--- | :--- | :--- |
| `nama_toko` | `string` | Nama kedai (`"Starbud"`). | Data Primer |
| `informasi_resmi_toko` | `object` | Profil resmi toko meliputi alamat (Jl. Niaga Utara, Samarinda), jam operasional (`06.00 - 17.00`), opsi layanan, keunggulan, suasana, fasilitas, reservasi, dan parkir. | Data Primer (Google Maps) |
| `informasi_transaksi_simulasi` | `object` | Ringkasan katalog (33 menu), rentang harga, daftar `menu_best_seller`, metode pembayaran, tipe pesanan, opsi catatan kustomisasi, info promo 10%, dan `panduan_keramaian`. | Dataset Utama (Simulasi) |
| `faq_pembeli` | `object` | Daftar pasangan `pertanyaan` dan `jawaban` umum untuk pembeli (tempat kerja/laptop, parkir, kustomisasi pesanan, dan waktu santai). | Gabungan Primer & Simulasi |

## Panduan Penggunaan Data untuk Anggota Tim

Artefak di dalam folder `data_ai_chatbot/` dirancang agar langsung dapat diintegrasikan oleh anggota tim sesuai perannya:

* **Tim AI / LLM Engineer (Sistem Prompt & RAG Chatbot):**
  * Gunakan `katalog_menu_starbud.json` dan `profil_toko_dan_faq_starbud.json` sebagai basis pengetahuan (*context/knowledge base*) pada *system prompt* atau *vector store* chatbot.
  * Manfaatkan kolom `Label_Popularitas`, `Varian_Suhu`, `Rentang_Harga`, dan `Saran_Pasangan` agar chatbot dapat menjawab pertanyaan rekomendasi (misalnya *"menu kopi dingin yang laris"* atau *"rekomendasi camilan pendamping kopi"*).
  * Perhatikan bidang `keterbatasan_penggunaan` pada `profil_toko_dan_faq_starbud.json`: saat ditanya jam operasional toko, arahkan chatbot selalu merujuk ke jam resmi toko (`06.00 - 17.00`), bukan jam transaksi simulasi.
* **Tim Backend & Frontend (API & Tampilan Katalog Web):**
  * Gunakan `katalog_menu_starbud.csv` atau `katalog_menu_starbud.json` sebagai referensi daftar 33 menu resmi beserta harga dan kategori untuk ditampilkan pada antarmuka pelanggan atau endpoint API.
  * Gunakan penanda `Is_Best_Seller` untuk menampilkan *badge* menu unggulan di halaman depan/menu.
* **Catatan Validasi Sebelum Produksi:**
  * Kolom `Deskripsi_Menu` ditandai sebagai `Dummy` (`Sumber_Deskripsi`); tim dapat meninjau atau memperbarui teks deskripsi tersebut bersama pemilik toko sebelum rilis penuh.

## Prasyarat & Cara Menjalankan Ulang Notebook

1. **Dependensi Python:** Pastikan `pandas` sudah terpasang (`pip install pandas`).
2. **Dataset Input:** Letakkan file `penjualan_transformed.csv` pada direktori kerja yang sama dengan notebook `Penyediaan_Data_AI_Starbud.ipynb`.
3. **Eksekusi:** Jalankan seluruh sel (*Run All*) di Google Colab atau Jupyter Notebook untuk memperbarui seluruh file di dalam folder `data_ai_chatbot/`.
