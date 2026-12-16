import base64
import html
import math
import re
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from prediksi import ke_tabel, muat_artefak, prediksi_harian

import akses
import charts as ch
import cleaning
import db
import metrics as mt
from layanan_ti import tampilkan_manajemen_layanan
from data_loader import BASE, NAMA_BULAN, siapkan_penjualan
from theme import (
    PALETTE,
    WARNA_URUT,
    apply_theme,
    chip,
    header_html,
    insight,
    insight_card,
    kartu_rincian,
    kpi_card,
    langkah,
    ov_kpi_card,
    section,
    style_fig,
    tabel_hidup,
)

_ICON = BASE / "assets" / "icon.svg"
_LOGO = BASE / "assets" / "logo.svg"
st.set_page_config(
    page_title="Dashboard Analitik | Starbud",
    page_icon=str(_ICON) if _ICON.exists() else "☕",
    layout="wide",
    initial_sidebar_state="collapsed",
)
apply_theme()
_card_n = 0

PLOT_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}
NAMA_BULAN_PANJANG = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
JUDUL = "Dashboard Analitik"
DESKRIPSI = ""
HALAMAN = [
    ("Overview", ":material/dashboard:"),
    ("Penjualan", ":material/monitoring:"),
    ("Produk", ":material/local_cafe:"),
    ("Detail Data", ":material/table_rows:"),
    ("Unggah Data", ":material/upload_file:"),
]
NAMA_HAL = [h[0] for h in HALAMAN]
LANGKAH = ["Pilih file", "Periksa", "Konfirmasi", "Hasil"]

st.markdown(
    """
    <style>
    footer,
    [data-testid="stStatusWidget"],
    .stDeployButton,
    a[href*="streamlit.io"] {
        display: none !important;
    }

    button[title="View fullscreen"],
    button[aria-label="View fullscreen"],
    [data-testid="stElementToolbarButton"][title*="fullscreen" i],
    [data-testid="StyledFullScreenButton"] {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def tgl_id(ts) -> str:
    return f"{ts.day} {NAMA_BULAN[ts.month]} {ts.year}"


def rentang_tgl_id(mulai, akhir) -> str:
    """Rentang ringkas untuk kartu, tetap memuat kedua tanggal."""
    awal, akhir = pd.Timestamp(mulai), pd.Timestamp(akhir)
    bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    if awal == akhir:
        return f"{awal.day} {bulan[awal.month - 1]} {awal.year}"
    if (awal.year, awal.month) == (akhir.year, akhir.month):
        return f"{awal.day}–{akhir.day} {bulan[akhir.month - 1]} {akhir.year}"
    if awal.year == akhir.year:
        return f"{awal.day} {bulan[awal.month - 1]} – {akhir.day} {bulan[akhir.month - 1]} {akhir.year}"
    return f"{awal.day} {bulan[awal.month - 1]} {awal.year} – {akhir.day} {bulan[akhir.month - 1]} {akhir.year}"


ADMIN = akses.pastikan_admin()


@st.cache_resource
def ambil_artefak_prediksi(artefak_dir: str):
    return muat_artefak(artefak_dir)


def _path_artefak_prediksi() -> str | None:
    for nama_folder in ("artefak_model_starbud", "artefak"):
        lokal = BASE / nama_folder
        if (lokal / "metadata_model.json").exists():
            return str(lokal)
        induk = BASE.parent / nama_folder
        if (induk / "metadata_model.json").exists():
            return str(induk)
    return None


def _donut_komposisi(df_komp: pd.DataFrame, kolom_label: str, pusat_teks: str, tinggi: int = 225):
    warna_list = (WARNA_URUT * (len(df_komp) // len(WARNA_URUT) + 1))[: max(len(df_komp), 1)]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=df_komp[kolom_label],
                values=df_komp["Omzet"],
                hole=0.62,
                marker=dict(colors=warna_list[: len(df_komp)], line=dict(color="#FFFEFC", width=2.5)),
                textinfo="none",
                hovertemplate="<b>%{label}</b><br>Omzet: Rp %{value:,.0f}<br>Porsi: %{percent}<extra></extra>",
            )
        ]
    )
    fig = style_fig(fig, height=tinggi, legend=False)
    fig.update_layout(
        title_text="",
        margin=dict(l=6, r=6, t=10, b=10),
        annotations=[
            dict(
                text=f"<b>{html.escape(pusat_teks)}</b><br><span style='font-size:10px;color:#8C8178'>Omzet</span>",
                x=0.5,
                y=0.5,
                font=dict(size=13, color=PALETTE["ink"], family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
                showarrow=False,
            )
        ],
    )
    return fig


def _simulasi_prediksi_empiris(df_sumber: pd.DataFrame, mulai_dt: pd.Timestamp, hari: int, sertakan_menu: bool):
    harian_hist = mt.harian(df_sumber).sort_values("Tanggal").copy()
    harian_hist["dow"] = pd.to_datetime(harian_hist["Tanggal"]).dt.dayofweek
    avg_omzet = float(harian_hist["Omzet"].mean()) if not harian_hist.empty else 0.0
    avg_trx = float(harian_hist["Transaksi"].mean()) if not harian_hist.empty else 0.0
    avg_unit = float(harian_hist["Unit"].mean()) if not harian_hist.empty else 0.0
    std_omzet = float(harian_hist["Omzet"].std(ddof=0)) if len(harian_hist) > 1 else avg_omzet * 0.12

    dow_factor = {}
    if avg_omzet > 0:
        for dow, grp in harian_hist.groupby("dow"):
            dow_factor[int(dow)] = float(grp["Omzet"].mean()) / avg_omzet

    porsi_menu = mt.ringkasan_produk(df_sumber)
    total_unit_hist = max(float(porsi_menu["Unit"].sum()), 1.0)
    porsi_menu["rasio"] = porsi_menu["Unit"] / total_unit_hist

    batas_ramai = float(harian_hist["Omzet"].quantile(0.75)) if len(harian_hist) >= 4 else avg_omzet * 1.1

    rows = []
    for i in range(int(hari)):
        tgl = mulai_dt + pd.Timedelta(days=i)
        f_hari = dow_factor.get(int(tgl.dayofweek), 1.0)
        omzet_p = max(0.0, round((avg_omzet * f_hari) / 1000.0) * 1000.0)
        trx_p = max(1, int(round(avg_trx * f_hari)))
        unit_p = max(1, int(round(avg_unit * f_hari)))
        margin = max(std_omzet * 0.75, omzet_p * 0.1)

        daftar_menu = []
        if sertakan_menu and not porsi_menu.empty:
            for m_row in porsi_menu.itertuples():
                est_unit = round(unit_p * float(m_row.rasio), 2)
                par_stok = int(math.ceil(max(1.0, est_unit) * 1.15))
                daftar_menu.append(
                    {
                        "menu": m_row.Nama_Produk,
                        "prediksi_unit": est_unit,
                        "porsi_siap": par_stok,
                    }
                )

        rows.append(
            {
                "tanggal": tgl.strftime("%Y-%m-%d"),
                "omzet_bawah": int(round(max(0.0, omzet_p - margin) / 1000.0) * 1000.0),
                "omzet_prediksi": int(omzet_p),
                "omzet_atas": int(round((omzet_p + margin) / 1000.0) * 1000.0),
                "transaksi_prediksi": trx_p,
                "unit_prediksi": unit_p,
                "kategori_keramaian": "Ramai" if omzet_p >= batas_ramai else "Tidak ramai",
                "menu": daftar_menu,
            }
        )

    df_out = pd.DataFrame([{k: v for k, v in r.items() if k != "menu"} for r in rows])
    return {"data": rows, "meta": {"peringatan": ["Menggunakan fallback historis karena artefak model tidak dimuat."]}}, df_out


@st.cache_data(ttl=300, show_spinner="Memuat data...")
def _muat():
    raw = db.muat_transaksi(db.get_engine())
    return raw if raw.empty else siapkan_penjualan(raw)


def _logo_uri():
    if not _LOGO.exists():
        return None
    return "data:image/svg+xml;base64," + base64.b64encode(_LOGO.read_bytes()).decode()


def render_header(status=None):
    meta = [chip(status, "alert")] if status else []
    with st.container(key="header"):
        st.markdown(header_html(JUDUL, DESKRIPSI, meta, _logo_uri()), unsafe_allow_html=True)


def get_data():
    try:
        return _muat()
    except db.KonfigurasiError as e:
        render_header(status="Database belum dikonfigurasi")
        st.error(str(e))
        st.stop()
    except Exception as e:
        render_header(status="Database tidak terhubung")
        st.error(f"Gagal memuat data ({type(e).__name__}). Periksa SUPABASE_DB_URL dan jaringan.")
        for t in db.diagnosa_url(db.secret("SUPABASE_DB_URL")):
            st.warning(t)
        st.stop()


_KOLOM_PIL = {"kategori", "metode pembayaran", "tipe pesanan", "mode", "status"}


def _tabel_unggah(data, tinggi=320):
    """Tabel halaman Unggah Data dengan tampilan yang sama seperti tabel lain."""
    d = data.rename(columns=lambda c: str(c).replace("_", " "))
    tabel_hidup(
        d,
        rupiah=[c for c in d.columns if c.endswith(" Rp") and str(d[c].dtype)[:1] in "iuf"],
        pil=[c for c in d.columns if c.lower() in _KOLOM_PIL],
        tinggi=tinggi,
    )


def _ringkasan_cleaning(prev):
    lap, kls, mode = prev["lap"], prev["kls"], prev["mode"]
    st.markdown("##### Hasil pemrosesan")
    c = st.columns(5)
    c[0].metric("Baris awal", mt.angka(lap.n_awal))
    c[1].metric("Baris bersih", mt.angka(lap.n_akhir))
    c[2].metric("Duplikat file", mt.angka(lap.n_duplikat))
    c[3].metric("Diperbaiki", mt.angka(lap.n_diperbaiki))
    c[4].metric("Ditolak", mt.angka(lap.n_ditolak))
    for g in lap.galat:
        st.error(g)
    for w in lap.peringatan:
        st.warning(w)
    if lap.perbaikan:
        with st.expander("Perbaikan otomatis", expanded=True):
            _tabel_unggah(pd.DataFrame({"Jenis perbaikan": list(lap.perbaikan), "Jumlah baris": list(lap.perbaikan.values())}))
    if lap.alasan_tolak:
        with st.expander("Baris ditolak", expanded=True):
            _tabel_unggah(pd.DataFrame({"Alasan": list(lap.alasan_tolak), "Jumlah baris": list(lap.alasan_tolak.values())}))
            if len(lap.ditolak):
                st.caption(f"Contoh baris ditolak (maks. {cleaning.MAKS_BARIS_DITOLAK_TAMPIL})")
                _tabel_unggah(lap.ditolak.head(cleaning.MAKS_BARIS_DITOLAK_TAMPIL), tinggi=300)
                st.download_button(
                    "Unduh baris ditolak (CSV)",
                    lap.ditolak.to_csv(index=False).encode("utf-8"),
                    file_name=f"ditolak_{str(prev['periode']).replace(' ', '_')}.csv",
                    mime="text/csv",
                    key="d_tolak",
                )
    if kls:
        st.markdown("##### Perbandingan data tersimpan")
        c = st.columns(3)
        c[0].metric("Baris baru", mt.angka(kls["baru"]))
        c[1].metric("Identik", mt.angka(kls["sama"]))
        c[2].metric("Nilai berbeda", mt.angka(kls["berbeda"]))
        if kls["berbeda"] and mode == "tambah":
            st.warning(f"{kls['berbeda']} baris berbeda nilai dilewati pada mode Tambah data baru.")
        if kls["berbeda"] and mode == "koreksi":
            st.info(f"{kls['berbeda']} baris akan diperbarui pada mode Koreksi data sebelumnya.")
        if not kls["baru"] and not (mode == "koreksi" and kls["berbeda"]):
            st.info("Tidak ada baris baru.")
    if lap.valid:
        with st.expander("Pratinjau data bersih (20 baris)"):
            _tabel_unggah(prev["bersih"].head(20), tinggi=420)


def _simpan(prev):
    admin = akses.wajib_admin()
    return db.simpan(
        db.get_engine(),
        prev["bersih"],
        prev["lap"],
        prev["nama"],
        prev["mode"],
        admin["email"],
        prev["cs"],
    )


def _tampil_hasil(h):
    st.markdown(langkah(4, LANGKAH), unsafe_allow_html=True)
    if h["ok"]:
        st.markdown(
            f'<div class="hasil ok"><div class="hasil-t">Periode {h["periode"]} tersimpan</div>'
            f'<div class="hasil-d">{html.escape(h["nama"])}</div></div>',
            unsafe_allow_html=True,
        )
        c = st.columns(5)
        c[0].metric("Diproses", mt.angka(h["awal"]))
        c[1].metric("Ditambahkan", mt.angka(h["ditambahkan"]))
        c[2].metric("Diperbarui", mt.angka(h["diperbarui"]))
        c[3].metric("Duplikat", mt.angka(h["duplikat"]))
        c[4].metric("Ditolak", mt.angka(h["ditolak"]))
        a, b = st.columns(2)
        if a.button("Lihat dashboard", type="primary", icon=":material/check:", width="stretch", key="b_selesai"):
            st.session_state.pop("hasil_unggah", None)
            st.session_state["_tab_default"] = "Penjualan"
            st.rerun()
        if b.button("Unggah file lain", icon=":material/upload_file:", width="stretch", key="b_lagi"):
            st.session_state.pop("hasil_unggah", None)
            st.session_state["u_ver"] = st.session_state.get("u_ver", 0) + 1
            st.rerun()
    else:
        st.markdown(
            f'<div class="hasil gagal"><div class="hasil-t">Penyimpanan gagal</div>'
            f'<div class="hasil-d">{html.escape(h["pesan"])}</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Kembali", icon=":material/arrow_back:", key="b_kembali"):
            st.session_state.pop("hasil_unggah", None)
            st.rerun()


def _form_unggah():
    eng = db.get_engine()
    ss = st.session_state
    ver = ss.setdefault("u_ver", 0)
    if ss.get("hasil_unggah"):
        _tampil_hasil(ss["hasil_unggah"])
        return
    slot_langkah = st.empty()
    c1, c2, c3 = st.columns([1, 1.2, 2])
    tahun = c1.selectbox(
        "Tahun",
        list(range(date.today().year + 1, date.today().year - 8, -1)),
        index=None,
        placeholder="Semua / otomatis",
        key="u_tahun",
    )
    bulan = c2.selectbox("Bulan", NAMA_BULAN_PANJANG, index=None, placeholder="Semua / otomatis", key="u_bulan")
    mode_label = c3.radio("Mode", ["Tambah data baru", "Koreksi data sebelumnya"], horizontal=True, key="u_mode")
    mode = "tambah" if mode_label.startswith("Tambah") else "koreksi"
    f = st.file_uploader(
        "Pilih atau seret file CSV.",
        type="csv",
        key=f"u_file_{ver}",
        help=(
            "CSV bisa satu bulan atau gabungan beberapa bulan. "
            "Tambah data baru: hanya baris baru yang disimpan. "
            "Koreksi data sebelumnya: baris berbeda diperbarui."
        ),
    )
    periode = f"{tahun}-{NAMA_BULAN_PANJANG.index(bulan) + 1:02d}" if tahun and bulan else None
    sig, raw = None, None
    if f is not None:
        isi = f.getvalue()
        cs = cleaning.checksum(isi)
        sig = (f.name, cs, periode, mode)
        cache = ss.get("_raw")
        if cache and cache[0] == cs:
            raw = cache[1]
        else:
            try:
                raw = cleaning.baca_csv(isi)
                ss["_raw"] = (cs, raw)
            except cleaning.DataError as e:
                st.error(str(e))
    prev = ss.get("prev")
    if prev and prev["sig"] != sig:
        ss.pop("prev")
        prev = None
    slot_langkah.markdown(langkah(3 if prev else (2 if f is not None else 1), LANGKAH), unsafe_allow_html=True)

    if raw is not None:
        with st.expander(f"Pratinjau: {f.name} ({mt.angka(len(raw))} baris, {len(raw.columns)} kolom)", expanded=prev is None):
            _tabel_unggah(raw.head(8), tinggi=380)
    if st.button(
        "Periksa file",
        type="primary",
        icon=":material/fact_check:",
        disabled=raw is None,
        key="b_periksa",
    ):
        try:
            with st.spinner("Memeriksa data..."):
                bersih, lap = cleaning.bersihkan(raw, db.ambil_referensi(eng))
                kls = db.pratinjau(eng, bersih) if lap.valid else None
            p_aktif = periode or getattr(lap, "periode", None) or ""
            prev = ss["prev"] = dict(
                sig=sig, bersih=bersih, lap=lap, kls=kls, nama=f.name, cs=cs, periode=p_aktif, mode=mode
            )
            slot_langkah.markdown(langkah(3, LANGKAH), unsafe_allow_html=True)
        except cleaning.DataError as e:
            ss.pop("prev", None)
            st.error(str(e))
            prev = None
    if not prev:
        return
    if prev["periode"]:
        st.info(f"Periode: **{prev['periode']}**")
    pernah = db.cari_checksum(eng, prev["cs"])
    if len(pernah):
        st.warning(
            f"File sama pernah diunggah ({len(pernah)}x, terakhir {pernah.iloc[0]['waktu_upload']:%d/%m/%Y %H:%M})."
        )
    _ringkasan_cleaning(prev)
    kls, lap = prev["kls"], prev["lap"]
    ada_isi = bool(kls) and (kls["baru"] > 0 or (mode == "koreksi" and kls["berbeda"] > 0))
    if st.button(
        "Simpan ke database",
        type="primary",
        icon=":material/database:",
        disabled=not (lap.valid and ada_isi),
        key="b_simpan",
    ):
        try:
            with st.spinner("Menyimpan data..."):
                hasil = _simpan(prev)
        except PermissionError as e:
            ss["hasil_unggah"] = dict(ok=False, pesan=str(e))
        except Exception as e:
            ss["hasil_unggah"] = dict(
                ok=False,
                pesan=f"Penyimpanan dibatalkan ({type(e).__name__}).",
            )
        else:
            st.cache_data.clear()
            ss["hasil_unggah"] = dict(
                ok=True,
                periode=prev["periode"],
                nama=prev["nama"],
                awal=lap.n_awal,
                **{k: hasil[k] for k in ("ditambahkan", "diperbarui", "duplikat", "ditolak")},
            )
            ss.pop("prev", None)
            ss["u_ver"] = ver + 1
        st.rerun()


def halaman_unggah():
    with card():
        t1, t2 = st.tabs(["Unggah data", "Riwayat unggahan"])
        with t1:
            _form_unggah()
        with t2:
            _tabel_unggah(db.riwayat_upload(db.get_engine()), tinggi=520)


def card():
    global _card_n
    _card_n += 1
    return st.container(key=f"card_{_card_n}")


def insight_grafik(teks):
    """Kotak insight (ikon lampu) sebagai kotak sendiri di luar kartu grafik, tepat di bawahnya."""
    try:
        insight(teks, luar=True)
    except TypeError:  # theme.py lama belum mengenal varian luar-kartu
        insight(teks)


def _judul_grafik(fig):
    """Ambil judul dari grafik agar ditampilkan sebagai teks biasa di atasnya.

    Judul di dalam Plotly tidak bisa turun baris, sehingga terpotong di layar sempit.
    Ruang judul di dalam grafik ikut dikurangi; area gambarnya tidak berubah.
    """
    teks = " ".join(re.sub(r"<[^>]+>", " ", str(fig.layout.title.text or "")).split())
    if not teks:
        return ""
    atas = fig.layout.margin.t if fig.layout.margin.t is not None else 92
    potong = int(min(30, max(0, atas - 24)))
    fig.update_layout(title_text="", margin_t=atas - potong)
    if fig.layout.height:
        fig.update_layout(height=fig.layout.height - potong)
    return teks


def plot(fig, catatan=None):
    with card():
        judul = _judul_grafik(fig)
        if judul:
            st.markdown(f'<div class="ios-box-head chart-judul">{html.escape(judul)}</div>', unsafe_allow_html=True)
        st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG, key=f"plot_{_card_n}")
    if catatan:  # di luar kartu grafik
        insight_grafik(catatan)


def rapi(d):
    return d.rename(columns=lambda c: str(c).replace("_", " "))


def tbl(data, rupiah=(), **kw):
    d = rapi(data)
    cfg = kw.get("column_config") or {}
    with card():
        tabel_hidup(
            d,
            rupiah=[c for c in rupiah if c in d.columns],
            bar=[c for c in cfg if c in d.columns],
            pil=[c for c in ["Kategori"] if c in d.columns],
            tinggi=kw.get("height", 460),
        )


def pilih_n(label, total, default, maks, key):
    if total <= 3:
        return total
    return st.slider(label, 3, min(maks, total), min(default, total), key=key)


def butuh_data(data, nama):
    if data.empty:
        st.warning(f"Tidak ada data {nama}.")
        return False
    return True


def grid_insight(items):
    cols = st.columns(len(items))
    for c, it in zip(cols, items):
        with c:
            insight_card(*it)


def insight_penjualan():
    menu, kat = mt.omzet_menu(df), mt.omzet_kategori(df)
    _, r_hari = mt.hari_rata(df)
    cnt, _, _, _ = mt.slot_jam(df)
    items = [
        (
            "Menu omzet tertinggi",
            menu.iloc[0]["Nama_Produk"],
            f"{mt.persen(menu.iloc[0]['Persen'], 2)} ({mt.rp_singkat(menu.iloc[0]['Omzet'])})",
            "trophy",
            "caramel",
        ),
        (
            "Kategori terbesar",
            kat.iloc[0]["Kategori"],
            f"{mt.persen(kat.iloc[0]['Persen'])} ({len(kat)} kategori)",
            "pie",
            "brown",
        ),
        (
            "Hari teramai",
            r_hari.idxmax(),
            f"Rata rata {mt.rp(r_hari.max())} per hari",
            "calendar",
            "sage",
        ),
    ]
    if cnt.values.sum() > 0:
        slot = cnt.sum(axis=1).idxmax()
        items.append(("Jam tersibuk", slot, f"{mt.angka(cnt.sum(axis=1).max())} transaksi", "clock", "amber"))
    return items


def _gabung(bagian):
    bagian = [str(x) for x in bagian]
    if len(bagian) <= 1:
        return "".join(bagian)
    return ", ".join(bagian[:-1]) + " dan " + bagian[-1]


def _jam_label(j):
    try:
        return f"{int(float(j)):02d}.00"
    except (TypeError, ValueError):
        return str(j)


def ins_omzet_bulanan(b):
    if b is None or len(b) == 0:
        return ""
    if len(b) == 1:
        x = b.iloc[0]
        teks = f"Periode ini hanya mencakup <b>{x['Bulan']}</b> dengan omzet <b>{mt.rp_singkat(x['Total'])}</b>"
        if float(x["Total"]) > 0:
            teks += f", {mt.persen(float(x['Minuman']) / float(x['Total']) * 100)} dari Minuman"
        if "Omzet_per_Hari" in b.columns:
            teks += f" (rata-rata {mt.rp_singkat(x['Omzet_per_Hari'])} per hari)"
        return teks + "."
    top, low = b.loc[b["Total"].idxmax()], b.loc[b["Total"].idxmin()]
    teks = (
        f"Omzet tertinggi <b>{top['Bulan']}</b> ({mt.rp_singkat(top['Total'])}), "
        f"terendah <b>{low['Bulan']}</b> ({mt.rp_singkat(low['Total'])})."
    )
    n_min = int((b["Minuman"] > b["Makanan"]).sum())
    total = float(b["Total"].sum())
    if total > 0:
        porsi = mt.persen(float(b["Minuman"].sum()) / total * 100)
        if n_min == len(b):
            teks += f" <b>Minuman</b> unggul di semua bulan ({porsi} omzet)"
        else:
            teks += f" <b>Minuman</b> unggul di {n_min} dari {len(b)} bulan ({porsi} omzet)"
        if "Omzet_per_Hari" in b.columns:
            awal, akhir = b.iloc[0], b.iloc[-1]
            arah = "naik" if akhir["Omzet_per_Hari"] > awal["Omzet_per_Hari"] else "turun"
            if akhir["Omzet_per_Hari"] == awal["Omzet_per_Hari"]:
                arah = "tetap"
            teks += (
                f"; rata-rata omzet harian {arah} dari {mt.rp_singkat(awal['Omzet_per_Hari'])} ({awal['Bulan']}) "
                f"ke {mt.rp_singkat(akhir['Omzet_per_Hari'])} ({akhir['Bulan']})"
            )
        teks += "."
    return teks


def ins_unit_kategori(kat):
    if kat is None or kat.empty:
        return ""
    t = kat.sort_values("Unit", ascending=False)
    n_bawah = 2 if len(t) >= 5 else (1 if len(t) == 4 else 0)
    atas = t.head(min(3, len(t) - n_bawah))
    teks = "Volume terbesar: " + _gabung(f"<b>{x.Kategori}</b> ({mt.angka(x.Unit)} unit)" for x in atas.itertuples()) + "."
    if n_bawah:
        bawah = t.tail(n_bawah)
        teks += (
            " " + _gabung(f"<b>{x.Kategori}</b> ({mt.angka(x.Unit)})" for x in bawah.itertuples())
            + " paling rendah."
        )
    return teks


def ins_tren_harian(h):
    if h is None or len(h) < 2:
        return ""
    maks, mins = h.loc[h["Omzet"].idxmax()], h.loc[h["Omzet"].idxmin()]
    teks = (
        f"Omzet harian bergerak dari <b>{mt.rp_singkat(mins['Omzet'])}</b> ({tgl_id(mins['Tanggal'])}) "
        f"sampai <b>{mt.rp_singkat(maks['Omzet'])}</b> ({tgl_id(maks['Tanggal'])})."
    )
    if "MA7" in h.columns and h["MA7"].notna().any():
        di_atas = int((h["Omzet"] > h["MA7"]).sum())
        awal, akhir = h["MA7"].dropna().iloc[0], h["MA7"].dropna().iloc[-1]
        arah = "naik" if akhir > awal * 1.02 else ("turun" if akhir < awal * 0.98 else "stabil")
        teks += (
            f" <b>{mt.angka(di_atas)}</b> dari {mt.angka(len(h))} hari berada di atas rata-rata 7 hari, "
            f"yang kini {mt.rp_singkat(akhir)} ({arah} dibanding awal periode)."
        )
    return teks


def ins_kontribusi_kategori(kat):
    if kat is None or kat.empty:
        return ""
    t = kat.sort_values("Omzet", ascending=False)
    n_bawah = 2 if len(t) >= 5 else (1 if len(t) == 4 else 0)
    atas = t.head(min(3, len(t) - n_bawah))
    teks = (
        f"Dari total omzet <b>{mt.rp_singkat(t['Omzet'].sum())}</b>, "
        + _gabung(f"<b>{x.Kategori}</b> ({mt.persen(x.Persen)})" for x in atas.itertuples())
        + f" menyumbang {mt.persen(atas['Persen'].sum())}."
    )
    if n_bawah:
        bawah = t.tail(n_bawah)
        teks += (
            " " + _gabung(f"{x.Kategori} ({mt.persen(x.Persen)})" for x in bawah.itertuples())
            + " memiliki porsi omzet paling kecil."
        )
    return teks


def ins_metode_bayar(bayar, kolom="Metode_Pembayaran"):
    if bayar is None or bayar.empty:
        return ""
    t = bayar.sort_values("Persen", ascending=False)
    top = t.iloc[0]
    teks = f"<b>{top[kolom]}</b> mendominasi <b>{mt.persen(top['Persen'])}</b> omzet"
    if "Transaksi" in t.columns:
        teks += f" ({mt.angka(top['Transaksi'])} transaksi)"
    if len(t) > 1:
        teks += f", disusul <b>{t.iloc[1][kolom]}</b> {mt.persen(t.iloc[1]['Persen'])}"
    teks += "."
    if len(t) > 2:
        sisa = t.iloc[2:]
        teks += " " + _gabung(f"{r[kolom]} ({mt.persen(r['Persen'])})" for _, r in sisa.iterrows()) + " memiliki porsi omzet lebih kecil."
    return teks


def ins_tipe_pesanan(tipe, kolom="Tipe_Pesanan"):
    if tipe is None or tipe.empty:
        return ""
    t = tipe.sort_values("Persen", ascending=False)
    top = t.iloc[0]
    teks = f"<b>{top[kolom]}</b> menyumbang <b>{mt.persen(top['Persen'])}</b> omzet"
    if len(t) > 1:
        teks += ", di atas " + _gabung(f"{r[kolom]} ({mt.persen(r['Persen'])})" for _, r in t.iloc[1:].iterrows())
    teks += "."
    return teks


def ins_omzet_hari(r_hari, rata_all, sel=None):
    if r_hari is None or len(r_hari) == 0:
        return ""
    puncak = r_hari.idxmax()
    if sel:
        tanda = "+" if sel["persen"] >= 0 else "-"
        return (
            f"Akhir pekan rata-rata <b>{mt.rp(sel['wk'])}</b> per hari, <b>{tanda}{mt.persen(abs(sel['persen']))}</b> "
            f"dibanding hari kerja ({mt.rp(sel['wd'])}); rata-rata keseluruhan {mt.rp(rata_all)}. "
            f"Puncak di <b>{puncak}</b> ({mt.rp(r_hari.max())} per hari)."
        )
    return (
        f"Tertinggi <b>{puncak}</b> ({mt.rp(r_hari.max())}), terendah <b>{r_hari.idxmin()}</b> ({mt.rp(r_hari.min())}); "
        f"rata-rata keseluruhan {mt.rp(rata_all)}."
    )


def ins_heatmap(m):
    if m is None or m.empty or float(m.fillna(0).values.sum()) <= 0:
        return ""
    m = m.fillna(0)
    sel = m.stack().sort_values(ascending=False, kind="stable")
    (h0, j0), v0 = sel.index[0], sel.iloc[0]
    teks = f"Paling padat <b>{h0} pukul {_jam_label(j0)}</b> ({mt.angka(v0, 1)} transaksi)"
    berikut = sel.iloc[1:3]
    if len(berikut):
        teks += ", diikuti " + _gabung(f"{h} {_jam_label(j)} ({mt.angka(v, 1)})" for (h, j), v in berikut.items())
    teks += "."
    per_jam = m.mean(axis=0)
    sibuk = per_jam[per_jam >= float(m.values.mean())]
    if len(sibuk) and len(sibuk) < len(per_jam):
        sepi = per_jam.drop(sibuk.index).sort_values().head(2).sort_index()
        teks += (
            f" Jam sibuk sekitar <b>{_jam_label(sibuk.index[0])}–{_jam_label(sibuk.index[-1])}</b>; "
            f"paling sepi pukul {_gabung(_jam_label(j) for j in sepi.index)}."
        )
    return teks


# ---------- Insight halaman Produk: bahasa sehari-hari, dihitung dari data ----------
def _satu_dari(persen):
    """52,0 -> 'lebih dari separuh'; 12,5 -> 'sekitar 1 dari 8'."""
    if persen >= 50:
        return "lebih dari separuh"
    if persen <= 0:
        return "hampir tidak ada"
    return f"sekitar 1 dari {max(2, int(round(100 / persen)))}"


def ins_produk_terlaris(by_unit, n, total_unit):
    if by_unit is None or len(by_unit) == 0 or not total_unit:
        return ""
    a = by_unit.iloc[0]
    porsi = a["Unit"] / total_unit * 100
    top = by_unit.head(n)
    teks = (
        f"<b>{a['Nama_Produk']}</b> paling laku: {mt.angka(a['Unit'])} porsi, "
        f"{_satu_dari(porsi)} porsi yang terjual ({mt.persen(porsi)})."
    )
    if len(top) > 1:
        teks += (
            f" {len(top)} produk di grafik ini mencakup <b>{mt.persen(top['Unit'].sum() / total_unit * 100)}</b> "
            f"dari semua porsi."
        )
    return teks


def ins_produk_omzet(by_omzet, by_unit, n):
    if by_omzet is None or len(by_omzet) == 0:
        return ""
    b, a = by_omzet.iloc[0], by_unit.iloc[0]
    teks = (
        f"<b>{b['Nama_Produk']}</b> menghasilkan uang terbanyak: {mt.rp_singkat(b['Omzet'])} "
        f"({mt.persen(b['Kontribusi'])} dari total omzet). "
    )
    if a["Nama_Produk"] == b["Nama_Produk"]:
        teks += "Produk ini juga yang paling laku."
    else:
        teks += f"Yang paling laku justru <b>{a['Nama_Produk']}</b>."
    top_u, top_o = by_unit.head(n), by_omzet.head(n)
    hanya_omzet = [x for x in top_o["Nama_Produk"] if x not in set(top_u["Nama_Produk"])]
    if hanya_omzet:
        teks += f" <b>{hanya_omzet[0]}</b> masuk {len(top_o)} besar omzet, tetapi tidak masuk {len(top_u)} besar jumlah terjual."
    return teks


def ins_peta_kontribusi(p):
    t = p[p["Omzet"] > 0]
    if len(t) == 0:
        return ""
    total = t["Omzet"].sum()
    kat = t.groupby("Kategori")["Omzet"].sum().sort_values(ascending=False)
    besar = kat.index[0]
    dalam = t[t["Kategori"] == besar].sort_values("Omzet", ascending=False)
    juara = dalam.iloc[0]
    teks = (
        f"Kotak terbesar adalah <b>{besar}</b>: {mt.persen(kat.iloc[0] / total * 100)} omzet dari {len(dalam)} produk, "
        f"paling besar dari <b>{juara['Nama_Produk']}</b> ({mt.persen(juara['Omzet'] / total * 100)})."
    )
    if len(kat) > 1:
        teks += (
            f" Kategori <b>{kat.index[-1]}</b> paling kecil ({mt.persen(kat.iloc[-1] / total * 100)} omzet)."
        )
    return teks


def ins_kontribusi_produk(p):
    t = p[p["Omzet"] > 0].sort_values("Kontribusi", ascending=False)
    if len(t) == 0:
        return ""
    rata = 100 / len(t)
    di_atas = int((t["Kontribusi"] > rata).sum())
    n5 = min(5, len(t))
    return (
        f"Kalau omzet dibagi rata, tiap produk menyumbang {mt.persen(rata)}; hanya <b>{di_atas} dari {len(t)}</b> produk "
        f"yang melewati garis itu. {n5} produk teratas saja sudah menghasilkan <b>{mt.persen(t['Kontribusi'].head(n5).sum())}</b> "
        f"omzet."
    )


def _arah_tren(seri, gran):
    """'naik' / 'turun' / 'stabil': bandingkan sepertiga awal dengan sepertiga akhir periode."""
    v = seri.astype(float)
    if gran != "Harian" and len(v) >= 5:
        v = v.iloc[1:-1]  # periode pertama dan terakhir bisa belum penuh
    if len(v) < 3:
        return None
    n = max(1, len(v) // 3)
    awal, akhir = v.iloc[:n].mean(), v.iloc[-n:].mean()
    if awal == 0 and akhir == 0:
        return None
    if awal == 0:
        return "naik"
    ubah = (akhir - awal) / awal
    return "naik" if ubah > 0.1 else ("turun" if ubah < -0.1 else "stabil")


def ins_tren_produk(w, pilih, gran, metrik):
    if w is None or len(w) == 0 or not pilih:
        return ""
    pre, sat = ("Rp", "") if metrik == "Omzet" else ("", " porsi")
    puncak, arah = [], {"naik": [], "turun": [], "stabil": []}
    for nm in pilih:
        if nm not in w.columns or w[nm].sum() == 0:
            puncak.append(f"<b>{nm}</b> belum terjual")
            continue
        puncak.append(f"<b>{nm}</b> pada {_label_periode(w[nm].idxmax(), gran)} ({pre}{mt.angka(w[nm].max())}{sat})")
        a = _arah_tren(w[nm], gran)
        if a:
            arah[a].append(f"<b>{nm}</b>")
    teks = "Penjualan tertinggi: " + "; ".join(puncak) + "."
    bagian = [f"{_gabung(v)} {k}" for k, v in arah.items() if v]
    if bagian:
        teks += " Dibanding awal periode, " + ", ".join(bagian)
        teks += "."
    if gran != "Harian":
        satuan = "minggu" if gran == "Mingguan" else "bulan"
        teks += f" Angka {satuan} pertama dan terakhir bisa belum penuh."
    return teks


def ins_kategori_gabungan(k):
    if k is None or len(k) == 0:
        return ""
    ko = k.sort_values("Omzet", ascending=False)
    kt, ku = ko.iloc[0], k.sort_values("Unit", ascending=False).iloc[0]
    teks = (
        f"<b>{kt['Kategori']}</b> menghasilkan uang terbanyak: {mt.rp_singkat(kt['Omzet'])} "
        f"({mt.persen(kt['Kontribusi'])} omzet) dari {mt.angka(kt['Unit'])} porsi."
    )
    if ku["Kategori"] != kt["Kategori"]:
        teks += f" Yang paling banyak terjual justru <b>{ku['Kategori']}</b> ({mt.angka(ku['Unit'])} porsi)."
    if len(ko) > 1:
        kk = ko.iloc[-1]
        teks += (
            f" <b>{kk['Kategori']}</b> paling kecil ({mt.persen(kk['Kontribusi'])} omzet, {mt.angka(kk['Unit'])} porsi)."
        )
    return teks


def ins_sebaran_kategori(p):
    t = p[p["Unit"] > 0]
    baris = []
    for kat, g in t.groupby("Kategori"):
        if len(g) < 2:
            continue
        g = g.sort_values("Unit", ascending=False)
        atas, bawah = g.iloc[0], g.iloc[-1]
        baris.append((atas["Unit"] / bawah["Unit"], kat, atas, bawah))
    if not baris:
        return "Belum ada kategori dengan dua produk terjual atau lebih untuk dibandingkan."
    baris.sort(key=lambda x: x[0], reverse=True)
    kali, kat, atas, bawah = baris[0]
    teks = (
        f"Di <b>{kat}</b> jaraknya paling lebar: <b>{atas['Nama_Produk']}</b> terjual "
        f"{mt.angka(atas['Unit'])} porsi, sedangkan <b>{bawah['Nama_Produk']}</b> hanya {mt.angka(bawah['Unit'])}."
    )
    if len(baris) > 1:
        _, kat2, atas2, bawah2 = baris[-1]
        teks += (
            f" <b>{kat2}</b> paling merata ({mt.angka(bawah2['Unit'])}–{mt.angka(atas2['Unit'])} porsi)."
        )
    return teks


def ins_permintaan_top(s, n):
    if s is None or len(s) == 0:
        return ""
    t0 = s.iloc[0]
    rata, naik_turun = float(t0["Rata2_Unit"]), float(t0["StdDev_Unit"])
    bawah, atas = max(0.0, rata - naik_turun), rata + naik_turun
    teks = f"<b>{t0['Nama_Produk']}</b> paling banyak dipesan: rata-rata {mt.angka(rata, 1)} porsi per hari"
    if "Maks_Unit" in s.columns:
        teks += f", pernah sampai {mt.angka(t0['Maks_Unit'])} porsi dalam sehari"
    return teks + (
        f". Rentang pada garis oranye (rata-rata beserta naik-turun hariannya): "
        f"<b>{mt.angka(bawah, 0)}–{mt.angka(atas, 0)} porsi</b> per hari."
    )


def ins_permintaan_fluktuasi(s, hari_n=None):
    if s is None or len(s) == 0:
        return ""
    v = s.dropna(subset=["CV"]) if "CV" in s.columns else s.iloc[0:0]
    teks = ""
    if len(v):
        ramai = v[v["Rata2_Unit"] >= v["Rata2_Unit"].median()]
        stabil = (ramai if len(ramai) else v).sort_values("CV").iloc[0]
        labil = v.sort_values("CV", ascending=False).iloc[0]
        teks += (
            f"<b>{stabil['Nama_Produk']}</b> laku dan paling stabil (rata-rata {mt.angka(stabil['Rata2_Unit'], 1)} porsi per hari)."
        )
        if labil["Nama_Produk"] != stabil["Nama_Produk"]:
            teks += f" <b>{labil['Nama_Produk']}</b> paling sulit ditebak"
            kosong = labil.get("Hari_Tanpa_Jual_%")
            if kosong is not None and pd.notna(kosong) and kosong > 0:
                teks += f" (tidak terjual pada {mt.persen(kosong, 0)} hari)"
            teks += "."
    if hari_n is not None and hari_n < 30:
        teks += f" Periode data hanya {mt.angka(hari_n)} hari (kurang dari 30 hari)."
    return teks


def ins_penjualan_terendah(rendah, total_unit, hari, n_nol=0):
    if rendah is None or len(rendah) == 0:
        return ""
    z = rendah.iloc[0]
    if z["Unit"] == 0:
        teks = f"<b>{z['Nama_Produk']}</b> ({z['Kategori']}) tidak terjual sama sekali dalam {mt.angka(hari)} hari."
    else:
        per_hari = z["Unit"] / max(hari, 1)
        laju = (
            f"sekitar {mt.angka(per_hari, 1)} porsi per hari" if per_hari >= 1
            else f"kira-kira 1 porsi tiap {mt.angka(1 / per_hari, 0)} hari"
        )
        teks = f"<b>{z['Nama_Produk']}</b> ({z['Kategori']}) paling sepi: {mt.angka(z['Unit'])} porsi dalam {mt.angka(hari)} hari, {laju}."
    porsi = rendah["Unit"].sum() / total_unit * 100 if total_unit else 0.0
    teks += (
        f" {len(rendah)} produk di grafik ini menyumbang <b>{mt.persen(rendah['Kontribusi'].sum())}</b> omzet "
        f"dan {mt.persen(porsi)} porsi"
    )
    if n_nol:
        teks += f", dan ada <b>{n_nol}</b> produk yang tidak terjual"
    teks += "."
    if hari < 30:
        teks += f" Periode data hanya {mt.angka(hari)} hari (kurang dari 30 hari)."
    return teks



def _label_periode(ts, gran):
    if gran == "Harian":
        return tgl_id(ts)
    if gran == "Mingguan":
        return f"minggu {tgl_id(ts)}"
    return f"{NAMA_BULAN[ts.month]} {ts.year}"


def _chart_prediksi_ios(df_pred: pd.DataFrame, tampil_interval: bool) -> go.Figure:
    grafik_df = df_pred.assign(tanggal_dt=pd.to_datetime(df_pred["tanggal"]))
    fig = go.Figure()

    if tampil_interval and {"omzet_bawah", "omzet_atas"}.issubset(grafik_df.columns):
        fig.add_trace(
            go.Scatter(
                x=grafik_df["tanggal_dt"],
                y=grafik_df["omzet_atas"],
                mode="lines",
                name="Batas Atas",
                line=dict(color="#C8A47E", width=1.5, dash="dot"),
                hovertemplate="<b>Batas Atas · %{x|%d %b %Y}</b><br>Rp %{y:,.0f}<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=grafik_df["tanggal_dt"],
                y=grafik_df["omzet_bawah"],
                mode="lines",
                name="Batas Bawah",
                line=dict(color="#8C8178", width=1.5, dash="dot"),
                fill="tonexty",
                fillcolor="rgba(232, 216, 197, 0.30)",
                hovertemplate="<b>Batas Bawah · %{x|%d %b %Y}</b><br>Rp %{y:,.0f}<extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=grafik_df["tanggal_dt"],
            y=grafik_df["omzet_prediksi"],
            mode="lines+markers",
            name="Proyeksi Omzet",
            line=dict(color=PALETTE["espresso"], width=2.6),
            marker=dict(size=6, color=PALETTE["amber"], line=dict(color=PALETTE["espresso"], width=1.4)),
            hovertemplate="<b>Proyeksi Omzet · %{x|%d %b %Y}</b><br>Rp %{y:,.0f}<extra></extra>",
        )
    )

    fig = style_fig(fig, height=300, legend=True)
    fig.update_layout(margin=dict(l=6, r=8, t=38, b=6))
    fig.update_xaxes(tickformat="%d %b")
    fig.update_yaxes(tickprefix="Rp ")
    return fig


def tampil_analisis_spk(hasil):
    """Analisis tambahan memakai hasil proyeksi yang sama, tanpa mengubahnya."""
    st.subheader("Saran Persiapan Harian & Prioritas Menu")
    st.caption("Panduan praktis untuk menyiapkan stok menu berdasarkan perkiraan ramai dan penjualan.")
    try:
        from spk import (
            evaluasi_fuzzy_stok,
            hitung_saw_menu,
            siapkan_df_menu_spk,
            tabel_keputusan_df,
        )
    except ModuleNotFoundError as err:
        if err.name != "spk":
            raise
        st.warning("Analisis SPK belum tersedia. Letakkan spk.py di folder yang sama dengan app.py.")
        return

    daftar_hari = hasil.get("data", []) if isinstance(hasil, dict) else []
    if daftar_hari:
        opsi_tgl = [str(item.get("tanggal", f"Hari {i+1}")) for i, item in enumerate(daftar_hari)]
        idx_pilih = st.selectbox(
            "Pilih tanggal",
            options=range(len(daftar_hari)),
            format_func=lambda idx: opsi_tgl[idx],
            key="spk_pilih_tanggal",
        )
        hari_terpilih = daftar_hari[idx_pilih]
        peluang_hari = float(hari_terpilih.get("peluang_ramai", 0.5))
        df_menu_raw = siapkan_df_menu_spk(hari_terpilih.get("menu"))
        if not df_menu_raw.empty:
            rata_unit = float(df_menu_raw["prediksi_unit"].mean())
            max_unit = float(df_menu_raw["prediksi_unit"].max())
            fuzzy_info = evaluasi_fuzzy_stok(
                peluang_ramai=peluang_hari,
                prediksi_unit=max_unit,
                rata_unit=rata_unit,
            )
            st.markdown(
                """<style>
                .st-key-spk_ringkasan [data-testid="stMetricValue"],
                .st-key-spk_ringkasan [data-testid="stMetricValue"] > div {
                    white-space: normal !important;
                    overflow: visible !important;
                    text-overflow: clip !important;
                    overflow-wrap: normal !important;
                    word-break: normal !important;
                }
                @media (max-width: 768px) {
                    .st-key-spk_ringkasan [data-testid="stHorizontalBlock"] {
                        flex-direction: column !important;
                    }
                    .st-key-spk_ringkasan [data-testid="stColumn"] {
                        width: 100% !important;
                        min-width: 0 !important;
                        flex: 1 1 auto !important;
                    }
                }
                </style>""",
                unsafe_allow_html=True,
            )
            with st.container(key="spk_ringkasan"):
                k1, k2, k3 = st.columns(3)
                k1.metric("Saran Stok Hari Ini", fuzzy_info["saran_singkat"])
                k2.metric("Peluang Hari Ramai", f"{peluang_hari * 100:.0f}%")
                k3.metric("Indeks Kesiapan Stok", f"{fuzzy_info['skor_fuzzy']}/100")
            st.info(fuzzy_info["penjelasan"])
            df_saw = hitung_saw_menu(df_menu_raw)
            st.markdown("**Urutan Menu yang Perlu Diprioritaskan**")
            tampil_saw = df_saw[["peringkat", "menu", "perkiraan_porsi", "saran_stok", "prioritas"]].rename(
                columns={
                    "peringkat": "No",
                    "menu": "Menu",
                    "perkiraan_porsi": "Perkiraan Terjual (porsi)",
                    "saran_stok": "Saran Disiapkan (porsi)",
                    "prioritas": "Status Prioritas",
                }
            )
            st.dataframe(tampil_saw, use_container_width=True, hide_index=True)
            with st.expander("Rincian perhitungan teknis (SAW & Fuzzy)"):
                st.caption("Ditampilkan untuk keperluan dokumentasi/evaluasi metode.")
                st.dataframe(
                    df_saw[["peringkat", "menu", "skor_saw"]],
                    use_container_width=True,
                    hide_index=True,
                )
                st.json(fuzzy_info["keanggotaan"])
        else:
            st.info("Rincian per menu untuk tanggal ini belum tersedia.")
    st.markdown("**Panduan Cepat Ambil Keputusan**")
    st.dataframe(tabel_keputusan_df(), use_container_width=True, hide_index=True)


def halaman_overview():
    tgl_max = df_all["Tanggal"].max()
    tgl_min_30 = max(df_all["Tanggal"].min(), tgl_max - pd.Timedelta(days=29))
    df_ov = df_all[df_all["Tanggal"].between(tgl_min_30, tgl_max)].copy()
    if df_ov.empty:
        df_ov = df_all.copy()

    st.markdown(
        f'<div class="ios-banner">'
        f'<div>'
        f'<div class="ios-banner-title">Kondisi 30 hari terakhir</div>'
        f'</div>'
        f'<span class="ios-pill">{tgl_id(tgl_min_30)} – {tgl_id(tgl_max)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # A. Ringkasan Penjualan 30 Hari Terakhir
    k = mt.kpi_penjualan(df_ov)
    p = mt.ringkasan_produk(df_ov)
    by_unit = p.sort_values(["Unit", "Omzet"], ascending=False).reset_index(drop=True)
    by_omzet = p.sort_values(["Omzet", "Unit"], ascending=False).reset_index(drop=True)
    top_unit = by_unit.iloc[0] if not by_unit.empty else None
    top_omzet = by_omzet.iloc[0] if not by_omzet.empty else None
    total_unit = max(int(p["Unit"].sum()), 1)

    c = st.columns(4, gap="medium")
    with c[0]:
        ov_kpi_card(
            judul="Total Omzet",
            nilai=mt.rp(k["omzet"]),
            sub_html=f'<span style="color:#4A3025;font-weight:600">{k["hari"]} hari aktif</span> tercatat',
            foot_kiri="Rata-rata harian",
            foot_kanan=f"{mt.rp(k['avg_hari'])} / hari",
            sisi="sales",
            tip="Total pendapatan kotor pada 30 hari terakhir.",
            pct=min(100.0, (k["hari"] / 30.0) * 100.0),
        )
    with c[1]:
        ov_kpi_card(
            judul="Transaksi & Terjual",
            nilai=f"{mt.angka(k['transaksi'])} <span style='font-size:.82rem;font-weight:500;color:#8C8178'>transaksi</span>",
            sub_html=f'<span style="color:#795548;font-weight:600">{mt.angka(k["unit"])} porsi terjual</span>',
            foot_kiri="Rata-rata keranjang",
            foot_kanan=f"{mt.angka(k['item_per_trx'], 2)} item / trx",
            sisi="mix",
            tip="Volume struk transaksi dan total porsi menu yang keluar.",
            pct=min(100.0, k["item_per_trx"] * 35.0),
        )
    with c[2]:
        if top_unit is not None:
            porsi_top_unit = float(top_unit["Unit"] / total_unit * 100.0)
            ov_kpi_card(
                judul="Produk Terlaris",
                nilai=html.escape(str(top_unit["Nama_Produk"])),
                sub_html=f'<span style="color:#B98555;font-weight:600">{mt.angka(top_unit["Unit"])} terjual</span> · {html.escape(str(top_unit["Kategori"]))}',
                foot_kiri="Porsi dari total terjual",
                foot_kanan=f"{mt.persen(porsi_top_unit)} total terjual",
                sisi="prod",
                tip="Menu dengan jumlah unit terjual terbanyak.",
                kecil=True,
                pct=porsi_top_unit * 3.0,
            )
        else:
            ov_kpi_card("Produk Terlaris", "-", "Tidak ada data", "Porsi terjual", "-", sisi="prod", kecil=True, pct=0)
    with c[3]:
        if top_omzet is not None:
            kontrib_top = float(top_omzet["Kontribusi"])
            ov_kpi_card(
                judul="Omzet Produk Terbesar",
                nilai=html.escape(str(top_omzet["Nama_Produk"])),
                sub_html=f'<span style="color:#4A3025;font-weight:600">{mt.rp(top_omzet["Omzet"])}</span> pendapatan menu',
                foot_kiri="Kontribusi ke omzet",
                foot_kanan=f"{mt.persen(kontrib_top, 1)} total omzet",
                sisi="sales",
                tip="Menu penyumbang pendapatan Rupiah terbesar.",
                kecil=True,
                pct=kontrib_top * 3.0,
            )
        else:
            ov_kpi_card("Omzet Produk Terbesar", "-", "Tidak ada data", "Kontribusi", "-", sisi="sales", kecil=True, pct=0)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # B. Analisis Tren dan Produk
    h = mt.harian(df_ov)
    puncak_h = h.loc[h["Omzet"].idxmax()] if not h.empty else None
    b2_kiri, b2_kanan = st.columns([1.3, 1], gap="medium")
    with b2_kiri:
        with card():
            hdr_l, hdr_r = st.columns([1.6, 1], vertical_alignment="center")
            with hdr_l:
                st.markdown('<div class="ios-box-head">Tren Omzet Harian</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-box-sub">Pergerakan pendapatan harian dibandingkan rata-rata</div>', unsafe_allow_html=True)
            with hdr_r:
                if puncak_h is not None:
                    st.markdown(
                        f'<div class="ios-peak-pill">'
                        f'<span>Rata-rata:</span> <b class="caramel">{mt.rp_singkat(h["Omzet"].mean())}</b>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            fig_tren = ch.tren_omzet(h)
            fig_tren.update_layout(title_text="", height=330, margin=dict(t=28, b=8, l=8, r=8))
            st.plotly_chart(fig_tren, width="stretch", config=PLOT_CONFIG, key="ov_tren")

    with b2_kanan:
        with card():
            with st.container(key="rank_header"):
                hdr_l, hdr_r = st.columns([1.25, 1], gap="small", vertical_alignment="top")
                with hdr_l:
                    st.markdown('<div class="ios-box-head">Peringkat Produk Terlaris</div><div class="ios-box-sub rank-sub">6 menu · kontribusi</div>', unsafe_allow_html=True)
                with hdr_r:
                    pilihan_rank = st.radio(
                        "Urutan",
                        ["Jumlah Terjual", "Total Omzet"],
                        horizontal=True,
                        label_visibility="collapsed",
                        key="ov_rank_mode",
                    )
            kol_rank = "Unit" if pilihan_rank == "Jumlah Terjual" else "Omzet"
            sumber_rank = by_unit.head(6) if kol_rank == "Unit" else by_omzet.head(6)
            fig_rank = ch.bar_produk(sumber_rank, kol_rank, "")
            fig_rank.update_layout(height=330, margin=dict(t=16, b=8, l=8, r=8))
            st.plotly_chart(fig_rank, width="stretch", config=PLOT_CONFIG, key="ov_rank")

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # C. Komposisi Penjualan
    kat = mt.omzet_kategori(df_ov)
    bayar = mt.komposisi(df_ov, "Metode_Pembayaran")
    tipe = mt.komposisi(df_ov, "Tipe_Pesanan")
    menu = mt.omzet_menu(df_ov)

    b3_kiri, b3_kanan = st.columns(2, gap="medium")
    with b3_kiri:
        with card():
            st.markdown('<div class="ios-box-head">Komposisi Metode Bayar & Tipe Pesanan</div>', unsafe_allow_html=True)
            st.markdown('<div class="ios-box-sub">Sebaran pendapatan berdasarkan metode bayar dan tipe pesanan</div>', unsafe_allow_html=True)
            pie_col1, pie_col2 = st.columns([5, 7], gap="medium", vertical_alignment="center")
            with pie_col1:
                st.plotly_chart(
                    _donut_komposisi(bayar, "Metode_Pembayaran", mt.rp_singkat(bayar["Omzet"].sum()), tinggi=230),
                    width="stretch",
                    config=PLOT_CONFIG,
                )
            with pie_col2:
                warna_bayar = (WARNA_URUT * (len(bayar) // len(WARNA_URUT) + 1))[: len(bayar)]
                baris_bayar = []
                for warna, row in zip(warna_bayar, bayar.itertuples()):
                    baris_bayar.append(
                        f'<div class="pay-row"><span class="pay-dot" style="background:{warna}"></span>'
                        f'<div class="pay-nama"><span>{html.escape(str(row.Metode_Pembayaran))}</span>'
                        f'<small>{mt.rp_singkat(row.Omzet)} · {mt.angka(row.Transaksi)} transaksi</small></div>'
                        f'<span class="pay-pct">{mt.persen(row.Persen, 1)}</span></div>'
                    )
                st.markdown(f'<div class="pay-list">{"".join(baris_bayar)}</div>', unsafe_allow_html=True)

            st.markdown(
                f'<div class="pay-sep"><span>Tipe Pesanan</span><span>Total omzet · {mt.rp_singkat(tipe["Omzet"].sum())}</span></div>',
                unsafe_allow_html=True,
            )
            tipe_boxes = []
            for row in tipe.itertuples():
                tipe_boxes.append(
                    f'<div class="ov-mini-box">'
                    f'<div class="ov-mini-top"><span>{html.escape(str(row.Tipe_Pesanan))}</span>'
                    f'<span class="ov-mini-pct">{mt.persen(row.Persen, 1)}</span></div>'
                    f'<div class="ov-mini-val">{mt.rp_singkat(row.Omzet)}</div>'
                    f'<div class="ov-mini-sub">{mt.angka(row.Transaksi)} transaksi</div>'
                    f'</div>'
                )
            st.markdown(f'<div class="ov-mini-grid tipe-grid">{"".join(tipe_boxes)}</div>', unsafe_allow_html=True)

    with b3_kanan:
        with card():
            st.markdown('<div class="ios-box-head">Kontribusi Kategori & Ringkasan Menu Utama</div>', unsafe_allow_html=True)
            st.markdown('<div class="ios-box-sub">Porsi omzet per kategori dan rincian 5 menu teratas</div>', unsafe_allow_html=True)
            kat_boxes = []
            for row in kat.head(3).itertuples():
                kat_boxes.append(
                    f'<div class="ov-mini-box">'
                    f'<div class="ov-mini-top"><span>{html.escape(str(row.Kategori))}</span>'
                    f'<span class="ov-mini-pct">{mt.persen(row.Persen, 1)}</span></div>'
                    f'<div class="ov-mini-val">{mt.rp_singkat(row.Omzet)}</div>'
                    f'<div class="ov-mini-sub">{mt.angka(row.Unit)} terjual</div>'
                    f'</div>'
                )
            st.markdown(f'<div class="ov-mini-grid">{"".join(kat_boxes)}</div>', unsafe_allow_html=True)

            top5 = menu.head(5).copy()
            if "Jumlah" not in top5.columns and "Unit" in top5.columns:
                top5["Jumlah"] = top5["Unit"]
            kol_top5 = [col for col in ["Nama_Produk", "Kategori", "Jumlah", "Omzet", "Persen"] if col in top5.columns]
            top5 = top5[kol_top5].rename(
                columns={
                    "Nama_Produk": "Nama Menu",
                    "Jumlah": "Terjual",
                    "Persen": "Porsi (%)",
                }
            )
            top5.insert(0, "No", range(1, len(top5) + 1))
            tabel_hidup(
                top5,
                rupiah=[c for c in ["Omzet"] if c in top5.columns],
                bar=[c for c in ["Porsi (%)"] if c in top5.columns],
                pil=[c for c in ["Kategori"] if c in top5.columns],
                peringkat="No",
                desimal=1,
            )

    # D. Model Prediksi Penjualan & Operasional
    artefak_dir = _path_artefak_prediksi()
    pakai_fallback = artefak_dir is None
    alasan_fallback = (
        "Folder model `artefak_model_starbud` (atau `artefak`) yang berisi `metadata_model.json` "
        "tidak ditemukan di folder dashboard maupun folder induknya."
        if artefak_dir is None
        else ""
    )
    meta = None
    models = None
    if artefak_dir is not None:
        try:
            meta, models = ambil_artefak_prediksi(artefak_dir)
        except Exception as err:
            pakai_fallback = True
            alasan_fallback = (
                f"Folder model ditemukan di `{str(artefak_dir).replace(chr(92), "/").rsplit("/", 1)[-1]}`, tetapi isinya gagal dibaca "
                f"({type(err).__name__}: {err})."
            )

    tgl_akhir_data = (
        str(meta["data_terakhir"])
        if (meta and meta.get("data_terakhir"))
        else df_all["Tanggal"].max().strftime("%Y-%m-%d")
    )
    default_mulai = (pd.Timestamp(tgl_akhir_data) + pd.Timedelta(days=1)).date()

    section(
        "Model Prediksi Penjualan & Operasional",
        f"Proyeksi harian omzet, transaksi, porsi terjual, dan par stok (Model ML) · Basis data s.d. {tgl_akhir_data}",
        besar=True,
        badge=f"{int(st.session_state.get('ov_jml_hari', 7))} Hari",
    )

    with card():
        c1, c2, c3, c4 = st.columns([1.4, 1.5, 1.3, 1.1], gap="medium", vertical_alignment="bottom")
        tgl_mulai = c1.date_input("Tanggal mulai prediksi", value=default_mulai, key="ov_tgl_mulai")
        jml_hari = c2.slider("Horizon prediksi (hari)", min_value=1, max_value=60, value=7, key="ov_jml_hari")
        ada_menu = True if pakai_fallback else (models.get("menu") is not None)
        pakai_menu = c3.checkbox("Hitung par stok per menu", value=ada_menu, disabled=not ada_menu, key="ov_pakai_menu")
        tampil_interval = c4.checkbox("Tampilkan rentang min–maks", value=True, key="ov_interval")

    if not pakai_fallback:
        try:
            hasil = prediksi_harian(
                mulai=str(tgl_mulai),
                hari=int(jml_hari),
                artefak_dir=artefak_dir,
                sertakan_menu=pakai_menu,
            )
            df_p = ke_tabel(hasil)
        except Exception as err:
            pakai_fallback = True
            st.warning(f"Model utama gagal dijalankan ({type(err).__name__}: {err}), memakai simulasi historis.")

    if pakai_fallback:
        hasil, df_p = _simulasi_prediksi_empiris(
            df_sumber=df_all,
            mulai_dt=pd.Timestamp(tgl_mulai),
            hari=int(jml_hari),
            sertakan_menu=pakai_menu,
        )
        hasil["meta"]["peringatan"] = (
            [f"Prediksi memakai rata-rata historis, bukan model. {alasan_fallback}"] if alasan_fallback else []
        )

    for p_warn in hasil["meta"].get("peringatan", []):
        st.warning(p_warn)

    rentang_pred = rentang_tgl_id(df_p["tanggal"].iloc[0], df_p["tanggal"].iloc[-1])
    hari_ramai = int((df_p["kategori_keramaian"] == "Ramai").sum())
    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        ov_kpi_card(
            judul="Proyeksi Total Omzet",
            nilai=mt.rp(df_p["omzet_prediksi"].sum()),
            sub_html=f'Rata-rata <span style="color:#4A3025;font-weight:600">{mt.rp(df_p["omzet_prediksi"].mean())}</span> / hari',
            foot_kiri="Rentang prediksi",
            foot_kanan=rentang_pred,
            sisi="sales",
            tip="Akumulasi estimasi pendapatan kotor selama horizon hari yang dipilih.",
            pct=80.0,
        )
    with p2:
        ov_kpi_card(
            judul="Proyeksi Transaksi",
            nilai=f"{mt.angka(df_p['transaksi_prediksi'].sum())} <span style='font-size:.82rem;font-weight:500;color:#8C8178'>struk</span>",
            sub_html=f'Rata-rata <span style="color:#795548;font-weight:600">{mt.angka(df_p["transaksi_prediksi"].mean(), 1)}</span> transaksi / hari',
            foot_kiri="Status hari ramai",
            foot_kanan=f"{hari_ramai} dari {len(df_p)} hari",
            sisi="mix",
            tip="Perkiraan jumlah transaksi harian beserta frekuensi hari berstatus Ramai.",
            pct=(hari_ramai / max(len(df_p), 1)) * 100.0,
        )
    with p3:
        ov_kpi_card(
            judul="Proyeksi Kebutuhan Menu",
            nilai=f"{mt.angka(df_p['unit_prediksi'].sum())} <span style='font-size:.82rem;font-weight:500;color:#8C8178'>porsi</span>",
            sub_html=f'Rata-rata <span style="color:#B98555;font-weight:600">{mt.angka(df_p["unit_prediksi"].mean(), 1)}</span> porsi / hari',
            foot_kiri="Rekomendasi stok",
            foot_kanan="Aktif per menu" if pakai_menu else "Nonaktif",
            sisi="prod",
            tip="Total porsi menu yang diperkirakan keluar untuk persiapan operasional.",
            pct=75.0 if pakai_menu else 25.0,
        )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    with card():
        st.markdown('<div class="ios-box-head">Kurva Proyeksi Omzet Harian</div>', unsafe_allow_html=True)
        st.markdown('<div class="ios-box-sub">Garis utama menunjukkan prediksi tengah beserta batas bawah & atas</div>', unsafe_allow_html=True)
        st.plotly_chart(_chart_prediksi_ios(df_p, tampil_interval), width="stretch", config=PLOT_CONFIG, key="ov_proyeksi")

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    with card():
        st.markdown('<div class="ios-box-head">Rincian Proyeksi Harian</div>', unsafe_allow_html=True)
        st.markdown('<div class="ios-box-sub">Estimasi omzet, transaksi, porsi terjual, dan tingkat keramaian per hari</div>', unsafe_allow_html=True)
        df_tampil_p = df_p.rename(
            columns={
                "tanggal": "Tanggal",
                "hari": "Hari",
                "tipe_hari": "Tipe Hari",
                "omzet_bawah": "Omzet Min",
                "omzet_prediksi": "Proyeksi Omzet",
                "omzet_atas": "Omzet Maks",
                "transaksi_prediksi": "Transaksi",
                "unit_prediksi": "Porsi Terjual",
                "kategori_keramaian": "Keramaian",
            }
        )
        kol_tampil_p = [
            c for c in [
                "Tanggal", "Hari", "Tipe Hari", "Omzet Min", "Proyeksi Omzet",
                "Omzet Maks", "Transaksi", "Porsi Terjual", "Pelauang Ramai", "Keramaian"
            ] if c in df_tampil_p.columns
        ]
        if "peluang_ramai" in df_tampil_p.columns:
            df_tampil_p = df_tampil_p.rename(columns={"peluang_ramai": "Peluang Ramai"})
            kol_tampil_p = [c if c != "Pelauang Ramai" else "Peluang Ramai" for c in kol_tampil_p]
        kol_rp = [c for c in ["Omzet Min", "Proyeksi Omzet", "Omzet Maks"] if c in df_tampil_p.columns]
        tabel_hidup(
            df_tampil_p[kol_tampil_p],
            rupiah=kol_rp,
            pil=[c for c in ["Tipe Hari", "Keramaian"] if c in kol_tampil_p],
            penuh=True,
            desimal=1,
        )

    if pakai_menu:
        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        daftar_tgl = [r["tanggal"] for r in hasil["data"]]
        with card():
            m_top1, m_top2 = st.columns([1.4, 1.4], vertical_alignment="bottom")
            with m_top1:
                st.markdown('<div class="ios-box-head">Rekomendasi Par Stok Harian per Menu</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-box-sub">Pilih tanggal dan cari menu untuk melihat kebutuhan persiapan stok</div>', unsafe_allow_html=True)
            with m_top2:
                f_col1, f_col2 = st.columns(2)
                tgl_pilih = f_col1.selectbox("Pilih tanggal", daftar_tgl, key="ov_tgl_menu")
                cari_menu = f_col2.text_input("Cari menu", placeholder="Ketik nama menu...", key="ov_cari_menu")

            item_tgl = next(r for r in hasil["data"] if r["tanggal"] == tgl_pilih)
            df_menu = pd.DataFrame(item_tgl.get("menu", []))
            if not df_menu.empty:
                df_menu = df_menu.rename(
                    columns={
                        "menu": "Nama Menu",
                        "prediksi_unit": "Prediksi Porsi",
                        "porsi_siap": "Par Stok Siap",
                    }
                )
                if cari_menu:
                    kol_nama = next(
                        (c for c in df_menu.columns if "nama" in c.lower() or "menu" in c.lower() or "produk" in c.lower()),
                        df_menu.columns[0],
                    )
                    df_menu = df_menu[df_menu[kol_nama].astype(str).str.contains(cari_menu, case=False, na=False)]
                tabel_hidup(df_menu, tinggi=380, desimal=1)

    with card():
        tampil_analisis_spk(hasil)


def halaman_penjualan():
    k = mt.kpi_penjualan(df)
    c = st.columns([1.35, 1, 1], gap="medium")
    with c[0]:
        kpi_card("Total Pendapatan", mt.rp(k["omzet"]), f"{k['hari']} hari aktif, rata rata {mt.rp(k['avg_hari'])} per hari", "banknote", "caramel", True)
    with c[1]:
        kpi_card("Total Transaksi", mt.angka(k["transaksi"]), f"{mt.angka(k['item_per_trx'], 2)} item per transaksi", "receipt", "brown")
    with c[2]:
        kpi_card("Produk Terjual", mt.angka(k["unit"]) + " porsi", f"{df['Nama_Produk'].nunique()} produk", "bag", "sage")

    section("", eyebrow="")
    grid_insight(insight_penjualan())

    section("Tren dan kategori", "", eyebrow="")
    h = mt.harian(df)
    kat = mt.omzet_kategori(df)
    b = mt.bulanan_kelompok(df)
    h2, r_hari = mt.hari_rata(df)
    ada_jam = df["Jam"].notna().any()
    sel = mt.selisih_akhir_pekan(h2)
    rata_all = h2["Omzet"].mean()
    ins_hari = ins_omzet_hari(r_hari, rata_all, sel)
    l, r = st.columns([2, 1], gap="medium")
    with l:
        plot(ch.tren_omzet(h), ins_tren_harian(h))
    with r:
        plot(ch.donut_kategori(kat), ins_kontribusi_kategori(kat))

    section("Perbandingan", "", eyebrow="")
    l, r = st.columns([2, 1], gap="medium")
    with l:
        plot(ch.omzet_bulanan(b), ins_omzet_bulanan(b))
    with r:
        plot(ch.unit_kategori(kat), ins_unit_kategori(kat))

    section("Pembayaran dan pesanan", "", eyebrow="")
    bayar = mt.komposisi(df, "Metode_Pembayaran")
    tipe = mt.komposisi(df, "Tipe_Pesanan")
    l, r = st.columns(2, gap="medium")
    with l:
        plot(ch.komposisi_bar(bayar, "Metode_Pembayaran", "Distribusi Omzet menurut Metode Pembayaran"), ins_metode_bayar(bayar))
    with r:
        plot(ch.komposisi_bar(tipe, "Tipe_Pesanan", "Omzet menurut Tipe Pesanan"), ins_tipe_pesanan(tipe))

    section("Pola waktu", "", eyebrow="")
    # Rata-rata Omzet per Hari selalu di Pola waktu; peta jam ikut tampil bila data jam tersedia.
    if ada_jam:
        peta = mt.heatmap_hari_jam(df)
        l, r = st.columns(2, gap="medium")
        with l:
            plot(ch.omzet_hari(r_hari, rata_all), ins_hari)
        with r:
            plot(ch.heatmap(peta), ins_heatmap(peta))
    else:
        plot(ch.omzet_hari(r_hari, rata_all), ins_hari)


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

    c = st.columns([1.4, 1, 1, 1], gap="medium")
    with c[0]:
        kpi_card("Produk Terlaris", a["Nama_Produk"], f"{mt.angka(a['Unit'])} terjual ({mt.persen(a['Unit'] / total_unit * 100)} porsi)", "trophy", "caramel", True, True)
    with c[1]:
        kpi_card("Omzet Tertinggi", b["Nama_Produk"], f"{mt.rp(b['Omzet'])} ({mt.persen(b['Kontribusi'], 2)} omzet)", "banknote", "brown", teks=True)
    with c[2]:
        kpi_card("Penjualan Terendah", z["Nama_Produk"], f"{mt.angka(z['Unit'])} terjual" if z["Unit"] else "Tidak terjual", "down", "amber", teks=True)
    with c[3]:
        kpi_card("Top 5 Produk", mt.persen(by_omzet["Kontribusi"].head(5).sum()), "Dari total omzet", "pie", "sage")

    section("Peringkat produk", "", eyebrow="")
    n = pilih_n("Jumlah produk", len(p), 8, 15, "n_prod")
    l, r = st.columns(2, gap="medium")
    with l:
        plot(ch.bar_produk(by_unit.head(n), "Unit", f"{n} Produk Terlaris (jumlah terjual)"), ins_produk_terlaris(by_unit, n, total_unit))
    with r:
        plot(ch.bar_produk(by_omzet.head(n), "Omzet", f"{n} Produk dengan Omzet Tertinggi"), ins_produk_omzet(by_omzet, by_unit, n))

    section("Kontribusi omzet", "", eyebrow="")
    tinggi_grafik = max(480, 22 * len(terjual) + 130)
    l, r = st.columns(2, gap="medium")
    with l:
        plot(ch.treemap_kontribusi(p, tinggi_grafik), ins_peta_kontribusi(p))
    with r:
        plot(ch.bar_kontribusi(p, tinggi_grafik), ins_kontribusi_produk(p))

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
        metrik_label = c3.radio("Ukuran", ["Jumlah Terjual", "Total Omzet"], horizontal=True, key="t_metrik")
        metrik = "Unit" if metrik_label == "Jumlah Terjual" else "Omzet"

    if not pilih:
        st.info("Pilih minimal satu produk.")
    else:
        w = mt.tren_produk(df, pilih, gran, metrik)
        plot(ch.tren_produk_chart(w, metrik, gran), ins_tren_produk(w, pilih, gran, metrik))

    section("Performa kategori", "", eyebrow="")
    k = mt.kinerja_kategori(p)
    l, r = st.columns(2, gap="medium")
    with l:
        plot(ch.kategori_gabungan(k), ins_kategori_gabungan(k))
    with r:
        plot(ch.sebaran_kategori(p, k["Kategori"].tolist()), ins_sebaran_kategori(p))
    tbl(
        k[["Kategori", "Jumlah_Produk", "Unit", "Omzet", "Kontribusi", "Omzet_per_Produk", "Unit_per_Produk"]].round(2),
        rupiah=["Omzet", "Omzet per Produk"],
        column_config={"Kontribusi": st.column_config.ProgressColumn("Kontribusi (%)", format="%.1f%%", min_value=0, max_value=100)},
    )

    section("Permintaan harian menu", "", eyebrow="")
    hari_n = (df["Tanggal"].max() - df["Tanggal"].min()).days + 1
    if hari_n < 2:
        st.info("Pilih rentang minimal 2 hari untuk melihat naik-turun permintaan harian.")
    else:
        s = mt.statistik_menu(df)
        n3 = pilih_n("Jumlah menu", len(s), 10, 15, "n_minta")
        top_n = s.head(n3)["Nama_Produk"].tolist()
        l, r = st.columns(2, gap="medium")
        with l:
            plot(ch.top_prioritas(s, n3), ins_permintaan_top(s, n3))
        with r:
            plot(ch.scatter_menu(s, top_n), ins_permintaan_fluktuasi(s, hari_n))
        tbl(s[["Nama_Produk", "Kategori", "Rata2_Unit", "StdDev_Unit", "Maks_Unit", "Hari_Tanpa_Jual_%", "CV"]].round(2))

    section("Penjualan terendah", "", eyebrow="")
    n2 = pilih_n("Jumlah produk", len(p), 5, 10, "n_rendah")
    rendah = by_rendah.head(n2)
    hari = (d1 - d0).days + 1
    plot(
        ch.bar_produk(rendah, "Unit", f"{n2} Produk dengan Penjualan Terendah (jumlah terjual)", max(300, 62 * n2 + 130)),
        ins_penjualan_terendah(rendah, total_unit, hari, n_nol),
    )

    section("Tabel peringkat", "", eyebrow="")
    with card():
        c1, c2 = st.columns([2, 1.4])
        q = c1.text_input("Cari produk", placeholder="Nama produk", key="rk_q")
        urut = c2.selectbox("Urutkan", ["Total omzet", "Jumlah terjual"], key="rk_urut")
    t = (by_omzet if urut == "Total omzet" else by_unit).copy()
    t.insert(0, "Peringkat", range(1, len(t) + 1))
    if q:
        t = t[t["Nama_Produk"].str.contains(q, case=False, na=False)]
    t = t[["Peringkat", "Nama_Produk", "Kategori", "Unit", "Omzet", "Kontribusi"]].rename(
        columns={"Nama_Produk": "Nama Produk", "Unit": "Jumlah Terjual", "Omzet": "Total Omzet", "Kontribusi": "Kontribusi Omzet (%)"}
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
        tabel_hidup(
            t.round(2),
            rupiah=["Total Omzet"],
            bar=["Kontribusi Omzet (%)"],
            pil=["Kategori"],
            peringkat="Peringkat",
            tinggi=560,
        )


def tabel(data, kolom_cari, opsi_urut, nama_file, key, column_config=None):
    with card():
        h1, h2 = st.columns([1.8, 1.4], vertical_alignment="center")
        with h1:
            st.markdown('<div class="ios-box-head">Riwayat Transaksi Penjualan</div>', unsafe_allow_html=True)
            st.markdown('<div class="ios-box-sub">Daftar transaksi tersimpan beserta rincian produk, pembayaran, dan pesanan</div>', unsafe_allow_html=True)
        with h2:
            q = st.text_input("Cari", placeholder="Cari menu, ID transaksi, atau metode...", label_visibility="collapsed", key=f"q_{key}")

        c1, c2, c3 = st.columns([1.6, 1.2, 1.2], vertical_alignment="center")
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
        c3.download_button(
            "Unduh CSV",
            tampil.to_csv(index=False).encode("utf-8"),
            file_name=nama_file,
            mime="text/csv",
            key=f"d_{key}",
            icon=":material/download:",
            width="stretch",
        )
        st.caption(f"{mt.angka(len(tampil))} baris tercatat")
        st.dataframe(rapi(tampil), hide_index=True, width="stretch", height=520, row_height=38, column_config=column_config)


def _filter_detail(data, mulai, akhir, pilihan, cari="", promo="Semua"):
    """Filter tampilan saja; tidak mengubah transaksi tersimpan."""
    tanggal = pd.to_datetime(data["Tanggal"], errors="coerce").dt.normalize()
    mask = tanggal.between(pd.Timestamp(mulai), pd.Timestamp(akhir))
    for kolom, nilai in pilihan.items():
        if nilai and kolom in data.columns:
            mask &= data[kolom].isin(nilai)
    if cari.strip():
        cocok = pd.Series(False, index=data.index)
        for kolom in ["ID_Transaksi", "Nama_Produk", "Kategori", "Metode_Pembayaran", "Tipe_Pesanan"]:
            if kolom in data.columns:
                cocok |= data[kolom].astype(str).str.contains(cari.strip(), case=False, regex=False, na=False)
        mask &= cocok
    if promo != "Semua" and "Is_Promo" in data.columns:
        status = data["Is_Promo"].astype(str).str.strip().str.lower().isin(["true", "1", "1.0", "ya", "yes"])
        mask &= status if promo == "Promo" else ~status
    return data.loc[mask].copy()


def _reset_detail():
    for key in list(st.session_state):
        if key.startswith("dd_"):
            del st.session_state[key]


def halaman_detail():
    sumber = df_all.copy()
    awal = pd.to_datetime(sumber["Tanggal"]).min().date()
    akhir = pd.to_datetime(sumber["Tanggal"]).max().date()
    st.markdown("""
    <style>
    .st-key-detail_data [data-testid="stVerticalBlockBorderWrapper"] {border-radius:18px;}
    .st-key-detail_data [data-testid="stMetricValue"] {font-size:1.7rem; font-weight:650;}
    .st-key-detail_data [data-testid="stDataFrame"] {border-radius:14px; overflow:hidden;}
    .detail-title {font-size:1.4rem;font-weight:650;color:var(--text,#2A1B14);margin-bottom:4px;}
    .detail-filters {display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;}
    .detail-filter {border-radius:20px;padding:5px 12px;background:#3B2416;color:#FFF8EE;font-size:.8rem;font-weight:600;box-shadow:0 2px 6px rgba(59,36,22,.25);}
    .detail-filter:first-child {background:#F6D9A8;color:#2A1B14;}
    </style>
    """, unsafe_allow_html=True)
    with st.container(key="detail_data"):
        st.markdown('<div class="detail-title">Detail Data</div>', unsafe_allow_html=True)
        with st.container(key="dd_bar"):
            a, b, c = st.columns([3.2, 1, 1], vertical_alignment="bottom", gap="small")
            cari = a.text_input("Cari transaksi atau menu", placeholder="ID transaksi, menu, kategori, pembayaran…", key="dd_cari")
            with b.popover("Filter analisis", icon=":material/tune:", width="stretch"):
                st.markdown('<div class="ios-box-head">Filter analisis</div>', unsafe_allow_html=True)
                rentang = st.date_input("Tanggal transaksi", value=(awal, akhir), min_value=awal, max_value=akhir, format="DD/MM/YYYY", key="dd_tanggal")
                c1, c2 = st.columns(2)
                kategori = c1.multiselect("Kategori", sorted(sumber["Kategori"].dropna().unique()), placeholder="Semua kategori", key="dd_kategori")
                opsi_produk = sorted(sumber.loc[sumber["Kategori"].isin(kategori) if kategori else pd.Series(True, index=sumber.index), "Nama_Produk"].dropna().unique())
                if "dd_produk" in st.session_state:
                    st.session_state["dd_produk"] = [p for p in st.session_state["dd_produk"] if p in opsi_produk]
                produk = c2.multiselect("Menu", opsi_produk, placeholder="Semua menu", key="dd_produk")
                c3, c4 = st.columns(2)
                bayar = c3.multiselect("Pembayaran", sorted(sumber["Metode_Pembayaran"].dropna().unique()), placeholder="Semua pembayaran", key="dd_bayar")
                tipe = c4.multiselect("Tipe pesanan", sorted(sumber["Tipe_Pesanan"].dropna().unique()), placeholder="Semua tipe", key="dd_tipe")
                promo = st.selectbox("Status promo", ["Semua", "Promo", "Nonpromo"], disabled="Is_Promo" not in sumber.columns, key="dd_promo")
            c.button("Reset filter", icon=":material/restart_alt:", on_click=_reset_detail, width="stretch", key="dd_reset")
        if len(rentang) != 2:
            st.info("Pilih tanggal akhir untuk menampilkan hasil.")
            return
        pilihan = {"Kategori": kategori, "Nama_Produk": produk, "Metode_Pembayaran": bayar, "Tipe_Pesanan": tipe}
        hasil = _filter_detail(sumber, rentang[0], rentang[1], pilihan, cari, promo)
        chips = [f"{tgl_id(pd.Timestamp(rentang[0]))} – {tgl_id(pd.Timestamp(rentang[1]))}"]
        for label, nilai in [("Kategori", kategori), ("Menu", produk), ("Bayar", bayar), ("Pesanan", tipe)]:
            if nilai:
                chips.append(f"{label}: {', '.join(map(str, nilai))}")
        if promo != "Semua":
            chips.append(promo)
        if cari.strip():
            chips.append(f"Cari: {cari.strip()}")
        st.markdown('<div class="detail-filters">' + ''.join(f'<span class="detail-filter">{html.escape(teks)}</span>' for teks in chips) + '</div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Baris hasil filter", mt.angka(len(hasil)))
        s2.metric("Transaksi unik", mt.angka(hasil["ID_Transaksi"].nunique()))
        s3.metric("Subtotal hasil filter", mt.rp(hasil["Subtotal_Rp"].sum()))
        s4.metric("Porsi hasil filter", mt.angka(hasil["Jumlah"].sum()))
        kol = [c for c in ["Tanggal", "Waktu", "ID_Transaksi", "Nama_Produk", "Kategori", "Varian", "Jumlah", "Harga_Satuan_Rp", "Subtotal_Rp", "Is_Promo", "Metode_Pembayaran", "Tipe_Pesanan", "Hari", "Slot_Waktu"] if c in sumber.columns]
        with st.container(border=True, key="kotak_dd_tabel"):
            c1, c2, c3 = st.columns([1.6, 1, 1], vertical_alignment="bottom")
            urutan = {"Terbaru": ("Tanggal", False), "Terlama": ("Tanggal", True), "Subtotal terbesar": ("Subtotal_Rp", False), "Porsi terbanyak": ("Jumlah", False), "Menu A–Z": ("Nama_Produk", True)}
            mode = c1.selectbox("Urutkan hasil", list(urutan), key="dd_urut")
            ukuran = c2.selectbox("Baris per halaman", [10, 25, 50, 100], index=1, key="dd_ukuran")
            sort_col, naik = urutan[mode]
            sort_cols = [sort_col]
            if sort_col == "Tanggal" and "Waktu" in hasil.columns:
                sort_cols.append("Waktu")
            hasil = hasil.sort_values(sort_cols, ascending=naik, kind="stable").reset_index(drop=True)
            ekspor = hasil[kol].copy()
            ekspor["Tanggal"] = pd.to_datetime(ekspor["Tanggal"]).dt.strftime("%Y-%m-%d")
            ringkas = [c for c in ["Tanggal", "ID_Transaksi", "Nama_Produk", "Jumlah", "Subtotal_Rp", "Metode_Pembayaran", "Tipe_Pesanan"] if c in kol]
            kolom = st.multiselect("Kolom tabel", kol, default=ringkas, format_func=lambda c: {"Nama_Produk": "Menu", "Subtotal_Rp": "Subtotal", "Jumlah": "Porsi", "ID_Transaksi": "ID Transaksi"}.get(c, c.replace("_", " ")), key="dd_kolom")
            if hasil.empty:
                st.info("0 baris cocok dengan filter. Ubah filter atau pilih Reset filter.")
                return
            if not kolom:
                st.info("Pilih minimal satu kolom tabel.")
                return
            signature = (tuple(chips), mode, ukuran, tuple(kolom), len(hasil), float(hasil["Subtotal_Rp"].sum()))
            if st.session_state.get("dd_signature") != signature:
                st.session_state["dd_halaman"] = 1
                st.session_state["dd_signature"] = signature
            jumlah_hal = max(1, math.ceil(len(hasil) / ukuran))
            st.session_state["dd_halaman"] = min(st.session_state.get("dd_halaman", 1), jumlah_hal)
            halaman = c3.number_input("Halaman", min_value=1, max_value=jumlah_hal, step=1, key="dd_halaman")
            start = (halaman - 1) * ukuran
            bagian = hasil.iloc[start:start + ukuran]
            u1, u2 = st.container(key="dd_aksi").columns([3.2, 1], vertical_alignment="center")
            u1.markdown(
                f'<div class="dd-info"><i>i</i><span><b>Baris {start + 1}–{start + len(bagian)}</b> dari {mt.angka(len(hasil))} · Halaman {halaman}/{jumlah_hal}. '
                f'Klik satu baris untuk rinciannya. CSV berisi semua <b>{mt.angka(len(hasil))} baris</b> hasil filter.</span></div>',
                unsafe_allow_html=True,
            )
            u2.download_button("Unduh CSV", ekspor.to_csv(index=False).encode("utf-8-sig"), file_name="penjualan_starbud.csv", mime="text/csv", icon=":material/download:", width="stretch", key="dd_unduh")
            konfigurasi = {
                "Tanggal": st.column_config.DatetimeColumn("Tanggal", format="DD MMM YYYY"),
                "ID_Transaksi": st.column_config.TextColumn("ID Transaksi"),
                "Nama_Produk": st.column_config.TextColumn("Menu", width="medium"),
                "Jumlah": st.column_config.NumberColumn("Porsi", format="%d"),
                "Harga_Satuan_Rp": st.column_config.TextColumn("Harga Satuan"),
                "Subtotal_Rp": st.column_config.TextColumn("Subtotal"),
                "Is_Promo": st.column_config.TextColumn("Promo"),
                "Metode_Pembayaran": st.column_config.TextColumn("Pembayaran"),
                "Tipe_Pesanan": st.column_config.TextColumn("Tipe Pesanan"),
            }
            tampilan = bagian[kolom].copy()
            if "Is_Promo" in tampilan:
                tampilan["Is_Promo"] = tampilan["Is_Promo"].astype(str).str.lower().isin(["true", "1", "1.0", "ya", "yes"]).map({True: "Promo", False: "Nonpromo"})
            # Kunci berubah ketika hasil/halaman berubah: pilihan lama tidak menunjuk baris baru.
            import hashlib
            token = hashlib.sha256(repr((signature, halaman, tuple(bagian.astype(str).itertuples(index=False, name=None)))).encode()).hexdigest()[:16]
            for kol_rp in ["Harga_Satuan_Rp", "Subtotal_Rp"]:
                if kol_rp in tampilan.columns:
                    tampilan[kol_rp] = tampilan[kol_rp].map(mt.rp)
            def _zebra(baris_df):
                gelap = int(baris_df.name) % 2 == 1
                return ["background-color: #FCF8F2" if gelap else "background-color: #FFFFFF"] * len(baris_df)
            tampilan = tampilan.reset_index(drop=True)
            gaya = tampilan.style.apply(_zebra, axis=1)
            for kol_kuat, warna in [("Subtotal_Rp", "#A85A1F"), ("Nama_Produk", "#2A1B14")]:
                if kol_kuat in tampilan.columns:
                    gaya = gaya.set_properties(subset=[kol_kuat], **{"color": warna, "font-weight": "600"})
            tampilan = gaya
            event = st.dataframe(tampilan, hide_index=True, width="stretch", height=min(560, 50 + 42 * len(bagian)), row_height=42, column_config=konfigurasi, on_select="rerun", selection_mode="single-row", key=f"detail_rows_{token}")
            if event.selection.rows:
                baris = bagian.iloc[event.selection.rows[0]]
                with st.container(border=True, key="kotak_dd_rincian"):
                    st.markdown("#### Rincian baris terpilih")
                    st.write(f"**{baris['Nama_Produk']}** · ID {baris['ID_Transaksi']}")
                    nama_kol = {"Nama_Produk": "Menu", "ID_Transaksi": "ID Transaksi", "Jumlah": "Porsi", "Harga_Satuan_Rp": "Harga Satuan", "Subtotal_Rp": "Subtotal", "Is_Promo": "Promo", "Metode_Pembayaran": "Pembayaran", "Tipe_Pesanan": "Tipe Pesanan", "Slot_Waktu": "Slot Waktu"}

                    def _isi(c):
                        v = baris[c]
                        if pd.isna(v) or str(v).strip() in ("", "nan", "NaT", "None"):
                            return "Tidak ada"
                        if c == "Tanggal":
                            return tgl_id(pd.Timestamp(v))
                        if c in ("Harga_Satuan_Rp", "Subtotal_Rp"):
                            return mt.rp(v)
                        if c == "Jumlah":
                            return mt.angka(v)
                        if c == "Is_Promo":
                            return "Promo" if str(v).lower() in ("true", "1", "1.0", "ya", "yes") else "Nonpromo"
                        return str(v)

                    kartu_rincian([(nama_kol.get(c, c.replace("_", " ")), _isi(c)) for c in kol], sorot=("Subtotal", "Porsi", "Harga Satuan"))

FILTER_KEYS = ["f_rentang", "f_tahun", "f_bulan", "f_kat", "f_prod", "f_bayar", "f_tipe"]
FILTER_PREFIXES = ("penjualan", "produk")


def reset_filter(prefix=None):
    prefixes = (prefix,) if prefix else FILTER_PREFIXES
    for nama in prefixes:
        for key in FILTER_KEYS:
            st.session_state.pop(f"{nama}_{key}", None)


def _bersihkan(key, opsi):
    if key in st.session_state:
        st.session_state[key] = [v for v in st.session_state[key] if v in opsi]


def filter_analisis(prefix):
    """Filter terpisah agar widget kedua tab tidak berbagi identitas."""
    if f"{prefix}_exp_filter" not in st.session_state:
        st.session_state[f"{prefix}_exp_filter"] = True

    with st.expander(
        "Filter analisis",
        icon=":material/tune:",
        key=f"{prefix}_exp_filter",
    ):
        a1, a2, a3, a4 = st.columns([1.55, 1, 1.15, 1.7], gap="medium")
        rentang = a1.date_input(
            "Rentang tanggal",
            value=(tmin, tmax),
            min_value=tmin,
            max_value=tmax,
            key=f"{prefix}_f_rentang",
            format="DD/MM/YYYY",
        )
        tahun_opsi = sorted(df_all["Tahun"].unique().tolist())
        f_tahun = a2.multiselect("Tahun", tahun_opsi, placeholder="Semua tahun", key=f"{prefix}_f_tahun")
        sumber_bulan = df_all[df_all["Tahun"].isin(f_tahun)] if f_tahun else df_all
        bulan_opsi = [NAMA_BULAN[i] for i in sorted(sumber_bulan["Bulan_Ke"].unique())]
        _bersihkan(f"{prefix}_f_bulan", bulan_opsi)
        f_bulan = a3.multiselect("Bulan", bulan_opsi, placeholder="Semua bulan", key=f"{prefix}_f_bulan")
        kat_opsi = sorted(df_all["Kategori"].unique())
        f_kat = a4.multiselect("Kategori", kat_opsi, default=kat_opsi, key=f"{prefix}_f_kat")

        b1, b2, b3, b4 = st.columns([2, 1.55, 1.3, 0.9], gap="medium", vertical_alignment="bottom")
        prod_opsi = sorted(df_all.loc[df_all["Kategori"].isin(f_kat), "Nama_Produk"].unique())
        _bersihkan(f"{prefix}_f_prod", prod_opsi)
        f_prod = b1.multiselect("Produk", prod_opsi, placeholder="Semua produk", key=f"{prefix}_f_prod")
        bayar_opsi = sorted(df_all["Metode_Pembayaran"].unique())
        f_bayar = b2.multiselect("Pembayaran", bayar_opsi, default=bayar_opsi, key=f"{prefix}_f_bayar")
        tipe_opsi = sorted(df_all["Tipe_Pesanan"].unique())
        f_tipe = b3.multiselect("Tipe pesanan", tipe_opsi, default=tipe_opsi, key=f"{prefix}_f_tipe")
        b4.button("Atur ulang", on_click=reset_filter, args=(prefix,), icon=":material/restart_alt:", width="stretch", key=f"{prefix}_b_reset")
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

    return df, d0, d1, f_kat, f_prod


def render_dashboard_tabs():
    # All content is sent once. Switching tabs stays in the browser (no callback).
    global df, d0, d1, f_kat, f_prod, tmin, tmax
    ada_data = not df_all.empty
    if ada_data:
        tmin = df_all["Tanggal"].min().date()
        tmax = df_all["Tanggal"].max().date()
        versi_data = (tmin, tmax, len(df_all), round(float(df_all["Subtotal_Rp"].sum()), 2))
        if st.session_state.get("_versi_data") != versi_data:
            reset_filter()
            st.session_state["_versi_data"] = versi_data

    default = st.session_state.get("_tab_default", "Overview")
    if default not in NAMA_HAL:
        default = "Overview"
    # A stable container scopes only the main navigation, not the upload subtabs.
    with st.container(key="main_tabs"):
        tabs = st.tabs(NAMA_HAL, default=default)
        for nama, tab in zip(NAMA_HAL, tabs):
            with tab:
                if nama == "Unggah Data":
                    halaman_unggah()
                    continue
                if not ada_data:
                    st.info("Belum ada data. Buka tab Unggah Data untuk mengunggah CSV.")
                    continue
                if nama in ("Overview", "Detail Data"):
                    df = df_all
                    d0, d1 = pd.Timestamp(tmin), pd.Timestamp(tmax)
                    f_kat = sorted(df_all["Kategori"].unique())
                    f_prod = []
                else:
                    prefix = "penjualan" if nama == "Penjualan" else "produk"
                    df, d0, d1, f_kat, f_prod = filter_analisis(prefix)
                if nama == "Detail Data" or butuh_data(df, "penjualan"):
                    {
                        "Overview": halaman_overview,
                        "Penjualan": halaman_penjualan,
                        "Produk": halaman_produk,
                        "Detail Data": halaman_detail,
                    }[nama]()


df_all = get_data()
render_dashboard_tabs()

# Dokumentasi layanan terpisah dari analisis dan prediksi.
with st.expander("Manajemen Layanan TI", expanded=False):
    tampilkan_manajemen_layanan()
