import base64
import html
import math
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
from data_loader import BASE, NAMA_BULAN, siapkan_penjualan
from theme import (
    PALETTE,
    apply_theme,
    chip,
    header_html,
    insight,
    insight_card,
    kpi_card,
    langkah,
    ov_kpi_card,
    section,
    style_fig,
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


ADMIN = akses.pastikan_admin()


@st.cache_resource
def ambil_artefak_prediksi(artefak_dir: str = "artefak_model_starbud"):
    return muat_artefak(artefak_dir)


def _path_artefak_prediksi(nama_folder: str = "artefak_model_starbud") -> str:
    lokal = BASE / nama_folder
    if lokal.exists():
        return str(lokal)
    induk = BASE.parent / nama_folder
    if induk.exists():
        return str(induk)
    return nama_folder


def _donut_komposisi(df_komp: pd.DataFrame, kolom_label: str, pusat_teks: str, tinggi: int = 235):
    warna_list = ["#4A3025", "#B98555", "#795548", "#8C6239", "#D8B894", "#634333"]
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
                font=dict(size=13, color="#30251F", family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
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

    q75 = float(harian_hist["Omzet"].quantile(0.75)) if len(harian_hist) >= 4 else avg_omzet * 1.1
    q30 = float(harian_hist["Omzet"].quantile(0.30)) if len(harian_hist) >= 4 else avg_omzet * 0.9

    rows = []
    for i in range(int(hari)):
        tgl = mulai_dt + pd.Timedelta(days=i)
        f_hari = dow_factor.get(int(tgl.dayofweek), 1.0)
        omzet_p = max(0.0, avg_omzet * f_hari)
        trx_p = max(1, int(round(avg_trx * f_hari)))
        unit_p = max(1, int(round(avg_unit * f_hari)))
        margin = max(std_omzet * 0.75, omzet_p * 0.1)
        if omzet_p >= q75:
            status_ramai = "Ramai"
        elif omzet_p <= q30:
            status_ramai = "Sepi"
        else:
            status_ramai = "Normal"

        daftar_menu = []
        if sertakan_menu and not porsi_menu.empty:
            for m_row in porsi_menu.itertuples():
                est_unit = max(1, int(round(unit_p * float(m_row.rasio))))
                par_stok = int(math.ceil(est_unit * 1.15))
                daftar_menu.append(
                    {
                        "Nama_Produk": m_row.Nama_Produk,
                        "Kategori": m_row.Kategori,
                        "Estimasi_Terjual": est_unit,
                        "Rekomendasi_Par_Stok": par_stok,
                    }
                )

        rows.append(
            {
                "tanggal": tgl.strftime("%Y-%m-%d"),
                "omzet_bawah": round(max(0.0, omzet_p - margin), 0),
                "omzet_prediksi": round(omzet_p, 0),
                "omzet_atas": round(omzet_p + margin, 0),
                "transaksi_prediksi": trx_p,
                "unit_prediksi": unit_p,
                "kategori_keramaian": status_ramai,
                "menu": daftar_menu,
            }
        )

    df_out = pd.DataFrame([{k: v for k, v in r.items() if k != "menu"} for r in rows])
    return {"data": rows, "meta": {"peringatan": []}}, df_out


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
            st.dataframe(
                pd.DataFrame({"Jenis perbaikan": list(lap.perbaikan), "Jumlah baris": list(lap.perbaikan.values())}),
                hide_index=True,
                width="stretch",
            )
    if lap.alasan_tolak:
        with st.expander("Baris ditolak", expanded=True):
            st.dataframe(
                pd.DataFrame({"Alasan": list(lap.alasan_tolak), "Jumlah baris": list(lap.alasan_tolak.values())}),
                hide_index=True,
                width="stretch",
            )
            if len(lap.ditolak):
                st.caption(f"Contoh baris ditolak (maks. {cleaning.MAKS_BARIS_DITOLAK_TAMPIL})")
                st.dataframe(
                    lap.ditolak.head(cleaning.MAKS_BARIS_DITOLAK_TAMPIL),
                    hide_index=True,
                    width="stretch",
                    height=260,
                )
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
            st.dataframe(prev["bersih"].head(20), hide_index=True, width="stretch")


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
            st.session_state["hal"] = "Penjualan"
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
            st.dataframe(raw.head(8), hide_index=True, width="stretch")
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
            st.dataframe(db.riwayat_upload(db.get_engine()), hide_index=True, width="stretch")


def card():
    global _card_n
    _card_n += 1
    return st.container(key=f"card_{_card_n}")


def plot(fig):
    with card():
        st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def rapi(d):
    return d.rename(columns=lambda c: str(c).replace("_", " "))


def tbl(data, rupiah=(), **kw):
    d = rapi(data)
    obj = d.style.format(precision=2).format(mt.rp, subset=list(rupiah)) if rupiah else d
    with card():
        st.dataframe(obj, hide_index=True, width="stretch", **kw)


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


def _label_periode(ts, gran):
    if gran == "Harian":
        return tgl_id(ts)
    if gran == "Mingguan":
        return f"minggu {tgl_id(ts)}"
    return f"{NAMA_BULAN[ts.month]} {ts.year}"


# ==============================================================================
# UI/UX KHUSUS HALAMAN OVERVIEW (MODERN iOS COFFEE THEME)
# ==============================================================================
_IOS_OVERVIEW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.ios-ov, .ios-ov * {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif !important;
}
.ios-ov-banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-radius: 18px;
  padding: 16px 22px;
  margin-bottom: 14px;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.04), 0 1px 3px rgba(48, 37, 31, 0.02);
}
.ios-ov-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #B98555;
  background: #F7F0E6;
  padding: 4px 10px;
  border-radius: 999px;
}
.ios-ov-caption {
  font-size: 0.92rem;
  font-weight: 600;
  color: #30251F;
  margin-top: 6px;
}
.ios-ov-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #F7F4EF;
  border: 1px solid #E8D8C5;
  color: #4A3025;
  padding: 7px 14px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
}

.ios-ov [class*="st-key-card_"] {
  background: #FFFEFC !important;
  border: 1px solid #EBE3D7 !important;
  border-radius: 18px !important;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.04), 0 1px 3px rgba(48, 37, 31, 0.02) !important;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
}
.ios-ov [class*="st-key-card_"]:hover {
  box-shadow: 0 10px 26px rgba(74, 48, 37, 0.07), 0 2px 6px rgba(48, 37, 31, 0.03) !important;
  border-color: #DFCEBA !important;
}

.ios-ov .ov-kpi {
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-radius: 18px;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.04), 0 1px 3px rgba(48, 37, 31, 0.02);
}
.ios-ov .ov-kpi:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 26px rgba(74, 48, 37, 0.07), 0 2px 6px rgba(48, 37, 31, 0.03);
  border-color: #DFCEBA;
}
.ios-ov .ov-kpi::before {
  background: #B98555;
}
.ios-ov .ov-kpi-title {
  color: #795548;
}
.ios-ov .ov-kpi-val {
  color: #30251F;
}
.ios-ov .ov-kpi-sub {
  color: #8C8178;
}
.ios-ov .ov-kpi-foot {
  border-top-color: #F2ECE3;
  color: #8C8178;
}
.ios-ov .ov-kpi-foot b {
  color: #4A3025;
}
.ios-ov .ov-mini-box {
  background: #F7F4EF;
  border: 1px solid #EBE3D7;
  border-radius: 14px;
  transition: border-color 0.18s ease, background 0.18s ease;
}
.ios-ov .ov-mini-box:hover {
  background: #FBF8F4;
  border-color: #DFCEBA;
}
.ios-ov .ov-mini-top {
  color: #30251F;
}
.ios-ov .ov-mini-pct {
  color: #4A3025;
  background: #E8D8C5;
}
.ios-ov .ov-mini-val {
  color: #30251F;
}
.ios-ov .ov-mini-sub {
  color: #8C8178;
}

.ios-ov .sec-eye {
  color: #B98555;
}
.ios-ov .sec-eye::before {
  background: #B98555;
}
.ios-ov .sec-title {
  color: #30251F;
}
.ios-ov .sec-sub {
  color: #8C8178;
}
.ios-ov .sec-pill {
  background: #E8D8C5;
  color: #4A3025;
}

.ios-ov-box-head {
  font-size: 0.96rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.01em;
  line-height: 1.3;
}
.ios-ov-box-sub {
  font-size: 0.8rem;
  color: #8C8178;
  margin-top: 2px;
  line-height: 1.4;
}
.ios-ov-peak {
  background: #F7F4EF;
  border: 1px solid #EBE3D7;
  border-radius: 12px;
  padding: 7px 12px;
  font-size: 0.76rem;
  color: #30251F;
}
.ios-ov-peak span {
  color: #8C8178;
}
.ios-ov-peak b.caramel {
  color: #795548;
}
.ios-ov-mini-lbl {
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #795548;
  text-align: center;
  margin-bottom: 2px;
}

.ios-ov [data-testid="stDataFrame"] {
  border-radius: 14px;
  overflow: hidden;
}
.ios-ov [data-testid="stDataFrame"] th {
  background: #F7F4EF !important;
  color: #795548 !important;
  border-bottom: 1px solid #EBE3D7 !important;
}
.ios-ov [data-testid="stDataFrame"] td {
  color: #30251F !important;
  border-bottom: 1px solid #F3EEE7 !important;
}
.ios-ov [data-testid="stDataFrame"] tbody tr:hover td {
  background: #FAF6F0 !important;
}
</style>
"""


def _chart_tren_ios(df_harian: pd.DataFrame) -> go.Figure:
    fig = ch.tren_omzet(df_harian)
    avg_val = float(df_harian["Omzet"].mean()) if not df_harian.empty else 0.0
    fig.update_traces(
        line=dict(color="#4A3025", width=2.5),
        marker=dict(color="#4A3025", size=5.5, line=dict(color="#FFFEFC", width=1.4)),
        fillcolor="rgba(232, 216, 197, 0.35)",
        selector=dict(type="scatter"),
    )
    fig.update_layout(
        title_text="",
        height=340,
        margin=dict(t=36, b=8, l=8, r=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color="#30251F", size=12),
    )
    fig.for_each_annotation(
        lambda a: a.update(
            text=f"Rata-rata {mt.rp_singkat(avg_val)}" if "Rata" in (a.text or "") else a.text,
            font=dict(color="#795548", size=11, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
        )
    )
    fig.update_xaxes(gridcolor="#F1ECE4", linecolor="#EBE3D7", tickfont=dict(color="#8C8178", size=11))
    fig.update_yaxes(gridcolor="#F1ECE4", tickfont=dict(color="#8C8178", size=11))
    return fig


def _chart_produk_ios(df_rank: pd.DataFrame, kol_rank: str) -> go.Figure:
    fig = ch.bar_produk(df_rank, kol_rank, "")
    fig.update_traces(marker=dict(color="#B98555", line=dict(color="#4A3025", width=0.5)))
    fig.update_layout(
        title_text="",
        height=340,
        margin=dict(t=16, b=8, l=8, r=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color="#30251F", size=12),
    )
    fig.update_xaxes(gridcolor="#F1ECE4", linecolor="#EBE3D7", tickfont=dict(color="#8C8178", size=11))
    fig.update_yaxes(gridcolor="#F1ECE4", tickfont=dict(color="#30251F", size=11))
    return fig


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
                line=dict(color="#D8B894", width=1.5, dash="dot"),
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
                fillcolor="rgba(232, 216, 197, 0.28)",
                hovertemplate="<b>Batas Bawah · %{x|%d %b %Y}</b><br>Rp %{y:,.0f}<extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=grafik_df["tanggal_dt"],
            y=grafik_df["omzet_prediksi"],
            mode="lines+markers",
            name="Proyeksi Omzet",
            line=dict(color="#4A3025", width=2.6),
            marker=dict(size=6, color="#B98555", line=dict(color="#4A3025", width=1.4)),
            hovertemplate="<b>Proyeksi Omzet · %{x|%d %b %Y}</b><br>Rp %{y:,.0f}<extra></extra>",
        )
    )

    fig.update_layout(
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=6, r=8, t=38, b=6),
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color="#30251F", size=11.5),
        separators=",.",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11, color="#795548"),
        ),
        hoverlabel=dict(bgcolor="#30251F", font=dict(color="#FFFEFC", size=12, family="Inter, sans-serif")),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#EBE3D7",
        tickfont=dict(size=11, color="#8C8178"),
        tickformat="%d %b",
    )
    fig.update_yaxes(
        gridcolor="#F1ECE4",
        zeroline=False,
        tickfont=dict(size=11, color="#8C8178"),
        tickprefix="Rp ",
    )
    return fig


def halaman_overview():
    st.markdown(_IOS_OVERVIEW_CSS, unsafe_allow_html=True)
    with st.container():
        st.markdown('<div class="ios-ov">', unsafe_allow_html=True)

        tgl_max = df_all["Tanggal"].max()
        tgl_min_30 = max(df_all["Tanggal"].min(), tgl_max - pd.Timedelta(days=29))
        df_ov = df_all[df_all["Tanggal"].between(tgl_min_30, tgl_max)].copy()
        if df_ov.empty:
            df_ov = df_all.copy()

        st.markdown(
            f'<div class="ios-ov-banner">'
            f'<div>'
            f'<span class="ios-ov-eyebrow">Starbud Coffee · Overview</span>'
            f'<div class="ios-ov-caption">Kondisi 30 hari terakhir</div>'
            f'</div>'
            f'<span class="ios-ov-pill">{tgl_id(tgl_min_30)} – {tgl_id(tgl_max)}</span>'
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
                sub_html=f'<span style="color:#4A3025;font-weight:700">{k["hari"]} hari aktif</span> tercatat',
                foot_kiri="Rata-rata harian",
                foot_kanan=f"{mt.rp(k['avg_hari'])} / hari",
                sisi="sales",
                tip="Total pendapatan kotor pada 30 hari terakhir.",
                pct=min(100.0, (k["hari"] / 30.0) * 100.0),
            )
        with c[1]:
            ov_kpi_card(
                judul="Transaksi & Terjual",
                nilai=f"{mt.angka(k['transaksi'])} <span style='font-size:.82rem;font-weight:600;color:#8C8178'>transaksi</span>",
                sub_html=f'<span style="color:#795548;font-weight:700">{mt.angka(k["unit"])} porsi terjual</span>',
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
                    sub_html=f'<span style="color:#B98555;font-weight:700">{mt.angka(top_unit["Unit"])} terjual</span> · {html.escape(str(top_unit["Kategori"]))}',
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
                    sub_html=f'<span style="color:#4A3025;font-weight:700">{mt.rp(top_omzet["Omzet"])}</span> pendapatan menu',
                    foot_kiri="Kontribusi ke omzet",
                    foot_kanan=f"{mt.persen(kontrib_top, 1)} total omzet",
                    sisi="sales",
                    tip="Menu penyumbang pendapatan Rupiah terbesar.",
                    kecil=True,
                    pct=kontrib_top * 3.0,
                )
            else:
                ov_kpi_card("Omzet Produk Terbesar", "-", "Tidak ada data", "Kontribusi", "-", sisi="sales", kecil=True, pct=0)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # B. Analisis Tren dan Produk
        h = mt.harian(df_ov)
        puncak_h = h.loc[h["Omzet"].idxmax()] if not h.empty else None
        b2_kiri, b2_kanan = st.columns([1.3, 1], gap="medium")
        with b2_kiri:
            with card():
                hdr_l, hdr_r = st.columns([1.35, 1])
                with hdr_l:
                    st.markdown('<div class="ios-ov-box-head">Tren Omzet Harian</div>', unsafe_allow_html=True)
                    st.markdown('<div class="ios-ov-box-sub">Pergerakan pendapatan harian dibandingkan rata-rata</div>', unsafe_allow_html=True)
                with hdr_r:
                    if puncak_h is not None:
                        st.markdown(
                            f'<div class="ios-ov-peak">'
                            f'<span>Puncak:</span> <b>{mt.rp_singkat(puncak_h["Omzet"])}</b> ({tgl_id(puncak_h["Tanggal"])})<br>'
                            f'<span>Rata-rata:</span> <b class="caramel">{mt.rp_singkat(h["Omzet"].mean())}</b>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                st.plotly_chart(_chart_tren_ios(h), width="stretch", config=PLOT_CONFIG)

        with b2_kanan:
            with card():
                hdr_l, hdr_r = st.columns([1.15, 1.2])
                with hdr_l:
                    st.markdown('<div class="ios-ov-box-head">Peringkat Produk Terlaris</div>', unsafe_allow_html=True)
                    st.markdown('<div class="ios-ov-box-sub">Perbandingan 6 menu teratas & kontribusinya</div>', unsafe_allow_html=True)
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
                st.plotly_chart(_chart_produk_ios(sumber_rank, kol_rank), width="stretch", config=PLOT_CONFIG)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # C. Komposisi Penjualan
        kat = mt.omzet_kategori(df_ov)
        bayar = mt.komposisi(df_ov, "Metode_Pembayaran")
        tipe = mt.komposisi(df_ov, "Tipe_Pesanan")
        menu = mt.omzet_menu(df_ov)

        b3_kiri, b3_kanan = st.columns(2, gap="medium")
        with b3_kiri:
            with card():
                st.markdown('<div class="ios-ov-box-head">Komposisi Metode Bayar & Tipe Pesanan</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-ov-box-sub">Sebaran pendapatan berdasarkan metode bayar dan tipe pesanan</div>', unsafe_allow_html=True)
                pie_col1, pie_col2 = st.columns(2, gap="small")
                with pie_col1:
                    st.markdown('<div class="ios-ov-mini-lbl">Metode Pembayaran</div>', unsafe_allow_html=True)
                    st.plotly_chart(
                        _donut_komposisi(bayar, "Metode_Pembayaran", mt.rp_singkat(bayar["Omzet"].sum()), tinggi=220),
                        width="stretch",
                        config=PLOT_CONFIG,
                    )
                with pie_col2:
                    st.markdown('<div class="ios-ov-mini-lbl">Tipe Pesanan</div>', unsafe_allow_html=True)
                    st.plotly_chart(
                        _donut_komposisi(tipe, "Tipe_Pesanan", mt.rp_singkat(tipe["Omzet"].sum()), tinggi=220),
                        width="stretch",
                        config=PLOT_CONFIG,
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
                st.markdown(f'<div class="ov-mini-grid">{"".join(tipe_boxes)}</div>', unsafe_allow_html=True)

        with b3_kanan:
            with card():
                st.markdown('<div class="ios-ov-box-head">Kontribusi Kategori & Ringkasan Menu Utama</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-ov-box-sub">Porsi omzet per kategori dan rincian 5 menu teratas</div>', unsafe_allow_html=True)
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
                st.dataframe(
                    top5.round(1).style.format(precision=1).format(mt.rp, subset=["Omzet"]),
                    hide_index=True,
                    width="stretch",
                    height=225,
                    column_config={
                        "Porsi (%)": st.column_config.ProgressColumn(
                            "Porsi (%)", format="%.1f%%", min_value=0, max_value=100
                        )
                    },
                )

        # D. Model Prediksi Penjualan & Operasional
        artefak_dir = _path_artefak_prediksi("artefak_model_starbud")
        pakai_fallback = False
        meta = None
        models = None
        try:
            meta, models = ambil_artefak_prediksi(artefak_dir)
        except Exception:
            pakai_fallback = True

        tgl_akhir_data = (
            str(meta["data_terakhir"])
            if (meta and meta.get("data_terakhir"))
            else df_all["Tanggal"].max().strftime("%Y-%m-%d")
        )
        default_mulai = (pd.Timestamp(tgl_akhir_data) + pd.Timedelta(days=1)).date()

        section(
            "Model Prediksi Penjualan & Operasional",
            f"Simulasi harian omzet, transaksi, porsi terjual, dan par stok · Basis data s.d. {tgl_akhir_data}",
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
            except Exception:
                pakai_fallback = True

        if pakai_fallback:
            hasil, df_p = _simulasi_prediksi_empiris(
                df_sumber=df_all,
                mulai_dt=pd.Timestamp(tgl_mulai),
                hari=int(jml_hari),
                sertakan_menu=pakai_menu,
            )

        for p_warn in hasil["meta"].get("peringatan", []):
            st.warning(p_warn)

        rentang_pred = f"{df_p['tanggal'].iloc[0]} s.d. {df_p['tanggal'].iloc[-1]}"
        hari_ramai = int((df_p["kategori_keramaian"] == "Ramai").sum())
        p1, p2, p3 = st.columns(3, gap="medium")
        with p1:
            ov_kpi_card(
                judul="Proyeksi Total Omzet",
                nilai=mt.rp(df_p["omzet_prediksi"].sum()),
                sub_html=f'Rata-rata <span style="color:#4A3025;font-weight:700">{mt.rp(df_p["omzet_prediksi"].mean())}</span> / hari',
                foot_kiri="Rentang prediksi",
                foot_kanan=rentang_pred,
                sisi="sales",
                tip="Akumulasi estimasi pendapatan kotor selama horizon hari yang dipilih.",
                pct=80.0,
            )
        with p2:
            ov_kpi_card(
                judul="Proyeksi Transaksi",
                nilai=f"{mt.angka(df_p['transaksi_prediksi'].sum())} <span style='font-size:.82rem;font-weight:600;color:#8C8178'>struk</span>",
                sub_html=f'Rata-rata <span style="color:#795548;font-weight:700">{mt.angka(df_p["transaksi_prediksi"].mean(), 1)}</span> transaksi / hari',
                foot_kiri="Status hari ramai",
                foot_kanan=f"{hari_ramai} dari {len(df_p)} hari",
                sisi="mix",
                tip="Perkiraan jumlah transaksi harian beserta frekuensi hari berstatus Ramai.",
                pct=(hari_ramai / max(len(df_p), 1)) * 100.0,
            )
        with p3:
            ov_kpi_card(
                judul="Proyeksi Kebutuhan Menu",
                nilai=f"{mt.angka(df_p['unit_prediksi'].sum())} <span style='font-size:.82rem;font-weight:600;color:#8C8178'>porsi</span>",
                sub_html=f'Rata-rata <span style="color:#B98555;font-weight:700">{mt.angka(df_p["unit_prediksi"].mean(), 1)}</span> porsi / hari',
                foot_kiri="Rekomendasi stok",
                foot_kanan="Aktif per menu" if pakai_menu else "Nonaktif",
                sisi="prod",
                tip="Total porsi menu yang diperkirakan keluar untuk persiapan operasional.",
                pct=75.0 if pakai_menu else 25.0,
            )

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        pr_kiri, pr_kanan = st.columns([1.2, 1], gap="medium")
        with pr_kiri:
            with card():
                st.markdown('<div class="ios-ov-box-head">Kurva Proyeksi Omzet Harian</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-ov-box-sub">Garis utama menunjukkan prediksi tengah beserta batas bawah & atas</div>', unsafe_allow_html=True)
                st.plotly_chart(_chart_prediksi_ios(df_p, tampil_interval), width="stretch", config=PLOT_CONFIG)

        with pr_kanan:
            with card():
                st.markdown('<div class="ios-ov-box-head">Rincian Proyeksi Harian</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-ov-box-sub">Estimasi omzet, transaksi, porsi terjual, dan tingkat keramaian per hari</div>', unsafe_allow_html=True)
                df_tampil_p = df_p.rename(
                    columns={
                        "tanggal": "Tanggal",
                        "omzet_bawah": "Omzet Min",
                        "omzet_prediksi": "Proyeksi Omzet",
                        "omzet_atas": "Omzet Maks",
                        "transaksi_prediksi": "Transaksi",
                        "unit_prediksi": "Porsi Terjual",
                        "kategori_keramaian": "Keramaian",
                    }
                )
                kol_rp = [c for c in ["Omzet Min", "Proyeksi Omzet", "Omzet Maks"] if c in df_tampil_p.columns]
                st.dataframe(
                    df_tampil_p.style.format(mt.rp, subset=kol_rp),
                    hide_index=True,
                    width="stretch",
                    height=300,
                )

        if pakai_menu:
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
            daftar_tgl = [r["tanggal"] for r in hasil["data"]]
            with card():
                m_top1, m_top2 = st.columns([1.4, 1.4], vertical_alignment="bottom")
                with m_top1:
                    st.markdown('<div class="ios-ov-box-head">Rekomendasi Par Stok Harian per Menu</div>', unsafe_allow_html=True)
                    st.markdown('<div class="ios-ov-box-sub">Pilih tanggal dan cari menu untuk melihat kebutuhan persiapan stok</div>', unsafe_allow_html=True)
                with m_top2:
                    f_col1, f_col2 = st.columns(2)
                    tgl_pilih = f_col1.selectbox("Pilih tanggal", daftar_tgl, key="ov_tgl_menu")
                    cari_menu = f_col2.text_input("Cari menu", placeholder="Ketik nama menu...", key="ov_cari_menu")

                item_tgl = next(r for r in hasil["data"] if r["tanggal"] == tgl_pilih)
                df_menu = pd.DataFrame(item_tgl.get("menu", []))
                if not df_menu.empty:
                    df_menu = rapi(df_menu)
                    if cari_menu:
                        kol_nama = next(
                            (c for c in df_menu.columns if "nama" in c.lower() or "menu" in c.lower() or "produk" in c.lower()),
                            df_menu.columns[0],
                        )
                        df_menu = df_menu[df_menu[kol_nama].astype(str).str.contains(cari_menu, case=False, na=False)]
                    st.dataframe(df_menu, hide_index=True, width="stretch")

        st.markdown("</div>", unsafe_allow_html=True)


def halaman_penjualan():
    k = mt.kpi_penjualan(df)
    c = st.columns([1.35, 1, 1])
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
        kpi_card("Produk Terlaris", a["Nama_Produk"], f"{mt.angka(a['Unit'])} terjual ({mt.persen(a['Unit'] / total_unit * 100)} porsi)", "trophy", "caramel", True, True)
    with c[1]:
        kpi_card("Omzet Tertinggi", b["Nama_Produk"], f"{mt.rp(b['Omzet'])} ({mt.persen(b['Kontribusi'], 2)} omzet)", "banknote", "brown", teks=True)
    with c[2]:
        kpi_card("Penjualan Terendah", z["Nama_Produk"], f"{mt.angka(z['Unit'])} terjual" if z["Unit"] else "Tidak terjual", "down", "amber", teks=True)
    with c[3]:
        kpi_card("Top 5 Produk", mt.persen(by_omzet["Kontribusi"].head(5).sum()), "Dari total omzet", "pie", "sage")

    section("Peringkat produk", "", eyebrow="")
    n = pilih_n("Jumlah produk", len(p), 8, 15, "n_prod")
    l, r = st.columns(2)
    with l:
        plot(ch.bar_produk(by_unit.head(n), "Unit", f"{n} Produk Terlaris (jumlah terjual)"))
    with r:
        plot(ch.bar_produk(by_omzet.head(n), "Omzet", f"{n} Produk dengan Omzet Tertinggi"))
    kedua = len(set(by_unit.head(n)["Nama_Produk"]) & set(by_omzet.head(n)["Nama_Produk"]))
    teks = (
        f"Terlaris: <b>{a['Nama_Produk']}</b> ({mt.angka(a['Unit'])} terjual, {mt.persen(a['Unit'] / total_unit * 100, 2)}), "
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
        metrik_label = c3.radio("Ukuran", ["Jumlah Terjual", "Total Omzet"], horizontal=True, key="t_metrik")
        metrik = "Unit" if metrik_label == "Jumlah Terjual" else "Omzet"

    if not pilih:
        st.info("Pilih minimal satu produk.")
    else:
        w = mt.tren_produk(df, pilih, gran, metrik)
        plot(ch.tren_produk_chart(w, metrik, gran))
        sat = " porsi" if metrik == "Unit" else ""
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
            f"Rata rata permintaan tertinggi: <b>{t0['Nama_Produk']}</b> ({mt.angka(t0['Rata2_Unit'], 2)} porsi per hari, "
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
        plot(ch.bar_produk(rendah, "Unit", f"{n2} Produk dengan Penjualan Terendah (jumlah terjual)", max(300, 62 * n2 + 130)))
    with r:
        t0 = (
            f"<b>{z['Nama_Produk']}</b> ({z['Kategori']}) "
            + ("tidak terjual." if z["Unit"] == 0 else f"terendah: {mt.angka(z['Unit'])} terjual ({mt.angka(z['Unit'] / hari, 2)} per hari).")
        )
        insight(t0)
        insight(
            f"{n2} terbawah: <b>{mt.persen(rendah['Kontribusi'].sum(), 2)}</b> omzet dan "
            f"<b>{mt.persen(rendah['Unit'].sum() / total_unit * 100, 2)}</b> porsi, median {mt.angka(med)}."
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
        st.dataframe(
            t.round(2).style.format(precision=2).format(mt.rp, subset=["Total Omzet"]),
            hide_index=True,
            width="stretch",
            height=min(560, 44 + 38 * len(t)),
            row_height=38,
            column_config={
                "Jumlah Terjual": st.column_config.NumberColumn(format="%d"),
                "Kontribusi Omzet (%)": st.column_config.ProgressColumn(
                    format="%.2f%%", min_value=0, max_value=float(max(p["Kontribusi"].max(), 1))
                ),
            },
        )


def tabel(data, kolom_cari, opsi_urut, nama_file, key, column_config=None):
    with card():
        h1, h2 = st.columns([1.8, 1.4], vertical_alignment="center")
        with h1:
            st.markdown("**Riwayat Transaksi Penjualan**")
            st.caption("Daftar transaksi tersimpan beserta rincian produk, pembayaran, dan pesanan")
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

if HAL in ("Overview", "Detail Data"):
    d0, d1 = pd.Timestamp(tmin), pd.Timestamp(tmax)
    f_kat = sorted(df_all["Kategori"].unique())
    f_prod = []
    df = df_all
else:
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
