# Dokumentasi Keamanan Sistem Informasi

## Daftar Isi

1. [Pendahuluan](#1-pendahuluan)
2. [Prinsip Keamanan Informasi dan Identifikasi Risiko](#2-prinsip-keamanan-informasi-dan-identifikasi-risiko)
   - [Penerapan CIA Triad](#21-penerapan-cia-triad)
   - [Identifikasi Aset, Ancaman, dan Risiko](#22-identifikasi-aset-ancaman-dan-risiko)
3. [Implementasi Kontrol Akses dan Autentikasi](#3-implementasi-kontrol-akses-dan-autentikasi)
   - [Arsitektur Keamanan Sistem](#31-arsitektur-keamanan-sistem)
   - [Alur Autentikasi Website dan Dashboard Streamlit](#32-alur-autentikasi-website-dan-dashboard-streamlit)
   - [Pengendalian Hak Akses](#33-pengendalian-hak-akses)
   - [Perlindungan Kredensial dan Enkripsi](#34-perlindungan-kredensial-dan-enkripsi)
4. [Keamanan Fisik Perangkat dan Infrastruktur](#4-keamanan-fisik-perangkat-dan-infrastruktur)
5. [Keamanan Aplikasi Web dan Server](#5-keamanan-aplikasi-web-dan-server)
   - [Pengamanan Aplikasi Web](#51-pengamanan-aplikasi-web)
   - [Pengamanan Proses Unggah Data](#52-pengamanan-proses-unggah-data)
   - [Pengamanan Server dan Komponen Sistem](#53-pengamanan-server-dan-komponen-sistem)
6. [Hukum, Standar, dan Etika Keamanan Informasi](#6-hukum-standar-dan-etika-keamanan-informasi)
   - [Acuan Peraturan](#61-acuan-peraturan)
   - [Standar Keamanan Informasi](#62-standar-keamanan-informasi)
   - [Etika Pengelolaan Informasi](#63-etika-pengelolaan-informasi)
7. [Pengujian Keamanan Sistem](#7-pengujian-keamanan-sistem)
8. [Penanganan Insiden Keamanan Informasi](#8-penanganan-insiden-keamanan-informasi)
   - [Prosedur Penanganan Insiden](#81-prosedur-penanganan-insiden)
   - [Contoh Penanganan Kebocoran Kredensial Database](#82-contoh-penanganan-kebocoran-kredensial-database)
   - [Dokumentasi Insiden](#83-dokumentasi-insiden)
9. [Kesimpulan](#9-kesimpulan)
   
## 1. Pendahuluan

Dokumentasi ini menjelaskan penerapan keamanan sistem informasi pada dashboard analisis Starbud yang dikembangkan menggunakan Streamlit dan Supabase PostgreSQL. Dashboard digunakan oleh admin untuk mengelola data transaksi, melakukan analisis penjualan dan produk, serta mengakses fitur model prediksi.

Penerapan keamanan bertujuan untuk menjaga kerahasiaan data, memastikan integritas informasi, membatasi akses berdasarkan hak pengguna, serta menjaga ketersediaan layanan. Pembahasan mencakup prinsip keamanan informasi, autentikasi dan otorisasi, keamanan aplikasi web dan server, keamanan fisik, pengujian keamanan, serta penanganan insiden.

## 2. Prinsip Keamanan Informasi dan Identifikasi Risiko

### 2.1 Penerapan CIA Triad

Penerapan keamanan sistem mengacu pada tiga prinsip utama keamanan informasi atau CIA Triad.

| Prinsip | Penerapan pada Sistem Starbud |
|---|---|
| Confidentiality (Kerahasiaan) | Akses dashboard dibatasi untuk admin melalui autentikasi. Kredensial database disimpan menggunakan Streamlit Secrets dan tidak ditulis langsung dalam kode. Data transaksi tidak memuat identitas pribadi pelanggan. |
| Integrity (Integritas) | Data yang diunggah melalui dashboard melewati validasi struktur, format, dan proses cleaning. Penyimpanan data dilakukan melalui fungsi penyimpanan yang telah dilengkapi pemeriksaan hak akses. Riwayat unggah digunakan untuk mendokumentasikan aktivitas pengelolaan data. |
| Availability (Ketersediaan) | Dashboard menggunakan layanan hosting dan Supabase PostgreSQL. Mekanisme cache digunakan untuk membantu efisiensi pemuatan data, sedangkan penanganan kesalahan digunakan agar kegagalan layanan tidak menampilkan informasi teknis sensitif kepada pengguna. |

### 2.2 Identifikasi Aset, Ancaman, dan Risiko

Identifikasi risiko dilakukan dengan memperhatikan aset yang digunakan dalam dashboard, potensi ancaman, serta kontrol keamanan yang diterapkan.

| Aset | Potensi Ancaman | Risiko | Kontrol Keamanan |
|---|---|---|---|
| Akun admin | Penggunaan akun tanpa izin | Akses tidak sah ke dashboard | Autentikasi dan pemeriksaan role admin |
| Database | Kebocoran kredensial | Data diakses pihak tidak berwenang | Penyimpanan secrets dan koneksi SSL |
| File CSV | File tidak valid atau berbahaya | Kerusakan atau manipulasi data | Validasi file, cleaning, dan pembatasan unggah |
| Data transaksi | Perubahan data tanpa izin | Ketidaksesuaian informasi analisis | Pemeriksaan hak akses dan riwayat unggah |
| Aplikasi dashboard | Eksploitasi celah aplikasi | Akses tidak sah atau gangguan layanan | Validasi input dan pengamanan aplikasi |
| Artefak model | Manipulasi file model | Eksekusi kode berbahaya saat pemuatan model | Pembatasan akses terhadap file artefak model |

## 3. Implementasi Kontrol Akses dan Autentikasi

### 3.1 Arsitektur Keamanan Sistem

Dashboard analisis Starbud diintegrasikan dengan website melalui iframe. Website menjadi pintu masuk pengguna, sedangkan dashboard Streamlit menyediakan fitur pengelolaan dan analisis data. Database Supabase PostgreSQL digunakan untuk menyimpan data transaksi dan riwayat unggah.

Akses dashboard dibatasi untuk pengguna dengan hak admin. Pemeriksaan autentikasi dilakukan sebelum pengguna memperoleh akses ke dashboard, sedangkan pemeriksaan otorisasi diterapkan pada tindakan yang memerlukan hak khusus, termasuk penyimpanan data.

<img width="944" height="1684" alt="mermaid-diagram (8)" src="https://github.com/user-attachments/assets/a53a0e79-e106-414a-9997-209af25d733f" />


### 3.2 Alur Autentikasi Website dan Dashboard Streamlit

Proses autentikasi dimulai ketika pengguna melakukan login melalui website Starbud. Setelah kredensial berhasil diverifikasi dan pengguna memiliki role admin, server autentikasi menerbitkan JSON Web Token (JWT) sebagai tiket akses sementara untuk dashboard Streamlit.

Token dikirimkan ketika dashboard dibuka melalui iframe. Streamlit kemudian memverifikasi tanda tangan token, masa berlaku, role pengguna, dan identitas unik token (`jti`). Pemeriksaan `jti` digunakan untuk mencegah penggunaan ulang tiket autentikasi.

Token memiliki masa berlaku 60 detik sehingga akses yang diberikan bersifat sementara.

<img width="2592" height="2794" alt="mermaid-diagram (9)" src="https://github.com/user-attachments/assets/c58acebd-9661-4ebb-a332-bb443469d79f" />


### 3.3 Pengendalian Hak Akses

Pengendalian hak akses diterapkan untuk memastikan hanya admin yang dapat melakukan tindakan pengelolaan data. Pemeriksaan hak akses tidak hanya dilakukan ketika dashboard dibuka, tetapi juga pada fungsi yang menjalankan proses penyimpanan.

Fungsi `wajib_admin()` digunakan untuk memverifikasi hak admin sebelum fungsi penyimpanan data dijalankan. Dengan demikian, tindakan pengubahan atau penambahan data tetap memerlukan otorisasi meskipun pengguna telah berhasil membuka halaman dashboard.

### 3.4 Perlindungan Kredensial dan Enkripsi

Perlindungan kredensial dan komunikasi data dilakukan melalui beberapa mekanisme berikut:

- Kredensial koneksi database disimpan menggunakan Streamlit Secrets dan tidak ditulis secara langsung dalam source code.
- Koneksi ke database menggunakan SSL melalui konfigurasi `sslmode=require`.
- Informasi sensitif seperti password, connection string, dan kredensial autentikasi tidak ditampilkan dalam pesan kesalahan kepada pengguna.
- Penyimpanan data dilakukan melalui koneksi yang telah dikonfigurasi untuk menggunakan enkripsi selama transmisi.

## 4. Keamanan Fisik Perangkat dan Infrastruktur

Keamanan fisik diterapkan berdasarkan pembagian tanggung jawab antara tim pengembang, pihak operasional Starbud, dan penyedia layanan cloud.

Pada perangkat yang dikelola tim, pengamanan dilakukan melalui enkripsi disk dan penguncian layar. Sementara itu, perangkat operasional menggunakan pemisahan akun pengguna dan pembatasan penyimpanan file CSV mentah.

Keamanan fisik pusat data dan server cloud menjadi tanggung jawab penyedia layanan masing-masing, seperti Supabase dan penyedia hosting Streamlit.

<img width="3084" height="964" alt="mermaid-diagram (10)" src="https://github.com/user-attachments/assets/3475a728-4667-40d1-8165-2bf07448d1de" />


## 5. Keamanan Aplikasi Web dan Server

### 5.1 Pengamanan Aplikasi Web

Pengamanan aplikasi web dilakukan dengan memperhatikan potensi kerentanan yang dapat memengaruhi akses pengguna dan pengelolaan data.

| Potensi Kerentanan | Penerapan Pengamanan |
|---|---|
| Broken Access Control | Pemeriksaan role admin diterapkan pada akses dashboard dan fungsi penyimpanan data. |
| SQL Injection | Query database menggunakan parameter agar input pengguna tidak langsung digabungkan ke dalam perintah SQL. |
| Cross-Site Scripting (XSS) | Data yang ditampilkan melalui HTML diproses dengan escaping untuk mencegah interpretasi input sebagai elemen atau skrip HTML. |
| File Upload Vulnerability | File CSV melewati pemeriksaan struktur, format, dan validasi data sebelum diproses. |
| Kebocoran Informasi | Pesan kesalahan dibatasi agar tidak menampilkan kredensial maupun detail teknis sensitif. |

### 5.2 Pengamanan Proses Unggah Data

Fitur unggah data memungkinkan admin menambahkan data transaksi dan melakukan koreksi terhadap data sebelumnya. Untuk menjaga integritas data, proses unggah dilengkapi validasi file, cleaning, pemeriksaan data tidak valid, preview, dan konfirmasi sebelum penyimpanan.

Pemeriksaan hak akses dilakukan kembali pada fungsi penyimpanan untuk memastikan proses perubahan data hanya dapat dijalankan oleh admin.

**Gambar 4. Flowchart Pengamanan Proses Unggah Data**

<img width="1364" height="3350" alt="mermaid-diagram (11)" src="https://github.com/user-attachments/assets/62cbe557-d86c-468f-be43-259a5f1f7600" />

### 5.3 Pengamanan Server dan Komponen Sistem

Pengamanan server dan komponen sistem dilakukan melalui beberapa aspek berikut:

1. **Konfigurasi aplikasi:** pengaturan keamanan bawaan Streamlit, termasuk perlindungan XSRF, dipertahankan.
2. **Pembatasan akses:** dashboard menggunakan autentikasi dan otorisasi untuk membatasi tindakan pengguna.
3. **Koneksi database:** komunikasi dengan PostgreSQL menggunakan SSL.
4. **Perlindungan konfigurasi:** informasi rahasia disimpan dalam pengelolaan secrets, bukan di dalam source code.
5. **Artefak model:** file model prediksi ditempatkan pada direktori proyek yang akses tulisnya dibatasi.
6. **Validasi dependensi:** dependensi aplikasi perlu diperiksa untuk mengidentifikasi komponen yang memiliki kerentanan keamanan.

## 6. Hukum, Standar, dan Etika Keamanan Informasi

### 6.1 Acuan Peraturan

Penerapan keamanan informasi pada proyek Starbud memperhatikan beberapa peraturan yang relevan.

| Peraturan | Keterkaitan dengan Proyek |
|---|---|
| UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi | Menjadi acuan dalam pengelolaan data pribadi, pembatasan akses, dan perlindungan informasi pengguna. |
| UU No. 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik beserta perubahannya | Menjadi acuan terkait penggunaan sistem elektronik dan larangan akses tanpa hak. |
| PP No. 71 Tahun 2019 tentang Penyelenggaraan Sistem dan Transaksi Elektronik | Menjadi acuan mengenai penyelenggaraan sistem elektronik yang andal, aman, dan bertanggung jawab. |

Dalam proyek ini, dataset transaksi yang digunakan tidak memuat identitas pribadi pelanggan. Namun, informasi email admin pada riwayat unggah tetap perlu diperlakukan sebagai data pribadi sehingga aksesnya dibatasi.

### 6.2 Standar Keamanan Informasi

Beberapa standar dan kerangka kerja yang menjadi referensi dalam dokumentasi keamanan meliputi:

- **ISO/IEC 27001:** sistem manajemen keamanan informasi.
- **ISO/IEC 27002:** panduan penerapan kontrol keamanan informasi.
- **OWASP Top 10:** referensi risiko keamanan aplikasi web.
- **OWASP ASVS:** acuan verifikasi keamanan aplikasi.
- **NIST Cybersecurity Framework:** kerangka kerja untuk mengidentifikasi, melindungi, mendeteksi, merespons, dan memulihkan insiden keamanan.

### 6.3 Etika Pengelolaan Informasi

Pengelolaan data dalam proyek Starbud memperhatikan prinsip etika berikut:

1. Data penjualan merupakan informasi bisnis milik mitra dan tidak boleh disebarluaskan tanpa izin.
2. Kredensial database dan akses admin tidak boleh dibagikan kepada pihak yang tidak berkepentingan.
3. Pengujian keamanan hanya dilakukan pada sistem yang memiliki izin pengujian.
4. Data yang digunakan dalam dokumentasi atau laporan harus memperhatikan kerahasiaan informasi mitra.
5. Informasi pribadi yang tidak diperlukan tidak boleh dikumpulkan atau disimpan secara berlebihan.

## 7. Pengujian Keamanan Sistem

Pengujian keamanan dilakukan untuk memastikan mekanisme autentikasi, otorisasi, dan perlindungan akses pada Dashboard Analitik Starbud berjalan sesuai dengan tujuan pengembangan.

Pengujian dilakukan secara etis pada lingkungan yang telah memperoleh izin dengan menggunakan akun dan data pengujian. Pemeriksaan difokuskan pada pembatasan akses dashboard berdasarkan hak pengguna serta perlindungan proses pengunggahan dan penyimpanan data.

### 7.1. Skenario Pengujian

| No. | Aspek Pengujian | Skenario Pengujian | Hasil yang Diharapkan |
|---|---|---|---|
| 1 | Autentikasi | Mengakses dashboard tanpa sesi login atau tiket akses yang valid | Akses dashboard ditolak |
| 2 | Otorisasi Admin | Mengakses dashboard menggunakan akun admin | Dashboard dapat diakses |
| 3 | Otorisasi Non-admin | Mengakses dashboard menggunakan akun non-admin | Akses dashboard ditolak |
| 4 | Validitas JWT | Menggunakan tiket JWT yang telah kedaluwarsa | Akses ditolak |
| 5 | Pencegahan penggunaan ulang token | Menggunakan kembali `jti` dari tiket yang telah digunakan | Penggunaan ulang tiket ditolak |
| 6 | Validasi file | Mengunggah CSV dengan struktur atau isi yang tidak sesuai | File atau baris yang tidak valid ditangani sesuai aturan validasi |
| 7 | Perlindungan proses penyimpanan | Memeriksa otorisasi sebelum data hasil unggahan disimpan | Proses penyimpanan hanya dapat dilakukan setelah pemeriksaan hak akses admin |

### 7.2. Hasil Pengujian

Berdasarkan pengujian yang telah dilakukan, hasil pengujian akses pengguna didokumentasikan sebagai berikut.

| ID Pengujian | Skenario | Hasil Aktual | Status |
|---|---|---|---|
| SEC-01 | Akses oleh admin | Admin berhasil mengakses Dashboard Analitik Starbud setelah melalui autentikasi website. | **Lulus** |
| SEC-02 | Akses oleh non-admin | Sistem menolak akses dashboard bagi pengguna yang tidak memiliki hak akses admin. | **Lulus** |

### 7.3. Bukti Implementasi Keamanan

Selain pengujian melalui antarmuka, mekanisme keamanan juga diterapkan pada kode aplikasi.

**1. Pembatasan akses dashboard**

Pemeriksaan akses admin dilakukan sebelum aplikasi memuat data dan menampilkan fitur dashboard.

```python
ADMIN = akses.pastikan_admin()
```

Fungsi tersebut memastikan pengguna harus memiliki sesi atau tiket akses yang valid serta hak akses admin sebelum dapat melanjutkan penggunaan dashboard.

**2. Pemeriksaan hak akses sebelum penyimpanan data**

Proses penyimpanan data hasil unggahan dilindungi dengan pemeriksaan hak akses admin.

```python
def _simpan(prev):
    admin = akses.wajib_admin()
    db.simpan(...)
```

Pemeriksaan tersebut dilakukan sebelum fungsi penyimpanan database dijalankan sehingga proses penyimpanan tidak hanya bergantung pada tampilan antarmuka.

**3. Verifikasi tiket JWT**

Tiket akses yang diterbitkan oleh website diverifikasi pada aplikasi Streamlit. Pemeriksaan mencakup algoritma tanda tangan, identitas pengguna, issuer, audience, masa berlaku, dan identitas unik tiket (`jti`).

**4. Pemeriksaan role pengguna**

Selain memeriksa klaim pada tiket JWT, aplikasi melakukan pemeriksaan hak akses pengguna ke database Supabase. Dengan demikian, klaim role pada tiket tidak menjadi satu-satunya dasar pemberian akses.

### 7.4. Dokumentasi Hasil Pengujian

**SEC-01 — Pengujian Akses oleh Admin**

Menunjukkan bahwa pengguna dengan hak akses admin berhasil memasuki Dashboard Analitik Starbud.

<img width="3200" height="1860" alt="image" src="https://github.com/user-attachments/assets/42ec6dfb-3140-4fbf-b650-241ad7d8c5ef" />

**SEC-02 — Pengujian Penolakan Akses oleh Non-admin**

Menunjukkan bahwa pengguna tanpa hak akses admin tidak dapat memasuki Dashboard Analitik Starbud.

<img width="3200" height="1902" alt="Cuplikan layar 2026-12-17 205124" src="https://github.com/user-attachments/assets/297b1a7e-50f3-462b-9b41-c01787f966a7" />

### 7.5 Pengujian Keamanan Menggunakan OWASP ZAP

Pengujian keamanan tambahan dilakukan menggunakan OWASP ZAP untuk mengidentifikasi potensi kerentanan pada aplikasi web Dashboard Analitik Starbud. Pengujian dilakukan pada lingkungan pengujian yang telah memperoleh izin, dengan menggunakan alamat dashboard dan akun pengujian.

Pengujian menggunakan fitur **Automated Scan** atau **Baseline Scan** yang berfokus pada pemeriksaan pasif terhadap respons aplikasi, konfigurasi keamanan, dan informasi yang berpotensi terekspos. Pengujian ini tidak dimaksudkan untuk mengeksploitasi atau mengubah data produksi.

Aspek yang diperiksa meliputi:

| No. | Aspek Pemeriksaan | Tujuan |
|---|---|---|
| 1 | Security Headers | Memeriksa keberadaan header keamanan HTTP. |
| 2 | Cookie Security | Memeriksa atribut keamanan cookie, seperti Secure dan HttpOnly apabila digunakan. |
| 3 | Information Disclosure | Mengidentifikasi informasi teknis yang berpotensi terekspos melalui respons aplikasi. |
| 4 | Cross-Site Scripting (XSS) | Mengidentifikasi indikasi input atau keluaran yang berpotensi menimbulkan XSS. |
| 5 | Konfigurasi Keamanan | Memeriksa konfigurasi aplikasi web yang berpotensi menimbulkan risiko keamanan. |

Hasil pemindaian digunakan sebagai bahan evaluasi untuk menentukan tingkat risiko dan tindakan perbaikan yang diperlukan.

**Dokumentasi Pengujian:**

- Tanggal pengujian: [Isi tanggal]
- Versi OWASP ZAP: [Isi versi]
- Target pengujian: [Isi URL lingkungan pengujian]
- Jenis pemindaian: Baseline Scan / Passive Scan
- Hasil pemindaian: [Lampirkan laporan atau tangkapan layar]

### 7.6 Evaluasi Temuan dan Rencana Perbaikan

Temuan dari OWASP ZAP dikelompokkan berdasarkan tingkat risiko, yaitu High, Medium, Low, dan Informational. Setiap temuan diperiksa kembali untuk memastikan relevansinya dengan kondisi aplikasi Starbud.

Temuan dengan prioritas tinggi perlu ditangani terlebih dahulu karena berpotensi memberikan dampak signifikan terhadap keamanan aplikasi atau data.

| ID | Temuan | Tingkat Risiko | Dampak | Rencana Perbaikan | Status |
|---|---|---|---|---|---|
| ZAP-01 | [Diisi berdasarkan hasil pemindaian] | [High/Medium/Low] | [Dampak terhadap sistem] | [Tindakan perbaikan] | [Terbuka/Selesai] |
| ZAP-02 | [Diisi berdasarkan hasil pemindaian] | [High/Medium/Low] | [Dampak terhadap sistem] | [Tindakan perbaikan] | [Terbuka/Selesai] |

Perbaikan dilakukan berdasarkan prioritas risiko. Setelah tindakan perbaikan diterapkan, pemindaian ulang dilakukan untuk memastikan temuan telah ditangani. Apabila terdapat temuan yang belum dapat diperbaiki, temuan tersebut dicatat beserta alasan dan rencana tindak lanjutnya.

## 8. Penanganan Insiden Keamanan Informasi

### 8.1 Prosedur Penanganan Insiden

Penanganan insiden keamanan mengacu pada tahapan respons insiden yang mencakup persiapan, deteksi, penahanan, penghapusan penyebab, pemulihan, dan evaluasi.

Tahapan ini digunakan sebagai pedoman apabila terjadi permasalahan seperti kebocoran kredensial database, akses tanpa izin, perubahan data yang tidak sah, maupun gangguan layanan.

<img width="1990" height="1176" alt="mermaid-diagram (12)" src="https://github.com/user-attachments/assets/bdb6c447-0dd9-4f6c-8321-7f3691827891" />


### 8.2 Contoh Penanganan Kebocoran Kredensial Database

Salah satu contoh insiden yang perlu diantisipasi adalah kebocoran connection string atau password database. Jika kredensial ditemukan pada source code publik atau media yang tidak aman, tindakan penanganan dilakukan sebagai berikut:

1. Mengidentifikasi sumber dan waktu terjadinya kebocoran.
2. Melakukan rotasi password database dan mencabut kredensial lama.
3. Memeriksa log akses database dan riwayat unggah untuk mengetahui kemungkinan akses tidak sah.
4. Memeriksa perubahan data yang terjadi selama periode kebocoran.
5. Melakukan pemulihan menggunakan backup apabila ditemukan perubahan data yang tidak sah.
6. Membersihkan riwayat Git yang mengandung kredensial dan mengaktifkan pemindaian secrets.
7. Mendokumentasikan dampak, penyebab, dan tindakan perbaikan.

<img width="600" height="2544" alt="mermaid-diagram (13)" src="https://github.com/user-attachments/assets/08567d5f-e7e6-4a2c-9d7f-f12b0aa16930" />

### 8.3 Dokumentasi Insiden

Setiap insiden perlu dicatat agar proses evaluasi dan perbaikan dapat dilakukan secara terstruktur.

| Komponen | Keterangan |
|---|---|
| ID Insiden | Identitas unik insiden |
| Waktu Kejadian | Tanggal dan waktu insiden ditemukan |
| Jenis Insiden | Kebocoran kredensial, akses tidak sah, manipulasi data, atau gangguan layanan |
| Dampak | Aset dan layanan yang terdampak |
| Penyebab | Faktor yang menyebabkan insiden |
| Tindakan Penanganan | Langkah penahanan, perbaikan, dan pemulihan |
| Status | Dalam penanganan atau selesai |

## 9. Kesimpulan

Penerapan keamanan sistem informasi pada dashboard Starbud mencakup pengendalian akses admin, autentikasi melalui website dan JWT, perlindungan kredensial database, validasi data, pengamanan aplikasi, serta pembagian tanggung jawab keamanan fisik perangkat dan infrastruktur cloud.

Selain penerapan kontrol keamanan, dokumentasi ini juga mencakup identifikasi risiko, acuan peraturan dan standar, skenario pengujian keamanan, serta prosedur penanganan insiden. Keseluruhan aspek tersebut bertujuan menjaga kerahasiaan, integritas, dan ketersediaan informasi dalam penggunaan dashboard analisis Starbud.

