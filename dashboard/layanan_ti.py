import streamlit as st
import pandas as pd


def tampilkan_manajemen_layanan():
    st.subheader("Manajemen Layanan TI — Analitik & Dashboard Starbud")
    st.caption(
        "Ringkasan katalog layanan, kesepakatan tingkat layanan (SLA/OLA), "
        "alur service desk (insiden & permintaan layanan), serta CSI Register."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Katalog & SLA/OLA",
        "Service Desk & Insiden",
        "Rilis & Konfigurasi",
        "CSI Register",
    ])

    # Tab 1: Katalog Layanan, SLA, dan OLA
    with tab1:
        st.markdown("#### Katalog Layanan Analitik Starbud")
        katalog_df = pd.DataFrame([
            {
                "Layanan": "Analisis Produk & Penjualan",
                "Pengguna": "Admin / Pengelola Starbud",
                "Fungsi Utama": "Melihat performa menu, tren harian, dan riwayat penjualan",
                "Ketersediaan Target": "Saat dashboard aktif (akses admin)",
            },
            {
                "Layanan": "Prediksi Omzet, Ramai & Porsi Siap",
                "Pengguna": "Admin / Pengelola Starbud",
                "Fungsi Utama": "Prakiraan harian, peluang hari ramai, dan saran porsi siap menu",
                "Ketersediaan Target": "Diperbarui berkala sesuai dataset terbaru",
            },
            {
                "Layanan": "Detail Data & Validasi",
                "Pengguna": "Admin / Analis Data",
                "Fungsi Utama": "Pemeriksaan data historis dan status peringatan horizon prediksi",
                "Ketersediaan Target": "Saat dashboard aktif (akses admin)",
            },
        ])
        st.dataframe(katalog_df, use_container_width=True, hide_index=True)

        st.markdown("#### Kesepakatan Tingkat Layanan (SLA) & Operasional (OLA)")
        sla_df = pd.DataFrame([
            {
                "Jenis": "SLA — Pembaruan Data & Model",
                "Target": "Dilakukan secara berkala saat batch data baru masuk (disarankan bulanan)",
                "Catatan": "Menampilkan peringatan otomatis bila rentang prediksi > 30 hari",
            },
            {
                "Jenis": "SLA — Respons Kendala Aplikasi",
                "Target": "Respons awal maksimal 1x24 jam pada hari kerja tim pengembang",
                "Catatan": "Disesuaikan dengan status dukungan proyek capstone",
            },
            {
                "Jenis": "OLA — Pembagian Peran Tim",
                "Target": "Data Science: pembersihan data, model & ekspor | Full-Stack/DB: integrasi & Supabase",
                "Catatan": "Memastikan alur data dan antarmuka selaras",
            },
        ])
        st.dataframe(sla_df, use_container_width=True, hide_index=True)

    # Tab 2: Service Desk (Insiden vs Permintaan Layanan)
    with tab2:
        st.markdown("#### Klasifikasi Tiket Layanan (Insiden vs. Permintaan Layanan)")
        tiket_df = pd.DataFrame([
            {
                "Kategori": "Insiden (Incident)",
                "Contoh Kasus": "Koneksi Supabase gagal, grafik kosong, atau peringatan horizon prediksi muncul",
                "Langkah Penanganan": "Periksa status koneksi data, validasi berkas input, lalu perbarui/ekspor ulang",
            },
            {
                "Kategori": "Permintaan Layanan (Service Request)",
                "Contoh Kasus": "Permintaan pembaruan prediksi periode baru atau ubah tingkat layanan (mis. 80% ke 90%)",
                "Langkah Penanganan": "Jalankan ulang pipeline prediksi dengan parameter baru dan perbarui keluaran",
            },
        ])
        st.dataframe(tiket_df, use_container_width=True, hide_index=True)

        st.markdown("#### Simulasi Pencatatan Laporan Kendala / Permintaan")
        st.caption("Simulasi untuk bukti laporan: isian tidak disimpan dan tidak dikirim ke tim layanan.")
        with st.form("form_service_desk_starbud"):
            col1, col2 = st.columns(2)
            with col1:
                jenis_laporan = st.selectbox(
                    "Jenis Laporan",
                    ["Insiden (Gangguan / Error / Peringatan)", "Permintaan Layanan (Update / Parameter)"],
                )
            with col2:
                prioritas = st.selectbox("Tingkat Prioritas", ["Rendah", "Sedang", "Tinggi"])

            ringkasan = st.text_input(
                "Ringkasan Kendala atau Permintaan",
                placeholder="Contoh: Perlu pembaruan prediksi untuk bulan berikutnya atau cek koneksi data",
            )
            submitted = st.form_submit_button("Catat Laporan (Simulasi)")

            if submitted:
                if ringkasan.strip():
                    st.success(
                        f"Laporan tercatat [{jenis_laporan} | Prioritas: {prioritas}]: {ringkasan.strip()}"
                    )
                else:
                    st.warning("Silakan isi ringkasan laporan terlebih dahulu.")

    # Tab 3: Change, Release & Configuration Log
    with tab3:
        st.markdown("#### Catatan Rilis & Konfigurasi Model/Layanan")
        rilis_df = pd.DataFrame([
            {
                "Versi": "v1.0",
                "Perubahan / Konfigurasi": "Baseline fitur kalender + tren, evaluasi rolling-origin (Jul–Sep) & uji (Okt 2026)",
                "Status": "Aktif",
            },
            {
                "Versi": "v1.1",
                "Perubahan / Konfigurasi": "Penambahan modul pendukung keputusan (SAW, logika fuzzy, tabel keputusan)",
                "Status": "Aktif",
            },
            {
                "Versi": "v1.2",
                "Perubahan / Konfigurasi": "Integrasi tampilan manajemen layanan & panduan operasional pada dashboard admin",
                "Status": "Aktif",
            },
        ])
        st.dataframe(rilis_df, use_container_width=True, hide_index=True)

    # Tab 4: Continual Service Improvement (CSI) Register
    with tab4:
        st.markdown("#### Continual Service Improvement (CSI) Register")
        csi_df = pd.DataFrame([
            {
                "ID": "CSI-01",
                "Temuan / Gap Saat Ini": "Data masih berupa simulasi 10 bulan (Jan–Okt 2026) sehingga belum memuat pola musiman tahunan",
                "Rencana Peningkatan": "Melatih ulang model secara berkala setelah data transaksi riil terkumpul lebih panjang",
                "Indikator Keberhasilan": "Akurasi (MAE/WAPE) terjaga saat data periode baru masuk",
            },
            {
                "ID": "CSI-02",
                "Temuan / Gap Saat Ini": "Permintaan per menu berfluktuasi cukup tinggi pada angka unit kecil",
                "Rencana Peningkatan": "Mengevaluasi tingkat layanan (service level) porsi siap secara berkala sesuai kondisi stok aktual",
                "Indikator Keberhasilan": "Keseimbangan antara tingkat pemenuhan stok (fill rate) dan sisa porsi",
            },
            {
                "ID": "CSI-03",
                "Temuan / Gap Saat Ini": "Prediksi jangka panjang (> 30 hari) berisiko menurun akurasinya",
                "Rencana Peningkatan": "Menjaga jadwal pembaruan rutin dan menampilkan peringatan otomatis jika melewati batas 30 hari",
                "Indikator Keberhasilan": "Pengelola mendapat notifikasi jelas saat data perlu diperbarui",
            },
        ])
        st.dataframe(csi_df, use_container_width=True, hide_index=True)
