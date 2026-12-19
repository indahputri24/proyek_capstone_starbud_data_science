# Dokumentasi Tata Kelola Teknologi Informasi

## Daftar Isi

1. [Pendahuluan](#1-pendahuluan)
   - [1.1 Latar Belakang](#11-latar-belakang)
   - [1.2 Tujuan](#12-tujuan)
   - [1.3 Ruang Lingkup](#13-ruang-lingkup)
2. [Identifikasi Stakeholder](#2-identifikasi-stakeholder)
   - [2.1 Identifikasi Stakeholder](#21-identifikasi-stakeholder)
   - [2.2 Hubungan Antarstakeholder](#22-hubungan-antarstakeholder)
3. [Prinsip dan Komponen Tata Kelola TI COBIT 2019](#3-prinsip-dan-komponen-tata-kelola-ti-cobit-2019)
   - [3.1 Prinsip Tata Kelola TI](#31-prinsip-tata-kelola-ti)
   - [3.2 Komponen Sistem Tata Kelola](#32-komponen-sistem-tata-kelola)
4. [Area Fokus dan Faktor Desain COBIT 2019](#4-area-fokus-dan-faktor-desain-cobit-2019)
   - [4.1 Area Fokus](#41-area-fokus)
   - [4.2 Faktor Desain](#42-faktor-desain)
5. [Goal Cascade COBIT 2019](#5-goal-cascade-cobit-2019)
   - [5.1 Identifikasi Tujuan Bisnis](#51-identifikasi-tujuan-bisnis)
   - [5.2 Penyelarasan Tujuan Bisnis dan Tujuan TI](#52-penyelarasan-tujuan-bisnis-dan-tujuan-ti)
6. [Analisis Domain EDM (Evaluate, Direct and Monitor)](#6-analisis-domain-edm-evaluate-direct-and-monitor)
   - [6.1 EDM02 – Ensured Benefits Delivery](#61-edm02--ensured-benefits-delivery)
   - [6.2 EDM03 – Ensured Risk Optimization](#62-edm03--ensured-risk-optimization)
7. [Analisis Domain APO dan BAI](#7-analisis-domain-apo-dan-bai)
   - [7.1 APO02 – Managed Strategy](#71-apo02--managed-strategy)
   - [7.2 APO07 – Managed Human Resources](#72-apo07--managed-human-resources)
   - [7.3 BAI03 – Managed Solutions Identification and Build](#73-bai03--managed-solutions-identification-and-build)
   - [7.4 BAI07 – Managed IT Change Acceptance and Transitioning](#74-bai07--managed-it-change-acceptance-and-transitioning)
8. [Analisis Domain DSS dan MEA](#8-analisis-domain-dss-dan-mea)
   - [8.1 DSS05 – Managed Security Services](#81-dss05--managed-security-services)
   - [8.2 MEA01 – Managed Performance and Conformance Monitoring](#82-mea01--managed-performance-and-conformance-monitoring)
   - [8.3 MEA02 – Managed System of Internal Control](#83-mea02--managed-system-of-internal-control)
   - [8.4 Rekapitulasi Pemetaan Domain COBIT 2019 terhadap Bukti Proyek](#84-rekapitulasi-pemetaan-domain-cobit-2019-terhadap-bukti-proyek)
9. [Rekomendasi Tata Kelola TI](#9-rekomendasi-tata-kelola-ti)
10. [Evaluasi](#10-evaluasi)

## 1. Pendahuluan

### 1.1 Latar Belakang

Proyek Capstone ASAH 2026 – Starbud merupakan proyek pengembangan sistem digital untuk mendukung pengelolaan usaha Warkop Starbud. Salah satu bagian dari sistem yang dikembangkan adalah dashboard admin yang menyediakan informasi mengenai analisis produk, penjualan, detail data, dan hasil model prediksi.

Pengembangan dashboard melibatkan tim Data Science dan Full-Stack yang bekerja sama dalam menentukan kebutuhan fitur, mengembangkan sistem, serta melakukan pengujian. Dashboard juga dilengkapi autentikasi untuk membatasi akses pengguna.

Dalam proyek ini, konsep Tata Kelola Teknologi Informasi diterapkan melalui analisis menggunakan kerangka COBIT 2019. Pembahasan mencakup identifikasi stakeholder, pembagian tanggung jawab, penyelarasan tujuan bisnis dengan tujuan TI, serta analisis pengelolaan dan pengendalian sistem.

### 1.2 Tujuan

Dokumentasi ini bertujuan untuk:
- Mengidentifikasi stakeholder yang terlibat dalam pengembangan dan penggunaan dashboard Starbud.
- Mengidentifikasi prinsip dan komponen tata kelola TI berdasarkan COBIT 2019.
- Menganalisis hubungan antara tujuan bisnis dan tujuan TI melalui pendekatan goal cascade.
- Menganalisis domain tata kelola dan manajemen COBIT 2019 yang relevan dengan proyek.
- Menyusun rekomendasi untuk meningkatkan pengelolaan dashboard admin Starbud.

### 1.3 Ruang Lingkup

Pembahasan difokuskan pada pengelolaan dashboard admin Starbud, meliputi penentuan kebutuhan fitur, pembagian tanggung jawab tim, pengelolaan data, autentikasi, pengembangan dan pengujian sistem, serta evaluasi model prediksi.

---

## 2. Identifikasi Stakeholder

Stakeholder merupakan pihak yang memiliki keterlibatan dan kepentingan dalam pengembangan maupun penggunaan teknologi informasi pada proyek Starbud.

### 2.1 Identifikasi Stakeholder

| Stakeholder | Peran dan Tanggung Jawab |
|---|---|
| Pemilik/Pengelola Starbud | Menyampaikan kebutuhan bisnis dan informasi yang diperlukan untuk mendukung pengelolaan usaha. |
| Admin Starbud | Menggunakan dashboard untuk mengakses informasi produk, penjualan, data, dan hasil prediksi. |
| Tim Data Science | Menyiapkan dan mengolah data, melakukan analisis, mengembangkan model prediksi, serta menyediakan visualisasi analitik. |
| Tim Full-Stack | Mengembangkan aplikasi, menangani autentikasi, serta mengintegrasikan dashboard dengan database. |
| Mentor Capstone | Memberikan arahan, bimbingan, dan evaluasi selama pelaksanaan proyek. |

### 2.2 Hubungan Antarstakeholder

Kebutuhan fitur dashboard ditentukan melalui diskusi antara tim Data Science dan Full-Stack dengan mempertimbangkan kebutuhan proyek. Pemilik Starbud berperan menyampaikan kebutuhan bisnis, sedangkan tim teknis menerjemahkannya menjadi kebutuhan sistem sesuai ruang lingkup masing-masing.

Admin menjadi pengguna dashboard yang telah dilengkapi autentikasi. Sementara itu, mentor memberikan bimbingan dan evaluasi selama pelaksanaan proyek.

<img width="1674" height="1112" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/8b5d0d81-8a79-4a43-b1c0-4ad17e40271b" />

---

## 3. Prinsip dan Komponen Tata Kelola TI COBIT 2019

### 3.1 Prinsip Tata Kelola TI

COBIT 2019 memiliki prinsip yang menjadi dasar dalam merancang sistem tata kelola dan manajemen TI. Beberapa prinsip yang relevan dengan proyek Starbud dijelaskan sebagai berikut.

| Prinsip | Keterkaitan dengan Proyek Starbud |
|---|---|
| Provide Stakeholder Value | Pengembangan dashboard diarahkan untuk menyediakan informasi produk dan penjualan yang dapat membantu pengelolaan usaha. |
| Holistic Approach | Pengembangan dashboard melibatkan data, aplikasi, database, autentikasi, dan sumber daya manusia dari beberapa tim. |
| Dynamic Governance System | Kebutuhan fitur dan pengembangan sistem disesuaikan melalui diskusi dan evaluasi selama pelaksanaan proyek. |
| Governance Distinct from Management | Pengelolaan kebutuhan bisnis menjadi dasar arah pengembangan, sedangkan tim teknis menjalankan kegiatan pengembangan sistem sesuai tanggung jawabnya. |
| Tailored to Enterprise Needs | Pengelolaan TI disesuaikan dengan skala usaha Starbud dan kebutuhan dashboard admin. |
| End-to-End Governance System | Pengembangan dashboard mempertimbangkan keterkaitan kebutuhan bisnis, pengolahan data, aplikasi, database, dan pengguna. |

### 3.2 Komponen Sistem Tata Kelola

COBIT 2019 memiliki tujuh komponen yang saling berhubungan untuk mendukung efektivitas sistem tata kelola TI. Keterkaitannya dengan proyek Starbud dijelaskan sebagai berikut.

| Komponen COBIT 2019 | Keterkaitan dengan Proyek Starbud |
|---|---|
| Processes | Kegiatan pengolahan data, pengembangan dashboard, pengujian fitur, integrasi, dan evaluasi model prediksi. |
| Organizational Structures | Keterlibatan pemilik Starbud, admin, tim Data Science, tim Full-Stack, dan mentor capstone. |
| Principles, Policies and Frameworks | Pengelolaan proyek mengacu pada pembagian tanggung jawab dan ruang lingkup kerja tim. |
| Information | Data transaksi, data produk, data stok, hasil analisis, dan keluaran model prediksi. |
| Culture, Ethics and Behavior | Kolaborasi, komunikasi, dan koordinasi antartim dalam menentukan kebutuhan serta menyelesaikan pekerjaan. |
| People, Skills and Competencies | Kompetensi pengolahan data, analisis, pemodelan, pengembangan aplikasi, dan pengelolaan database. |
| Services, Infrastructure and Applications | Dashboard berbasis Streamlit, database PostgreSQL melalui Supabase, dan mekanisme autentikasi. |

---

## 4. Area Fokus dan Faktor Desain COBIT 2019

### 4.1 Area Fokus

Area fokus merupakan bidang tertentu yang menjadi perhatian dalam penerapan tata kelola TI. Pada proyek Starbud, pembahasan difokuskan pada pengelolaan dashboard analitik untuk mendukung kebutuhan informasi usaha.

Aspek yang menjadi perhatian meliputi:
- Pengelolaan data transaksi dan produk.
- Keamanan akses dashboard admin.
- Keandalan fitur dan integrasi sistem.
- Kualitas hasil analisis dan model prediksi.
- Pemantauan serta evaluasi sistem.

### 4.2 Faktor Desain

Faktor desain digunakan untuk menyesuaikan sistem tata kelola dengan karakteristik dan kebutuhan organisasi. Berikut identifikasi faktor desain yang berkaitan dengan proyek Starbud.

| Faktor Desain | Kondisi Proyek Starbud |
|---|---|
| Enterprise Strategy | Mendukung pengelolaan usaha melalui informasi produk, penjualan, dan prediksi. |
| Enterprise Goals | Menyediakan informasi yang dapat membantu proses pengambilan keputusan usaha. |
| Risk Profile | Memperhatikan risiko kesalahan data, akses tidak sah, kegagalan integrasi, dan ketidakakuratan prediksi. |
| I&T-Related Issues | Memperhatikan kualitas data, pengelolaan database, autentikasi, serta fungsi dashboard. |
| Threat Landscape | Mempertimbangkan risiko keamanan terhadap akses dan data yang dikelola sistem. |
| Compliance Requirements | Memperhatikan pengelolaan data dan pembatasan akses sesuai kebutuhan proyek. |
| Role of IT | TI berperan sebagai pendukung proses pengelolaan usaha melalui dashboard analitik. |
| Sourcing Model for IT | Pengembangan sistem dilakukan melalui kolaborasi tim Data Science dan Full-Stack. |
| IT Implementation Methods | Pengembangan dilakukan secara bertahap melalui diskusi, implementasi, dan pengujian. |
| Technology Adoption Strategy | Memanfaatkan Streamlit dan Supabase PostgreSQL sebagai teknologi pendukung dashboard. |
| Enterprise Size | Sistem dikembangkan untuk mendukung kebutuhan UMKM Starbud. |

Faktor desain tersebut menjadi pertimbangan dalam menentukan aspek tata kelola TI yang sesuai dengan kebutuhan dan kondisi proyek Starbud.

---

## 5. Goal Cascade COBIT 2019

### 5.1 Identifikasi Tujuan Bisnis

Tujuan bisnis yang menjadi dasar pengembangan dashboard Starbud adalah mendukung pengelolaan usaha melalui penyediaan informasi produk, penjualan, dan hasil prediksi. Informasi tersebut diharapkan dapat membantu pemilik atau pengelola memahami kondisi usaha dan mempertimbangkan keputusan operasional.

### 5.2 Penyelarasan Tujuan Bisnis dan Tujuan TI

Pemetaan tujuan bisnis dan tujuan TI dilakukan dengan mengacu pada COBIT 2019. Tujuan bisnis Starbud dalam mendukung pengelolaan usaha melalui informasi produk, penjualan, dan prediksi dikaitkan dengan Enterprise Goals dan Alignment Goals yang relevan.

| Tingkatan | Kode | Tujuan | Keterkaitan dengan Starbud |
|---|---|---|---|
| Enterprise Goal | EG08 | Optimization of Internal Business Process | Mendukung proses pengelolaan usaha melalui informasi yang lebih terstruktur. |
| Alignment Goal | AG05 | Delivery of I&T Services in Line with Business Requirements | Dashboard dikembangkan berdasarkan kebutuhan informasi dan fitur yang dibahas oleh tim. |
| Alignment Goal | AG07 | Security of Information, Processing Infrastructure and Applications | Dashboard menggunakan autentikasi untuk membatasi akses admin. |
| Alignment Goal | AG09 | Delivery of Programs on Time, Within Budget and Meeting Requirements and Quality Standards | Pengembangan dan pengujian fitur dilakukan untuk memastikan sistem sesuai dengan ruang lingkup serta kebutuhan proyek. |

<img width="2114" height="1236" alt="mermaid-diagram (1)" src="https://github.com/user-attachments/assets/ab003727-624b-4923-b086-07ca1425a7c2" />

---

## 6. Analisis Domain EDM (Evaluate, Direct and Monitor)

Domain EDM merupakan domain tata kelola yang berfokus pada evaluasi, pengarahan, dan pemantauan penggunaan TI untuk memastikan kesesuaiannya dengan tujuan organisasi.

### 6.1 EDM02 – Ensured Benefits Delivery

**Tujuan:** Memastikan manfaat dari penggunaan teknologi informasi dapat diperoleh sesuai kebutuhan organisasi.

**Analisis pada Starbud:**

Dashboard admin dikembangkan untuk menyediakan informasi analisis produk, penjualan, dan hasil prediksi. Informasi tersebut ditujukan untuk membantu pemilik atau pengelola memahami kondisi usaha dan mendukung pertimbangan keputusan.

Pengembangan model prediksi juga dievaluasi menggunakan metrik untuk mengetahui kualitas hasil prediksi. Dengan demikian, manfaat sistem tidak hanya dilihat dari tersedianya fitur, tetapi juga dari relevansi informasi dan kualitas keluaran analitik.

### 6.2 EDM03 – Ensured Risk Optimization

**Tujuan:** Memastikan risiko yang berkaitan dengan penggunaan teknologi informasi dapat diidentifikasi dan dikelola.

**Analisis pada Starbud:**

Beberapa risiko yang relevan dengan dashboard Starbud meliputi:
- Risiko akses tidak sah terhadap dashboard dan data.
- Risiko kesalahan atau ketidaksesuaian data transaksi.
- Risiko kegagalan proses unggah dan integrasi database.
- Risiko hasil prediksi yang kurang akurat akibat keterbatasan data.

Dashboard telah menggunakan autentikasi untuk membatasi akses admin. Selain itu, pengujian fitur dan integrasi dilakukan untuk memeriksa fungsi sistem. Evaluasi model prediksi menggunakan metrik juga menjadi salah satu cara untuk mengetahui keterbatasan hasil pemodelan.

---

## 7. Analisis Domain APO dan BAI

### 7.1 APO02 – Managed Strategy

**Tujuan:** Mengelola strategi TI agar selaras dengan tujuan dan kebutuhan organisasi.

**Analisis pada Starbud:**

Pengembangan dashboard dilakukan berdasarkan kebutuhan informasi usaha yang diterjemahkan menjadi fitur analisis produk, analisis penjualan, detail data, dan model prediksi. Penentuan kebutuhan fitur dilakukan melalui diskusi antara tim Data Science dan Full-Stack agar pengembangan sistem sesuai dengan ruang lingkup proyek.

### 7.2 APO07 – Managed Human Resources

**Tujuan:** Mengelola sumber daya manusia dan kompetensi yang diperlukan dalam pelaksanaan kegiatan TI.

**Analisis pada Starbud:**

Pelaksanaan proyek melibatkan tim Data Science dan Full-Stack dengan pembagian tanggung jawab berdasarkan kompetensi masing-masing. Tim Data Science berfokus pada pengolahan data, analisis, dan model prediksi, sedangkan tim Full-Stack menangani pengembangan aplikasi, autentikasi, dan integrasi database.

### 7.3 BAI03 – Managed Solutions Identification and Build

**Tujuan:** Mengelola identifikasi dan pembangunan solusi TI untuk memenuhi kebutuhan organisasi.

**Analisis pada Starbud:**

Dashboard admin dikembangkan menggunakan Streamlit dan terhubung dengan database PostgreSQL melalui Supabase. Pengembangan mencakup fitur analisis produk, penjualan, detail data, model prediksi, serta unggah data.

Proses unggah dilengkapi validasi dan tahapan pengolahan data agar data yang dimasukkan dapat digunakan dalam sistem. Fitur tersebut memungkinkan admin menambahkan data baru maupun melakukan koreksi terhadap data sebelumnya sesuai mekanisme yang tersedia.

### 7.4 BAI07 – Managed IT Change Acceptance and Transitioning

**Tujuan:** Mengelola penerimaan dan transisi perubahan TI sebelum solusi digunakan.

**Analisis pada Starbud:**

Pengujian fitur dan integrasi dilakukan untuk memeriksa kesesuaian fungsi dashboard dengan kebutuhan proyek. Pengujian tersebut mencakup pemeriksaan fungsi fitur dan keterhubungan antarkomponen sistem sebelum dashboard digunakan oleh admin.

**Gambar 3. Diagram Pembagian Tanggung Jawab Pengembangan Dashboard**

<img width="2674" height="1456" alt="mermaid-diagram (2)" src="https://github.com/user-attachments/assets/1eb9c55c-1a60-4b3e-8126-b6e6d710b5d7" />

---

## 8. Analisis Domain DSS dan MEA

### 8.1 DSS05 – Managed Security Services

**Tujuan:** Mengelola layanan keamanan untuk melindungi informasi dan sistem TI.

**Analisis pada Starbud:**

Dashboard admin telah menggunakan autentikasi atau mekanisme login untuk membatasi akses pengguna. Dengan mekanisme tersebut, dashboard tidak ditujukan untuk diakses secara bebas oleh pengunjung website. Pembatasan akses ini menjadi salah satu bentuk pengendalian keamanan yang diterapkan pada sistem.

### 8.2 MEA01 – Managed Performance and Conformance Monitoring

**Tujuan:** Memantau kinerja dan kesesuaian sistem TI terhadap kebutuhan serta target yang ditetapkan.

**Analisis pada Starbud:**

Pemantauan kinerja dilakukan melalui pengujian fitur dan integrasi dashboard. Selain itu, kualitas model prediksi dievaluasi menggunakan metrik evaluasi untuk mengetahui tingkat kesalahan dan kemampuan model dalam menghasilkan prediksi.

Hasil evaluasi tersebut dapat digunakan sebagai dasar untuk menilai apakah keluaran model sudah cukup mendukung kebutuhan analisis Starbud.

### 8.3 MEA02 – Managed System of Internal Control

**Tujuan:** Memantau dan mengevaluasi pengendalian internal dalam sistem TI.

**Analisis pada Starbud:**

Pengendalian internal pada dashboard mencakup pembatasan akses melalui autentikasi dan validasi pada proses unggah data. Proses pengujian fitur dan integrasi juga membantu memeriksa apakah fungsi sistem berjalan sesuai dengan kebutuhan yang telah ditentukan.

### 8.4 Rekapitulasi Pemetaan Domain COBIT 2019 terhadap Bukti Proyek

Tabel berikut merangkum keterkaitan domain tata kelola dan manajemen COBIT 2019 dengan aktivitas serta bukti penerapannya pada proyek dashboard admin Starbud.

| Domain | Proses COBIT 2019 | Penerapan pada Proyek Starbud | Bukti Penerapan |
|---|---|---|---|
| **EDM** | EDM02 – Ensured Benefits Delivery | Penyediaan informasi analisis produk, penjualan, dan prediksi untuk mendukung kebutuhan pengelola. | Fitur Analisis Produk, Analisis Penjualan, dan Model Prediksi pada dashboard. |
| **EDM** | EDM03 – Ensured Risk Optimization | Identifikasi risiko akses tidak sah, ketidaksesuaian data, kegagalan integrasi, dan ketidakakuratan prediksi. | Autentikasi admin, validasi unggah data, pengujian integrasi, dan evaluasi model. |
| **APO** | APO02 – Managed Strategy | Penyelarasan pengembangan dashboard dengan kebutuhan informasi usaha Starbud. | Hasil diskusi kebutuhan fitur antara tim Data Science dan Full-Stack. |
| **APO** | APO07 – Managed Human Resources | Pembagian pekerjaan berdasarkan kompetensi dan tanggung jawab masing-masing tim. | Identifikasi stakeholder dan pembagian tanggung jawab pada Bagian 2. |
| **BAI** | BAI03 – Managed Solutions Identification and Build | Pengembangan dashboard analitik, pengelolaan data, dan integrasi dengan database. | Implementasi Streamlit, Supabase PostgreSQL, serta fitur unggah dan analisis data. |
| **BAI** | BAI07 – Managed IT Change Acceptance and Transitioning | Pengujian fungsi dan integrasi untuk memastikan sistem berjalan sesuai kebutuhan. | Dokumentasi pengujian fitur dan integrasi dashboard. |
| **DSS** | DSS05 – Managed Security Services | Pembatasan akses dashboard melalui autentikasi admin. | Implementasi mekanisme login dan pembatasan akses dashboard. |
| **MEA** | MEA01 – Managed Performance and Conformance Monitoring | Pemantauan kinerja dashboard dan evaluasi kualitas model prediksi. | Hasil pengujian fitur serta metrik evaluasi model seperti MAE, WAPE, dan R². |
| **MEA** | MEA02 – Managed System of Internal Control | Penerapan pengendalian akses dan validasi pada proses pengelolaan data. | Autentikasi admin dan validasi unggah data. |

Pemetaan tersebut menunjukkan bahwa aktivitas pengembangan dashboard Starbud memiliki keterkaitan dengan lima domain COBIT 2019, mulai dari evaluasi manfaat dan risiko, perencanaan, pembangunan solusi, pengelolaan keamanan, hingga pemantauan dan pengendalian sistem.

---

## 9. Rekomendasi Tata Kelola TI

Berdasarkan analisis terhadap kondisi proyek, beberapa rekomendasi berikut dapat dipertimbangkan untuk meningkatkan pengelolaan dashboard Starbud.

| Aspek | Kondisi Saat Ini | Rekomendasi |
|---|---|---|
| Pengelolaan Akses | Dashboard telah menggunakan autentikasi untuk membatasi akses admin. | Melakukan evaluasi berkala terhadap hak akses dan memastikan akun hanya diberikan kepada pengguna yang berwenang. |
| Kualitas Data | Proses unggah data telah dilengkapi validasi dan pengolahan data. | Menetapkan pemeriksaan kualitas data secara konsisten sebelum data digunakan dalam analisis dan pemodelan. |
| Kualitas Model | Model prediksi telah dievaluasi menggunakan metrik. | Melakukan evaluasi ulang ketika terdapat penambahan data atau perubahan pola penjualan. |
| Pengujian Sistem | Pengujian fitur dan integrasi telah dilakukan. | Menyusun dokumentasi hasil pengujian agar setiap perubahan sistem dapat ditelusuri. |
| Pengelolaan Perubahan | Pengembangan dilakukan melalui diskusi dan penyesuaian kebutuhan proyek. | Mendokumentasikan perubahan fitur, alasan perubahan, serta hasil pengujian setelah perubahan dilakukan. |
| Pemantauan Sistem | Pemeriksaan dilakukan melalui pengujian fitur dan evaluasi model. | Melakukan pemantauan berkala terhadap fungsi dashboard, integrasi database, dan kualitas hasil prediksi. |

Rekomendasi tersebut dapat digunakan sebagai bahan evaluasi untuk pengembangan dan pengelolaan dashboard Starbud selanjutnya.

---

## 10. Evaluasi

Evaluasi dilakukan dengan melihat kesesuaian kondisi proyek terhadap aspek tata kelola TI yang dianalisis menggunakan COBIT 2019.

| Aspek | Hasil Evaluasi |
|---|---|
| Identifikasi Stakeholder | Pihak yang terlibat dalam pengembangan dan penggunaan dashboard telah diidentifikasi. |
| Pembagian Tanggung Jawab | Tim Data Science dan Full-Stack memiliki ruang lingkup pekerjaan yang berbeda dan saling mendukung. |
| Penyelarasan Tujuan | Pengembangan dashboard diarahkan untuk memenuhi kebutuhan informasi usaha Starbud. |
| Pengendalian Akses | Dashboard telah menggunakan autentikasi untuk membatasi akses admin. |
| Pengujian Sistem | Pengujian fitur dan integrasi telah dilakukan. |
| Evaluasi Model | Model prediksi telah dievaluasi menggunakan metrik untuk mengetahui kualitas hasil prediksi. |
| Rekomendasi | Rekomendasi disusun untuk meningkatkan pengelolaan akses, kualitas data, model, perubahan, dan pemantauan sistem. |


