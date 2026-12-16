# Dokumentasi Tata Kelola Teknologi Informasi

## 1. Pendahuluan

### 1.1 Latar Belakang

Proyek Capstone ASAH 2026 – Starbud merupakan proyek pengembangan sistem digital untuk mendukung pengelolaan usaha Warkop Starbud. Salah satu bagian dari sistem yang dikembangkan adalah dashboard admin yang menyediakan informasi analisis produk, penjualan, data transaksi, dan hasil model prediksi.

Pengembangan dashboard melibatkan tim Data Science dan Full-Stack yang bekerja sama dalam menentukan kebutuhan fitur, mengembangkan sistem, serta melakukan pengujian. Dashboard juga dilengkapi autentikasi untuk membatasi akses pengguna.

Dalam proyek ini, konsep Tata Kelola Teknologi Informasi dianalisis menggunakan kerangka COBIT 2019. Analisis dilakukan untuk mengidentifikasi pemangku kepentingan, memahami hubungan tujuan bisnis dan TI, mengevaluasi pengelolaan sistem, serta menyusun rekomendasi perbaikan yang sesuai dengan kondisi proyek.

### 1.2 Tujuan

Dokumentasi ini bertujuan untuk:
- Mengidentifikasi stakeholder yang terlibat dalam pengelolaan TI proyek Starbud.
- Menganalisis penerapan prinsip dan komponen tata kelola TI berdasarkan COBIT 2019.
- Menghubungkan kebutuhan bisnis dengan tujuan TI melalui pendekatan goal cascade.
- Menganalisis domain tata kelola dan manajemen COBIT 2019 yang relevan.
- Menyusun rekomendasi untuk meningkatkan pengelolaan dashboard admin Starbud.

### 1.3 Ruang Lingkup

Pembahasan difokuskan pada pengelolaan dashboard admin Starbud, meliputi penentuan kebutuhan fitur, pembagian tanggung jawab tim, pengelolaan data, autentikasi, pengembangan dan pengujian sistem, serta evaluasi model prediksi.

Analisis COBIT 2019 dalam dokumentasi ini merupakan pemetaan konseptual berdasarkan kondisi proyek capstone, bukan hasil audit atau implementasi formal seluruh proses COBIT 2019.

---

## 2. Identifikasi Stakeholder

Stakeholder merupakan pihak yang memiliki keterlibatan atau kepentingan terhadap pengembangan dan penggunaan teknologi informasi pada proyek Starbud.

### 2.1 Identifikasi Stakeholder

| Stakeholder | Peran dan Tanggung Jawab |
|---|---|
| Pemilik/Pengelola Starbud | Menyampaikan kebutuhan bisnis dan informasi yang diperlukan untuk mendukung pengelolaan usaha. |
| Admin Starbud | Menggunakan dashboard untuk mengakses informasi produk, penjualan, data, dan hasil prediksi. |
| Tim Data Science | Menyiapkan dan mengolah data, melakukan analisis, mengembangkan model prediksi, serta menyediakan visualisasi analitik. |
| Tim Full-Stack | Mengembangkan aplikasi, menangani autentikasi, serta mengintegrasikan dashboard dengan database. |
| Mentor Capstone | Memberikan arahan, bimbingan, dan evaluasi terhadap pelaksanaan proyek. |

### 2.2 Hubungan Antarstakeholder

Kebutuhan fitur dashboard ditentukan melalui diskusi antara tim Data Science dan Full-Stack dengan mempertimbangkan kebutuhan proyek. Pemilik Starbud berperan menyampaikan kebutuhan bisnis, sedangkan tim teknis menerjemahkannya menjadi kebutuhan sistem sesuai ruang lingkup masing-masing.

Admin menjadi pengguna dashboard yang telah dilengkapi autentikasi. Sementara itu, mentor memberikan bimbingan dan evaluasi selama pelaksanaan proyek.

<img width="1674" height="1112" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/ec84018b-c67a-4848-93f9-bd560e98f54d" />


## 3. Prinsip dan Komponen Tata Kelola TI COBIT 2019

### 3.1 Prinsip Tata Kelola TI

COBIT 2019 memiliki prinsip yang menjadi dasar dalam merancang sistem tata kelola dan manajemen TI. Beberapa prinsip yang relevan dengan proyek Starbud dijelaskan sebagai berikut.

| Prinsip | Penerapan dalam Konteks Proyek Starbud |
|---|---|
| Provide Stakeholder Value | Pengembangan dashboard diarahkan untuk menyediakan informasi produk dan penjualan yang dapat membantu pengelolaan usaha. |
| Holistic Approach | Pengembangan dashboard melibatkan data, aplikasi, database, autentikasi, dan sumber daya manusia dari beberapa tim. |
| Dynamic Governance System | Kebutuhan fitur dan pengembangan sistem disesuaikan melalui diskusi dan evaluasi selama pelaksanaan proyek. |
| Governance Distinct from Management | Pengelolaan kebutuhan dan pengembangan teknis dilakukan oleh tim proyek, sedangkan kebutuhan bisnis menjadi pertimbangan dalam menentukan arah pengembangan. |
| Tailored to Enterprise Needs | Pengelolaan TI disesuaikan dengan skala usaha Starbud dan ruang lingkup dashboard admin. |
| End-to-End Governance System | Pengembangan dashboard mempertimbangkan keterkaitan kebutuhan bisnis, pengolahan data, aplikasi, database, dan pengguna. |

### 3.2 Komponen Sistem Tata Kelola

COBIT 2019 memiliki komponen yang saling berhubungan untuk mendukung efektivitas sistem tata kelola TI. Komponen tersebut dianalisis berdasarkan kondisi proyek Starbud.

| Komponen COBIT 2019 | Kondisi pada Proyek Starbud |
|---|---|
| Processes | Terdapat kegiatan pengolahan data, pengembangan dashboard, pengujian fitur, integrasi, dan evaluasi model prediksi. |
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

Faktor desain digunakan untuk menyesuaikan sistem tata kelola dengan karakteristik dan kebutuhan organisasi.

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

Faktor desain tersebut digunakan sebagai dasar analisis untuk menentukan aspek tata kelola yang perlu diperhatikan. Penilaian ini bersifat kualitatif dan tidak menggunakan perhitungan tingkat prioritas formal COBIT Design Toolkit.

---

## 5. Goal Cascade COBIT 2019

### 5.1 Identifikasi Tujuan Bisnis

Tujuan bisnis yang menjadi dasar pengembangan dashboard Starbud adalah mendukung pengelolaan usaha melalui penyediaan informasi produk, penjualan, dan hasil prediksi. Informasi tersebut diharapkan dapat membantu pemilik atau pengelola dalam memahami kondisi usaha dan mempertimbangkan keputusan operasional.

### 5.2 Penyelarasan Tujuan Bisnis dan Tujuan TI

Berdasarkan tujuan tersebut, dilakukan pemetaan konseptual terhadap Enterprise Goals dan Alignment Goals COBIT 2019.

| Tingkatan | Kode | Tujuan | Relevansi terhadap Starbud |
|---|---|---|---|
| Enterprise Goal | EG08 | Optimization of Internal Business Process | Mendukung proses pengelolaan usaha melalui informasi yang lebih terstruktur. |
| Alignment Goal | AG05 | Delivery of I&T Services in Line with Business Requirements | Dashboard dikembangkan berdasarkan kebutuhan informasi dan fitur yang dibahas oleh tim. |
| Alignment Goal | AG07 | Security of Information, Processing Infrastructure and Applications | Dashboard menggunakan autentikasi untuk membatasi akses admin. |
| Alignment Goal | AG09 | Delivery of Programs on Time, Within Budget and Meeting Requirements and Quality Standards | Pengembangan dan pengujian fitur dilakukan untuk memastikan sistem sesuai dengan ruang lingkup serta kebutuhan proyek. |

Pemetaan tersebut merupakan hasil analisis kesesuaian tujuan proyek dengan tujuan COBIT 2019, bukan hasil pengukuran formal menggunakan tabel pemetaan goal cascade COBIT.

<img width="2114" height="1236" alt="mermaid-diagram (1)" src="https://github.com/user-attachments/assets/b2d78967-685e-469d-9259-dcce38baa0bb" />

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

Dashboard admin dikembangkan menggunakan Streamlit dan terhubung dengan database PostgreSQL melalui Supabase. Pengembangan mencakup fitur analisis produk, penjualan, detail data, model prediksi, serta unggah data. Proses unggah juga dilengkapi validasi dan tahapan pengolahan data agar data yang dimasukkan dapat digunakan oleh sistem.

### 7.4 BAI07 – Managed IT Change Acceptance and Transitioning

**Tujuan:** Mengelola penerimaan dan transisi perubahan TI sebelum solusi digunakan.

**Analisis pada Starbud:**

Pengujian fitur dan integrasi dilakukan untuk memeriksa kesesuaian fungsi dashboard dengan kebutuhan proyek. Pengujian tersebut mencakup pemeriksaan fungsi fitur dan keterhubungan antarkomponen sistem sebelum dashboard digunakan oleh admin.

<img width="2674" height="1456" alt="mermaid-diagram (2)" src="https://github.com/user-attachments/assets/a0cf4010-1599-4466-8d9e-61aafcc3a690" />

---

## 8. Analisis Domain DSS dan MEA

### 8.1 DSS05 – Managed Security Services

**Tujuan:** Mengelola layanan keamanan untuk melindungi informasi dan sistem TI.

**Analisis pada Starbud:**

Dashboard admin telah menggunakan autentikasi atau mekanisme login untuk membatasi akses pengguna. Dengan mekanisme tersebut, dashboard tidak ditujukan untuk diakses secara bebas oleh pengunjung website. Pembatasan akses ini merupakan bentuk pengendalian keamanan yang diterapkan pada sistem.

### 8.2 MEA01 – Managed Performance and Conformance Monitoring

**Tujuan:** Memantau kinerja dan kesesuaian sistem TI terhadap kebutuhan serta target yang ditetapkan.

**Analisis pada Starbud:**

Pemantauan kinerja dilakukan melalui pengujian fitur dan integrasi dashboard. Selain itu, kualitas model prediksi dievaluasi menggunakan metrik evaluasi untuk mengetahui tingkat kesalahan dan kemampuan model dalam menghasilkan prediksi.

Hasil evaluasi tersebut dapat digunakan sebagai dasar untuk menilai apakah keluaran model sudah cukup mendukung kebutuhan analisis Starbud.

### 8.3 MEA02 – Managed System of Internal Control

**Tujuan:** Memantau dan mengevaluasi pengendalian internal dalam sistem TI.

**Analisis pada Starbud:**

Pengendalian internal yang telah diterapkan pada dashboard meliputi pembatasan akses melalui autentikasi dan validasi pada proses unggah data. Proses pengujian fitur dan integrasi juga membantu memeriksa apakah fungsi sistem berjalan sesuai dengan kebutuhan yang telah ditentukan.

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

Rekomendasi tersebut disusun berdasarkan analisis terhadap kebutuhan dan risiko yang relevan dengan dashboard Starbud. Rekomendasi tidak dimaksudkan sebagai pernyataan bahwa seluruh pengendalian tersebut telah diterapkan.

---

## 10. Evaluasi dan Kesimpulan

### 10.1 Evaluasi Pelaksanaan

Evaluasi dilakukan dengan membandingkan kondisi proyek terhadap aspek tata kelola TI yang dianalisis menggunakan COBIT 2019.

| Aspek | Hasil Evaluasi |
|---|---|
| Identifikasi Stakeholder | Pihak yang terlibat dalam pengembangan dan penggunaan dashboard telah diidentifikasi. |
| Pembagian Tanggung Jawab | Tim Data Science dan Full-Stack memiliki ruang lingkup pekerjaan yang berbeda dan saling mendukung. |
| Penyelarasan Tujuan | Pengembangan dashboard diarahkan untuk memenuhi kebutuhan informasi usaha Starbud. |
| Pengendalian Akses | Dashboard telah menggunakan autentikasi untuk membatasi akses admin. |
| Pengujian Sistem | Pengujian fitur dan integrasi telah dilakukan. |
| Evaluasi Model | Model prediksi telah dievaluasi menggunakan metrik untuk mengetahui kualitas hasil prediksi. |
| Rekomendasi | Rekomendasi disusun untuk meningkatkan pengelolaan akses, kualitas data, model, perubahan, dan pemantauan sistem. |

### 10.2 Kesimpulan

Analisis Tata Kelola TI pada proyek Capstone ASAH 2026 – Starbud dilakukan dengan menggunakan kerangka COBIT 2019 sebagai acuan untuk memahami pengelolaan teknologi informasi dalam pengembangan dashboard admin.

Pembahasan mencakup identifikasi stakeholder, prinsip dan komponen tata kelola, faktor desain, goal cascade, serta analisis domain EDM, APO, BAI, DSS, dan MEA. Berdasarkan kondisi proyek, beberapa praktik telah diterapkan, seperti pembagian tanggung jawab tim, autentikasi dashboard, pengujian fitur dan integrasi, serta evaluasi model prediksi.

Hasil analisis juga menghasilkan rekomendasi untuk memperkuat pengelolaan akses, kualitas data, evaluasi model, pengendalian perubahan, dan pemantauan sistem. Dengan demikian, penerapan konsep COBIT 2019 membantu mengidentifikasi aspek pengelolaan TI yang telah dilakukan serta area yang masih dapat ditingkatkan pada proyek Starbud.

---

## 11. Referensi

1. ISACA. (2018). *COBIT 2019 Framework: Introduction and Methodology*.
2. ISACA. (2018). *COBIT 2019 Framework: Governance and Management Objectives*.
3. ISACA. (2018). *COBIT 2019 Design Guide: Designing an Information and Technology Governance Solution*.

