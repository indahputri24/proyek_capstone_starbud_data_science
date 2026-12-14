def halaman_penjualan():
    k = mt.kpi_penjualan(df)
    c = st.columns([1.35, 1, 1])
    with c[0]:
        kpi_card("Total Pendapatan", mt.rp(k["omzet"]), f"{k['hari']} hari aktif, rata rata {mt.rp(k['avg_hari'])} per hari", "banknote", "caramel", True)
    with c[1]:
        kpi_card("Total Transaksi", mt.angka(k["transaksi"]), f"{mt.angka(k['item_per_trx'], 2)} item per transaksi", "receipt", "brown")
    with c[2]:
        kpi_card("Produk Terjual", mt.angka(k["unit"]) + " unit", f"{df['Nama_Produk'].nunique()} produk", "bag", "sage")

    section("", eyebrow="")
    grid_insight(insight_penjualan())

    section("Tren dan kategori", "", eyebrow="")
    h = mt.harian(df)
    kat = mt.omzet_kategori(df)
    b = mt.bulanan_kelompok(df)
    banyak_bulan = len(b) > 1
    h2, r_hari = mt.hari_rata(df)
    ada_jam = df["Jam"].notna().any()
    l, r = st.columns([2, 1])
    with l:
        plot(ch.tren_omzet(h))
    with r:
        plot(ch.donut_kategori(kat))
    insight("Teratas: " + ", ".join(f"<b>{x.Kategori}</b> {mt.persen(x.Persen)}" for x in kat.head(3).itertuples()) + ".")

    section("Perbandingan", "", eyebrow="")
    l, r = st.columns([2, 1])
    with l:
        plot(ch.omzet_bulanan(b) if banyak_bulan else ch.omzet_hari(r_hari, h2["Omzet"].mean()))
    with r:
        plot(ch.unit_kategori(kat))
    if banyak_bulan:
        top, low = b.loc[b["Total"].idxmax()], b.loc[b["Total"].idxmin()]
        insight(f"Tertinggi: <b>{top['Bulan']}</b> ({mt.rp(top['Total'])}), terendah: <b>{low['Bulan']}</b> ({mt.rp(low['Total'])}).")

    section("Pembayaran dan pesanan", "", eyebrow="")
    bayar = mt.komposisi(df, "Metode_Pembayaran")
    l, r = st.columns(2)
    with l:
        plot(ch.komposisi_bar(bayar, "Metode_Pembayaran", "Distribusi Omzet menurut Metode Pembayaran"))
    with r:
        plot(ch.komposisi_bar(mt.komposisi(df, "Tipe_Pesanan"), "Tipe_Pesanan", "Omzet menurut Tipe Pesanan"))
    insight(f"Terbesar: <b>{bayar.iloc[0]['Metode_Pembayaran']}</b> ({mt.persen(bayar.iloc[0]['Persen'])}), {mt.angka(bayar.iloc[0]['Transaksi'])} transaksi.")

    section("Pola waktu", "", eyebrow="")
    if banyak_bulan and ada_jam:
        l, r = st.columns(2)
        with l:
            plot(ch.omzet_hari(r_hari, h2["Omzet"].mean()))
        with r:
            plot(ch.heatmap(mt.heatmap_hari_jam(df)))
    elif banyak_bulan:
        plot(ch.omzet_hari(r_hari, h2["Omzet"].mean()))
    elif ada_jam:
        plot(ch.heatmap(mt.heatmap_hari_jam(df)))
    sel = mt.selisih_akhir_pekan(h2)
    if sel:
        insight(f"Akhir pekan <b>{mt.rp(sel['wk'])}</b> dibanding hari kerja <b>{mt.rp(sel['wd'])}</b> ({mt.persen(sel['persen'])}), puncak <b>{r_hari.idxmax()}</b>.")

def halaman_produk():
    katalog = df_all.loc[df_all["Kategori"].isin(f_kat), ["Nama_Produk", "Kategori"]].drop_duplicates()
    if f_prod:
        katalog = katalog[katalog["Nama_Produk"].isin(f_prod)]
    p = mt.ringkasan_produk(df, katalog)
    terjual = p[p["Unit"] > 0]
    n_nol = len(p) - len(terjual)
    by_unit = p.sort_values(["Unit", "Omzet"], ascending=False).reset_index(drop=True)
    by_omzet = p.sort_values(["Omzet", "Unit"], ascending=False).reset_index(drop=True)
    by_rendah = p.sort_values(["Unit", "Omzet"], ascending=True).reset_index(drop=True)
    total_unit = int(p["Unit"].sum())
    a, b, z = by_unit.iloc[0], by_omzet.iloc[0], by_rendah.iloc[0]

    c = st.columns([1.4, 1, 1, 1])
    with c[0]:
        kpi_card("Produk Terlaris", a["Nama_Produk"], f"{mt.angka(a['Unit'])} unit ({mt.persen(a['Unit'] / total_unit * 100)} unit)", "trophy", "caramel", True, True)
    with c[1]:
        kpi_card("Omzet Tertinggi", b["Nama_Produk"], f"{mt.rp(b['Omzet'])} ({mt.persen(b['Kontribusi'], 2)} omzet)", "banknote", "brown", teks=True)
    with c[2]:
        kpi_card("Penjualan Terendah", z["Nama_Produk"], f"{mt.angka(z['Unit'])} unit" if z["Unit"] else "Tidak terjual", "down", "amber", teks=True)
    with c[3]:
        kpi_card("Top 5 Produk", mt.persen(by_omzet["Kontribusi"].head(5).sum()), "Dari total omzet", "pie", "sage")

    section("Peringkat produk", "", eyebrow="")
    n = pilih_n("Jumlah produk", len(p), 8, 15, "n_prod")
    l, r = st.columns(2)
    with l:
        plot(ch.bar_produk(by_unit.head(n), "Unit", f"{n} Produk Terlaris (unit terjual)"))
    with r:
        plot(ch.bar_produk(by_omzet.head(n), "Omzet", f"{n} Produk dengan Omzet Tertinggi"))
    kedua = len(set(by_unit.head(n)["Nama_Produk"]) & set(by_omzet.head(n)["Nama_Produk"]))
    teks = (
        f"Terlaris: <b>{a['Nama_Produk']}</b> ({mt.angka(a['Unit'])} unit, {mt.persen(a['Unit'] / total_unit * 100, 2)}), "
        f"omzet terbesar: <b>{b['Nama_Produk']}</b> ({mt.persen(b['Kontribusi'], 2)}). "
    )
    teks += "Produk yang sama di puncak. " if a["Nama_Produk"] == b["Nama_Produk"] else "Dipengaruhi harga dan promo. "
    insight(teks + f"<b>{kedua}</b> dari {n} produk masuk keduanya.")

    section("Kontribusi omzet", "", eyebrow="")
    tinggi_grafik = max(480, 22 * len(terjual) + 130)
    l, r = st.columns(2)
    with l:
        plot(ch.treemap_kontribusi(p, tinggi_grafik))
    with r:
        plot(ch.bar_kontribusi(p, tinggi_grafik))
    rata = 100 / len(terjual) if len(terjual) else 0.0
    insight(
        f"Top 5: <b>{mt.persen(by_omzet['Kontribusi'].head(5).sum())}</b>, rata rata: <b>{mt.persen(rata, 2)}</b>, "
        f"di atas rata rata: <b>{int((terjual['Kontribusi'] > rata).sum())}</b>/{len(terjual)} produk."
    )

    section("Tren produk", "", eyebrow="")
    opsi = terjual.sort_values("Unit", ascending=False)["Nama_Produk"].tolist()
    default_prod = opsi[:3]
    if "t_prod" not in st.session_state or not st.session_state["t_prod"]:
        st.session_state["t_prod"] = default_prod
    else:
        sisa = [v for v in st.session_state["t_prod"] if v in opsi]
        st.session_state["t_prod"] = sisa or default_prod

    with card():
        c1, c2, c3 = st.columns([2.2, 1.9, 1.2])
        pilih = c1.multiselect("Produk", opsi, key="t_prod", max_selections=6, placeholder="Pilih produk")
        gran = c2.radio("Rentang waktu", list(mt.FREQ), index=1, horizontal=True, key="t_gran")
        metrik = c3.radio("Ukuran", ["Unit", "Omzet"], horizontal=True, key="t_metrik")

    if not pilih:
        st.info("Pilih minimal satu produk.")
    else:
        w = mt.tren_produk(df, pilih, gran, metrik)
        plot(ch.tren_produk_chart(w, metrik, gran))
        sat = " unit" if metrik == "Unit" else ""
        puncak = []
        for nm in pilih:
            if w[nm].sum() == 0:
                puncak.append(f"<b>{nm}</b>: nihil")
            else:
                pre = "Rp" if metrik == "Omzet" else ""
                nilai = f"{pre}{mt.angka(w[nm].max())}{sat}"
                puncak.append(f"<b>{nm}</b>: {_label_periode(w[nm].idxmax(), gran)} ({nilai})")
        catatan = " Awal atau akhir bisa tidak penuh." if gran != "Harian" else ""
        insight("Puncak: " + "; ".join(puncak) + "." + catatan)

    section("Performa kategori", "", eyebrow="")
    k = mt.kinerja_kategori(p)
    l, r = st.columns(2)
    with l:
        plot(ch.kategori_gabungan(k))
    with r:
        plot(ch.sebaran_kategori(p, k["Kategori"].tolist()))
    kt, kp = k.iloc[0], k.sort_values("Omzet_per_Produk").iloc[-1]
    teks = f"Omzet terbesar: <b>{kt['Kategori']}</b> ({mt.persen(kt['Kontribusi'])}, {int(kt['Jumlah_Produk'])} produk). "
    teks += (
        f"Rata rata tertinggi juga di sini ({mt.rp(kp['Omzet_per_Produk'])})."
        if kp["Kategori"] == kt["Kategori"]
        else f"Rata rata tertinggi: <b>{kp['Kategori']}</b> ({mt.rp(kp['Omzet_per_Produk'])})."
    )
    insight(teks)
    tbl(
        k[["Kategori", "Jumlah_Produk", "Unit", "Omzet", "Kontribusi", "Omzet_per_Produk", "Unit_per_Produk"]].round(2),
        rupiah=["Omzet", "Omzet per Produk"],
        column_config={"Kontribusi": st.column_config.ProgressColumn("Kontribusi (%)", format="%.1f%%", min_value=0, max_value=100)},
    )

    section("Permintaan harian menu", "", eyebrow="")
    hari_n = (df["Tanggal"].max() - df["Tanggal"].min()).days + 1
    if hari_n < 2:
        st.info("Pilih rentang minimal 2 hari untuk menghitung simpangan baku permintaan harian.")
    else:
        s = mt.statistik_menu(df)
        n3 = pilih_n("Jumlah menu", len(s), 10, 15, "n_minta")
        top_n = s.head(n3)["Nama_Produk"].tolist()
        l, r = st.columns(2)
        with l:
            plot(ch.top_prioritas(s, n3))
        with r:
            plot(ch.scatter_menu(s, top_n))
        t0, v0 = s.iloc[0], s.sort_values("CV", ascending=False).iloc[0]
        insight(
            f"Rata rata permintaan tertinggi: <b>{t0['Nama_Produk']}</b> ({mt.angka(t0['Rata2_Unit'], 2)} unit per hari, "
            f"simpangan baku {mt.angka(t0['StdDev_Unit'], 2)}). Fluktuasi relatif terbesar: "
            f"<b>{v0['Nama_Produk']}</b> (CV {mt.angka(v0['CV'], 2)}). Ini permintaan dari data penjualan, bukan level stok."
        )
        if hari_n < 30:
            insight("Rentang kurang dari 30 hari, simpangan baku mudah berubah.")
        tbl(s[["Nama_Produk", "Kategori", "Rata2_Unit", "StdDev_Unit", "Maks_Unit", "Hari_Tanpa_Jual_%", "CV"]].round(2))

    section("Penjualan terendah", "", eyebrow="")
    n2 = pilih_n("Jumlah produk", len(p), 5, 10, "n_rendah")
    rendah = by_rendah.head(n2)
    hari = (d1 - d0).days + 1
    med = float(p["Unit"].median())
    l, r = st.columns([1.35, 1])
    with l:
        plot(ch.bar_produk(rendah, "Unit", f"{n2} Produk dengan Penjualan Terendah (unit terjual)", max(300, 62 * n2 + 130)))
    with r:
        t0 = (
            f"<b>{z['Nama_Produk']}</b> ({z['Kategori']}) "
            + ("tidak terjual." if z["Unit"] == 0 else f"terendah: {mt.angka(z['Unit'])} unit ({mt.angka(z['Unit'] / hari, 2)} unit per hari).")
        )
        insight(t0)
        insight(
            f"{n2} terbawah: <b>{mt.persen(rendah['Kontribusi'].sum(), 2)}</b> omzet dan "
            f"<b>{mt.persen(rendah['Unit'].sum() / total_unit * 100, 2)}</b> unit, median {mt.angka(med)} unit."
        )
        sebaran = rendah["Kategori"].value_counts()
        insight("Kategori: " + ", ".join(f"<b>{kk}</b> ({v})" for kk, v in sebaran.items()) + ".")
        if n_nol:
            insight(f"<b>{n_nol}</b> produk tidak terjual.")
        if hari < 30:
            insight("Rentang kurang dari 30 hari, peringkat mudah berubah.")
        else:
            insight("Cek harga, posisi menu, dan promo.")

    section("Tabel peringkat", "", eyebrow="")
    with card():
        c1, c2 = st.columns([2, 1.4])
        q = c1.text_input("Cari produk", placeholder="Nama produk", key="rk_q")
        urut = c2.selectbox("Urutkan", ["Total omzet", "Jumlah unit terjual"], key="rk_urut")
    t = (by_omzet if urut == "Total omzet" else by_unit).copy()
    t.insert(0, "Peringkat", range(1, len(t) + 1))
    if q:
        t = t[t["Nama_Produk"].str.contains(q, case=False, na=False)]
    t = t[["Peringkat", "Nama_Produk", "Kategori", "Unit", "Omzet", "Kontribusi"]].rename(
        columns={"Nama_Produk": "Nama Produk", "Unit": "Unit Terjual", "Omzet": "Total Omzet", "Kontribusi": "Kontribusi Omzet (%)"}
    )
    a1, a2 = st.columns([4, 1])
    a1.caption(f"{len(t)} produk")
    a2.download_button(
        "Unduh CSV",
        t.round(2).to_csv(index=False).encode("utf-8"),
        file_name="peringkat_produk_starbud.csv",
        mime="text/csv",
        key="d_rank",
        icon=":material/download:",
        width="stretch",
    )
    with card():
        st.dataframe(
            t.round(2).style.format(precision=2).format(mt.rp, subset=["Total Omzet"]),
            hide_index=True,
            width="stretch",
            height=min(560, 44 + 38 * len(t)),
            row_height=38,
            column_config={
                "Unit Terjual": st.column_config.NumberColumn(format="%d"),
                "Kontribusi Omzet (%)": st.column_config.ProgressColumn(
                    format="%.2f%%", min_value=0, max_value=float(max(p["Kontribusi"].max(), 1))
                ),
            },
        )

def tabel(data, kolom_cari, opsi_urut, nama_file, key, column_config=None):
    with card():
        c0, c1, c2 = st.columns([2.2, 1.6, 1.2])
        q = c0.text_input("Cari", placeholder="Menu atau ID transaksi", key=f"q_{key}")
        urut = c1.selectbox("Urutkan", opsi_urut, key=f"u_{key}")
        naik = c2.radio("Arah", ["Menurun", "Menaik"], horizontal=True, key=f"a_{key}") == "Menaik"
    if q:
        mask = pd.Series(False, index=data.index)
        for c in kolom_cari:
            mask |= data[c].astype(str).str.contains(q, case=False, na=False)
        data = data[mask]
    data = data.sort_values(urut, ascending=naik)
    tampil = data.copy()
    tampil["Tanggal"] = tampil["Tanggal"].dt.strftime("%Y-%m-%d")
    a, b = st.columns([4, 1])
    a.caption(f"{mt.angka(len(data))} baris")
    b.download_button(
        "Unduh CSV",
        tampil.to_csv(index=False).encode("utf-8"),
        file_name=nama_file,
        mime="text/csv",
        key=f"d_{key}",
        icon=":material/download:",
        width="stretch",
    )
    with card():
        st.dataframe(rapi(tampil), hide_index=True, width="stretch", height=520, row_height=38, column_config=column_config)

def halaman_detail():
    kol = [
        "Tanggal", "Waktu", "ID_Transaksi", "Nama_Produk", "Kategori", "Varian", "Jumlah",
        "Harga_Satuan_Rp", "Subtotal_Rp", "Is_Promo", "Metode_Pembayaran", "Tipe_Pesanan",
        "Hari", "Slot_Waktu",
    ]
    kol = [c for c in kol if c in df.columns]
    tabel(
        df[kol],
        ["ID_Transaksi", "Nama_Produk", "Kategori", "Metode_Pembayaran", "Tipe_Pesanan"],
        kol,
        "penjualan_starbud.csv",
        "p",
        column_config={
            "Harga Satuan Rp": st.column_config.NumberColumn("Harga Satuan", format="Rp %d"),
            "Subtotal Rp": st.column_config.NumberColumn("Subtotal", format="Rp %d"),
        },
    )

def ganti_halaman(nama):
    st.session_state["hal"] = nama

def render_nav():
    cur = st.session_state.get("hal", NAMA_HAL[0])
    if cur not in NAMA_HAL:
        cur = NAMA_HAL[0]
    with st.container(key="navbar"):
        cols = st.columns(len(HALAMAN), gap="small")
        for i, (nama, ikon) in enumerate(HALAMAN):
            cols[i].button(
                nama,
                key=f"{'navon' if nama == cur else 'nav'}_{i}",
                icon=ikon,
                on_click=ganti_halaman,
                args=(nama,),
            )
    return cur

def kunci_halaman(cur):
    ss = st.session_state
    prev = ss.get("_hal_prev")
    if prev is None:
        ss["_arah"], ss["_par"] = "f", 0
    elif prev != cur:
        ss["_arah"] = "r" if NAMA_HAL.index(cur) > NAMA_HAL.index(prev) else "l"
        ss["_par"] = 1 - ss.get("_par", 0)
    ss["_hal_prev"] = cur
    return f"pg_{ss['_arah']}_{'ab'[ss['_par']]}"

df_all = get_data()
ada_data = not df_all.empty

HAL = render_nav()

if HAL == "Unggah Data":
    with st.container(key=kunci_halaman(HAL)):
        halaman_unggah()
    st.stop()

if not ada_data:
    st.info("Belum ada data. Buka tab Unggah Data untuk mengunggah CSV.")
    st.stop()

FILTER_KEYS = ["f_rentang", "f_tahun", "f_bulan", "f_kat", "f_prod", "f_bayar", "f_tipe"]

def reset_filter():
    for k in FILTER_KEYS:
        st.session_state.pop(k, None)


def _bersihkan(key, opsi):
    if key in st.session_state:
        st.session_state[key] = [v for v in st.session_state[key] if v in opsi]

tmin = df_all["Tanggal"].min().date()
tmax = df_all["Tanggal"].max().date()
versi_data = (tmin, tmax, len(df_all), round(float(df_all["Subtotal_Rp"].sum()), 2))
if st.session_state.get("_versi_data") != versi_data:
    reset_filter()
    st.session_state["_versi_data"] = versi_data

if "exp_filter" not in st.session_state:
    st.session_state["exp_filter"] = True

with st.expander(
    "Filter analisis",
    icon=":material/tune:",
    key="exp_filter",
):
    a1, a2, a3, a4 = st.columns([1.55, 1, 1.15, 1.7], gap="medium")
    rentang = a1.date_input(
        "Rentang tanggal",
        value=(tmin, tmax),
        min_value=tmin,
        max_value=tmax,
        key="f_rentang",
        format="DD/MM/YYYY",
    )
    tahun_opsi = sorted(df_all["Tahun"].unique().tolist())
    f_tahun = a2.multiselect("Tahun", tahun_opsi, placeholder="Semua tahun", key="f_tahun")
    sumber_bulan = df_all[df_all["Tahun"].isin(f_tahun)] if f_tahun else df_all
    bulan_opsi = [NAMA_BULAN[i] for i in sorted(sumber_bulan["Bulan_Ke"].unique())]
    _bersihkan("f_bulan", bulan_opsi)
    f_bulan = a3.multiselect("Bulan", bulan_opsi, placeholder="Semua bulan", key="f_bulan")
    kat_opsi = sorted(df_all["Kategori"].unique())
    f_kat = a4.multiselect("Kategori", kat_opsi, default=kat_opsi, key="f_kat")

    b1, b2, b3, b4 = st.columns([2, 1.55, 1.3, 0.9], gap="medium", vertical_alignment="bottom")
    prod_opsi = sorted(df_all.loc[df_all["Kategori"].isin(f_kat), "Nama_Produk"].unique())
    _bersihkan("f_prod", prod_opsi)
    f_prod = b1.multiselect("Produk", prod_opsi, placeholder="Semua produk", key="f_prod")
    bayar_opsi = sorted(df_all["Metode_Pembayaran"].unique())
    f_bayar = b2.multiselect("Pembayaran", bayar_opsi, default=bayar_opsi, key="f_bayar")
    tipe_opsi = sorted(df_all["Tipe_Pesanan"].unique())
    f_tipe = b3.multiselect("Tipe pesanan", tipe_opsi, default=tipe_opsi, key="f_tipe")
    b4.button("Atur ulang", on_click=reset_filter, icon=":material/restart_alt:", width="stretch", key="b_reset")
    info_filter = st.empty()

if isinstance(rentang, (tuple, list)):
    d0, d1 = (rentang[0], rentang[-1])
else:
    d0 = d1 = rentang
d0, d1 = pd.Timestamp(d0), pd.Timestamp(d1)

m = (
    df_all["Tanggal"].between(d0, d1)
    & df_all["Kategori"].isin(f_kat)
    & df_all["Metode_Pembayaran"].isin(f_bayar)
    & df_all["Tipe_Pesanan"].isin(f_tipe)
)
if f_tahun:
    m &= df_all["Tahun"].isin(f_tahun)
if f_bulan:
    m &= df_all["Bulan"].isin(f_bulan)
if f_prod:
    m &= df_all["Nama_Produk"].isin(f_prod)
df = df_all[m]

PERIODE = f"{tgl_id(d0)} sampai {tgl_id(d1)}"
info_filter.caption(f"{mt.angka(len(df))} dari {mt.angka(len(df_all))} baris | {PERIODE}")

with st.container(key=kunci_halaman(HAL)):
    if butuh_data(df, "penjualan"):
        {
            "Overview": halaman_overview,
            "Penjualan": halaman_penjualan,
            "Produk": halaman_produk,
            "Detail Data": halaman_detail,
        }[HAL]()
