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
    return {"data": rows, "meta": {"peringatan": [], "model_info": "Proyeksi Pola Historis Harian"}}, df_out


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
# KOMPONEN KHUSUS HALAMAN OVERVIEW (MODERN iOS COFFEE DASHBOARD)
# ==============================================================================
_IOS_OVERVIEW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp:has(.ios-ov-scope) {
  background: #F7F4EF !important;
  color: #30251F !important;
}
.stApp:has(.ios-ov-scope) .ios-ov-scope,
.stApp:has(.ios-ov-scope) .ios-ov-scope * {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif !important;
}
.stApp:has(.ios-ov-scope) [class*="st-key-ov_card_"] {
  background: #FFFEFC !important;
  border: 1px solid #EBE4DA !important;
  border-radius: 18px !important;
  padding: 20px 22px !important;
  box-shadow: 0 2px 10px rgba(48, 37, 31, 0.03), 0 1px 2px rgba(48, 37, 31, 0.02) !important;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
}
.stApp:has(.ios-ov-scope) [class*="st-key-ov_card_"]:hover {
  box-shadow: 0 10px 24px rgba(74, 48, 37, 0.06), 0 2px 6px rgba(48, 37, 31, 0.03) !important;
  border-color: #E2D5C5 !important;
}

.ios-ov-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 6px 2px 18px;
  margin-bottom: 6px;
  border-bottom: 1px solid #EBE4DA;
}
.ios-ov-title {
  font-size: 1.78rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.025em;
  line-height: 1.2;
  margin: 0;
}
.ios-ov-subtitle {
  font-size: 0.92rem;
  font-weight: 400;
  color: #8C8178;
  margin-top: 4px;
}
.ios-ov-pills {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.ios-ov-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 14px;
  border-radius: 999px;
  background: #FFFEFC;
  border: 1px solid #E8D8C5;
  color: #4A3025;
  font-size: 0.81rem;
  font-weight: 600;
  box-shadow: 0 1px 3px rgba(48, 37, 31, 0.03);
}
.ios-ov-pill.soft {
  background: #EFE7DC;
  border-color: transparent;
  color: #795548;
  font-weight: 500;
}

.ios-kpi {
  background: #FFFEFC;
  border: 1px solid #EBE4DA;
  border-radius: 18px;
  padding: 18px 20px;
  height: 100%;
  min-height: 144px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-shadow: 0 2px 10px rgba(48, 37, 31, 0.03);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.ios-kpi:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px rgba(74, 48, 37, 0.06);
  border-color: #E2D5C5;
}
.ios-kpi-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.ios-kpi-label {
  font-size: 0.8rem;
  font-weight: 600;
  color: #8C8178;
  letter-spacing: -0.005em;
}
.ios-kpi-ico {
  width: 34px;
  height: 34px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  background: #F4ECE1;
  color: #4A3025;
  flex: none;
}
.ios-kpi-ico.accent {
  background: #F5EAE0;
  color: #B98555;
}
.ios-kpi-val {
  font-size: 1.62rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.025em;
  line-height: 1.2;
  margin: 12px 0 6px;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}
.ios-kpi-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 0.78rem;
  color: #8C8178;
}
.ios-delta {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 600;
}
.ios-delta.up {
  background: #E8F3EC;
  color: #2E6F49;
}
.ios-delta.down {
  background: #FBEAE8;
  color: #A8443A;
}
.ios-delta.neutral {
  background: #F2ECE4;
  color: #795548;
}

.ios-sec-head {
  margin: 26px 0 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 8px;
}
.ios-sec-title {
  font-size: 1.12rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.015em;
  margin: 0;
}
.ios-sec-sub {
  font-size: 0.84rem;
  color: #8C8178;
  margin-top: 2px;
}

.ios-card-title {
  font-size: 0.96rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.01em;
  margin: 0;
}
.ios-card-sub {
  font-size: 0.8rem;
  color: #8C8178;
  margin: 2px 0 12px;
}

.ios-summary-list {
  display: flex;
  flex-direction: column;
}
.ios-summary-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 4px;
  border-bottom: 1px solid #F1ECE4;
}
.ios-summary-row:last-child {
  border-bottom: none;
  padding-bottom: 2px;
}
.ios-summary-row:first-child {
  padding-top: 4px;
}
.ios-summary-key {
  font-size: 0.84rem;
  color: #8C8178;
  font-weight: 500;
}
.ios-summary-val {
  font-size: 0.9rem;
  color: #30251F;
  font-weight: 600;
  text-align: right;
  font-variant-numeric: tabular-nums;
}
.ios-summary-sub {
  font-size: 0.76rem;
  color: #8C8178;
  font-weight: 400;
  display: block;
}

.ios-hl-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}
.ios-hl-box {
  background: #F9F6F1;
  border: 1px solid #EBE3D7;
  border-radius: 14px;
  padding: 13px 15px;
}
.ios-hl-tag {
  display: inline-block;
  font-size: 0.71rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #795548;
  background: #E8D8C5;
  padding: 2px 8px;
  border-radius: 999px;
  margin-bottom: 6px;
}
.ios-hl-name {
  font-size: 0.96rem;
  font-weight: 700;
  color: #30251F;
  line-height: 1.3;
}
.ios-hl-meta {
  font-size: 0.8rem;
  color: #8C8178;
  margin-top: 3px;
}

.ios-tbl-wrap {
  width: 100%;
  overflow-x: auto;
}
table.ios-tbl {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.84rem;
}
table.ios-tbl th {
  text-align: left;
  font-size: 0.73rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #8C8178;
  padding: 10px 10px;
  border-bottom: 1px solid #EBE4DA;
  background: #FAF7F2;
}
table.ios-tbl th.num,
table.ios-tbl td.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}
table.ios-tbl td {
  padding: 11px 10px;
  color: #30251F;
  border-bottom: 1px solid #F3EEE7;
  vertical-align: middle;
}
table.ios-tbl tr:last-child td {
  border-bottom: none;
}
table.ios-tbl tr.is-top td {
  background: #FCF9F4;
}
.ios-rank-badge {
  display: inline-grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border-radius: 7px;
  font-size: 0.75rem;
  font-weight: 700;
  background: #EFE7DC;
  color: #4A3025;
}
.ios-rank-badge.gold {
  background: #4A3025;
  color: #FFFEFC;
}
.ios-prod-tag {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 7px;
  border-radius: 999px;
  font-size: 0.69rem;
  font-weight: 600;
  background: #E8D8C5;
  color: #4A3025;
}
.ios-prog-cell {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}
.ios-prog-track {
  width: 68px;
  height: 6px;
  border-radius: 999px;
  background: #EFE8DE;
  overflow: hidden;
  flex: none;
}
.ios-prog-fill {
  height: 100%;
  border-radius: 999px;
  background: #B98555;
}

.ios-insight-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}
.ios-insight-card {
  background: #FFFEFC;
  border: 1px solid #EBE4DA;
  border-radius: 18px;
  padding: 18px 20px;
  box-shadow: 0 2px 10px rgba(48, 37, 31, 0.03);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ios-insight-head {
  display: flex;
  align-items: center;
  gap: 9px;
}
.ios-insight-ico {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: #F4ECE1;
  color: #4A3025;
  flex: none;
}
.ios-insight-label {
  font-size: 0.76rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #795548;
}
.ios-insight-title {
  font-size: 0.96rem;
  font-weight: 700;
  color: #30251F;
  line-height: 1.35;
}
.ios-insight-body {
  font-size: 0.84rem;
  color: #6B6058;
  line-height: 1.55;
}
.ios-insight-rec {
  margin-top: auto;
  padding-top: 9px;
  border-top: 1px solid #F2ECE3;
  font-size: 0.79rem;
  color: #4A3025;
  font-weight: 500;
}

@media (max-width: 900px) {
  .ios-insight-grid {
    grid-template-columns: 1fr;
  }
  .ios-hl-grid {
    grid-template-columns: 1fr;
  }
}
</style>
"""

_OV_SVG = {
    "wallet": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>',
    "receipt": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"/><path d="M12 17.5v-11"/></svg>',
    "cup": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><line x1="6" x2="6" y1="2" y2="4"/><line x1="10" x2="10" y1="2" y2="4"/><line x1="14" x2="14" y1="2" y2="4"/></svg>',
    "tag": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2H2v10l9.29 9.29c.94.94 2.48.94 3.42 0l6.58-6.58c.94-.94.94-2.48 0-3.42L12 2Z"/><path d="M7 7h.01"/></svg>',
    "calendar": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>',
    "spark": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg>',
    "trend": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    "award": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg>',
}


def _ov_card():
    global _card_n
    _card_n += 1
    return st.container(key=f"ov_card_{_card_n}")


def _ov_kpi(label: str, value: str, icon_name: str, foot_text: str, delta_pct: float | None = None, accent: bool = False):
    if delta_pct is None:
        badge_html = '<span class="ios-delta neutral">Periode berjalan</span>'
    elif delta_pct > 0.1:
        badge_html = f'<span class="ios-delta up">+{delta_pct:.1f}%</span>'
    elif delta_pct < -0.1:
        badge_html = f'<span class="ios-delta down">{delta_pct:.1f}%</span>'
    else:
        badge_html = '<span class="ios-delta neutral">0.0%</span>'

    st.markdown(
        f'<div class="ios-kpi">'
        f'<div class="ios-kpi-top">'
        f'<span class="ios-kpi-label">{html.escape(label)}</span>'
        f'<span class="ios-kpi-ico{" accent" if accent else ""}">{_OV_SVG[icon_name]}</span>'
        f'</div>'
        f'<div class="ios-kpi-val">{value}</div>'
        f'<div class="ios-kpi-bottom"><span>{html.escape(foot_text)}</span>{badge_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _ov_sec(title: str, subtitle: str = "", right_pill: str | None = None):
    pill = f'<span class="ios-ov-pill soft">{html.escape(right_pill)}</span>' if right_pill else ""
    sub = f'<div class="ios-sec-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f'<div class="ios-sec-head">'
        f'<div><div class="ios-sec-title">{html.escape(title)}</div>{sub}</div>'
        f'{pill}'
        f'</div>',
        unsafe_allow_html=True,
    )


def _chart_tren_ios(df_harian: pd.DataFrame) -> go.Figure:
    avg_val = float(df_harian["Omzet"].mean()) if not df_harian.empty else 0.0
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df_harian["Tanggal"],
            y=df_harian["Omzet"],
            mode="lines+markers",
            name="Pendapatan Harian",
            line=dict(color="#4A3025", width=2.6, shape="spline", smoothing=0.5),
            marker=dict(size=5.5, color="#4A3025", line=dict(color="#FFFEFC", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(232, 216, 197, 0.38)",
            hovertemplate="<b>%{x|%d %b %Y}</b><br>Pendapatan: Rp %{y:,.0f}<extra></extra>",
        )
    )
    if avg_val > 0:
        fig.add_hline(
            y=avg_val,
            line_dash="dot",
            line_color="#B98555",
            line_width=1.6,
            annotation_text=f"Rata-rata {mt.rp_singkat(avg_val)}",
            annotation_position="top left",
            annotation_font=dict(size=11, color="#795548", family="Inter, sans-serif"),
        )
    fig.update_layout(
        height=295,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=4, r=8, t=14, b=4),
        font=dict(family="Inter, sans-serif", color="#30251F", size=11.5),
        showlegend=False,
        separators=",.",
        hoverlabel=dict(bgcolor="#30251F", font=dict(color="#FFFEFC", size=12, family="Inter, sans-serif")),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#EBE4DA",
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


def _chart_prediksi_ios(df_hist: pd.DataFrame, df_pred: pd.DataFrame, tampil_interval: bool) -> go.Figure:
    hist_tail = df_hist.sort_values("Tanggal").tail(14).copy()
    pred_df = df_pred.copy()
    pred_df["tanggal_dt"] = pd.to_datetime(pred_df["tanggal"])

    fig = go.Figure()

    # Garis Data Aktual
    if not hist_tail.empty:
        fig.add_trace(
            go.Scatter(
                x=hist_tail["Tanggal"],
                y=hist_tail["Omzet"],
                mode="lines+markers",
                name="Data Aktual (14 Hari Terakhir)",
                line=dict(color="#4A3025", width=2.6),
                marker=dict(size=5.5, color="#4A3025", line=dict(color="#FFFEFC", width=1.4)),
                hovertemplate="<b>Aktual · %{x|%d %b %Y}</b><br>Omzet: Rp %{y:,.0f}<extra></extra>",
            )
        )

    # Rentang Min-Maks Prediksi
    if tampil_interval and {"omzet_bawah", "omzet_atas"}.issubset(pred_df.columns):
        fig.add_trace(
            go.Scatter(
                x=pred_df["tanggal_dt"],
                y=pred_df["omzet_atas"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=pred_df["tanggal_dt"],
                y=pred_df["omzet_bawah"],
                mode="lines",
                name="Rentang Estimasi Min–Maks",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(185, 133, 85, 0.18)",
                hovertemplate="<b>Batas Bawah · %{x|%d %b %Y}</b><br>Rp %{y:,.0f}<extra></extra>",
            )
        )

    # Garis Sambungan + Proyeksi Prediksi
    if not hist_tail.empty and not pred_df.empty:
        x_pred = [hist_tail["Tanggal"].iloc[-1]] + pred_df["tanggal_dt"].tolist()
        y_pred = [float(hist_tail["Omzet"].iloc[-1])] + pred_df["omzet_prediksi"].astype(float).tolist()
    else:
        x_pred = pred_df["tanggal_dt"].tolist()
        y_pred = pred_df["omzet_prediksi"].astype(float).tolist()

    fig.add_trace(
        go.Scatter(
            x=x_pred,
            y=y_pred,
            mode="lines+markers",
            name="Proyeksi Prediksi",
            line=dict(color="#B98555", width=2.6, dash="dash"),
            marker=dict(size=6.5, color="#B98555", symbol="circle", line=dict(color="#FFFEFC", width=1.5)),
            hovertemplate="<b>Prediksi · %{x|%d %b %Y}</b><br>Estimasi: Rp %{y:,.0f}<extra></extra>",
        )
    )

    fig.update_layout(
        height=310,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=4, r=8, t=42, b=4),
        font=dict(family="Inter, sans-serif", color="#30251F", size=11.5),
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
        linecolor="#EBE4DA",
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
    st.markdown('<div class="ios-ov-scope"></div>', unsafe_allow_html=True)

    tgl_max = df_all["Tanggal"].max()
    tgl_min_30 = max(df_all["Tanggal"].min(), tgl_max - pd.Timedelta(days=29))
    df_ov = df_all[df_all["Tanggal"].between(tgl_min_30, tgl_max)].copy()
    if df_ov.empty:
        df_ov = df_all.copy()

    # Periode 30 hari sebelumnya untuk menghitung delta perubahan jika tersedia
    prev_end = tgl_min_30 - pd.Timedelta(days=1)
    prev_start = prev_end - pd.Timedelta(days=29)
    df_prev = df_all[df_all["Tanggal"].between(prev_start, prev_end)].copy()
    ada_pembanding = len(df_prev) >= 5

    k = mt.kpi_penjualan(df_ov)
    avg_nilai_trx = (k["omzet"] / k["transaksi"]) if k["transaksi"] > 0 else 0.0

    d_omzet = d_trx = d_unit = d_aov = None
    if ada_pembanding:
        kp = mt.kpi_penjualan(df_prev)
        prev_aov = (kp["omzet"] / kp["transaksi"]) if kp["transaksi"] > 0 else 0.0
        if kp["omzet"] > 0:
            d_omzet = ((k["omzet"] - kp["omzet"]) / kp["omzet"]) * 100.0
        if kp["transaksi"] > 0:
            d_trx = ((k["transaksi"] - kp["transaksi"]) / kp["transaksi"]) * 100.0
        if kp["unit"] > 0:
            d_unit = ((k["unit"] - kp["unit"]) / kp["unit"]) * 100.0
        if prev_aov > 0:
            d_aov = ((avg_nilai_trx - prev_aov) / prev_aov) * 100.0

    # --------------------------------------------------------------------------
    # A. HEADER
    # --------------------------------------------------------------------------
    st.markdown(
        f'<div class="ios-ov-header">'
        f'<div>'
        f'<h1 class="ios-ov-title">Overview</h1>'
        f'<div class="ios-ov-subtitle">Ringkasan performa Starbud Coffee</div>'
        f'</div>'
        f'<div class="ios-ov-pills">'
        f'<span class="ios-ov-pill soft">Periode analisis 30 hari terakhir</span>'
        f'<span class="ios-ov-pill">{_OV_SVG["calendar"]} {tgl_id(tgl_min_30)} – {tgl_id(tgl_max)}</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------------------------
    # B. KPI CARDS
    # --------------------------------------------------------------------------
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        _ov_kpi(
            label="Total Pendapatan",
            value=mt.rp(k["omzet"]),
            icon_name="wallet",
            foot_text=f"{k['hari']} hari operasional",
            delta_pct=d_omzet,
            accent=False,
        )
    with c2:
        _ov_kpi(
            label="Total Transaksi",
            value=mt.angka(k["transaksi"]),
            icon_name="receipt",
            foot_text=f"{mt.angka(k['transaksi'] / max(k['hari'], 1), 1)} transaksi / hari",
            delta_pct=d_trx,
            accent=True,
        )
    with c3:
        _ov_kpi(
            label="Total Produk Terjual",
            value=f"{mt.angka(k['unit'])} porsi",
            icon_name="cup",
            foot_text=f"{mt.angka(k['item_per_trx'], 2)} item / transaksi",
            delta_pct=d_unit,
            accent=False,
        )
    with c4:
        _ov_kpi(
            label="Rata-rata Nilai Transaksi",
            value=mt.rp(avg_nilai_trx),
            icon_name="tag",
            foot_text="Rata-rata per struk",
            delta_pct=d_aov,
            accent=True,
        )

    # --------------------------------------------------------------------------
    # C. RINGKASAN PENJUALAN
    # --------------------------------------------------------------------------
    _ov_sec("Ringkasan Penjualan", "Ikhtisar performa operasional dan pergerakan pendapatan harian")

    h = mt.harian(df_ov)
    puncak_h = h.loc[h["Omzet"].idxmax()] if not h.empty else None
    bayar = mt.komposisi(df_ov, "Metode_Pembayaran")
    tipe = mt.komposisi(df_ov, "Tipe_Pesanan")
    top_bayar = bayar.iloc[0] if not bayar.empty else None
    top_tipe = tipe.iloc[0] if not tipe.empty else None

    s_kiri, s_kanan = st.columns([1, 1.45], gap="medium")
    with s_kiri:
        with _ov_card():
            st.markdown('<div class="ios-card-title">Sorotan Penjualan</div>', unsafe_allow_html=True)
            st.markdown('<div class="ios-card-sub">Indikator utama transaksi dan kanal pembayaran</div>', unsafe_allow_html=True)

            hari_tertinggi_val = mt.rp(puncak_h["Omzet"]) if puncak_h is not None else "-"
            hari_tertinggi_sub = tgl_id(puncak_h["Tanggal"]) if puncak_h is not None else "-"
            bayar_val = html.escape(str(top_bayar["Metode_Pembayaran"])) if top_bayar is not None else "-"
            bayar_sub = f"{mt.persen(top_bayar['Persen'], 1)} dari omzet ({mt.angka(top_bayar['Transaksi'])} trx)" if top_bayar is not None else "-"
            tipe_val = html.escape(str(top_tipe["Tipe_Pesanan"])) if top_tipe is not None else "-"
            tipe_sub = f"{mt.persen(top_tipe['Persen'], 1)} dari omzet ({mt.angka(top_tipe['Transaksi'])} trx)" if top_tipe is not None else "-"

            st.markdown(
                f'<div class="ios-summary-list">'
                f'<div class="ios-summary-row">'
                f'<span class="ios-summary-key">Rata-rata Pendapatan Harian</span>'
                f'<span class="ios-summary-val">{mt.rp(k["avg_hari"])}<span class="ios-summary-sub">per hari aktif</span></span>'
                f'</div>'
                f'<div class="ios-summary-row">'
                f'<span class="ios-summary-key">Hari Pendapatan Tertinggi</span>'
                f'<span class="ios-summary-val">{hari_tertinggi_val}<span class="ios-summary-sub">{hari_tertinggi_sub}</span></span>'
                f'</div>'
                f'<div class="ios-summary-row">'
                f'<span class="ios-summary-key">Metode Pembayaran Dominan</span>'
                f'<span class="ios-summary-val">{bayar_val}<span class="ios-summary-sub">{bayar_sub}</span></span>'
                f'</div>'
                f'<div class="ios-summary-row">'
                f'<span class="ios-summary-key">Tipe Pesanan Dominan</span>'
                f'<span class="ios-summary-val">{tipe_val}<span class="ios-summary-sub">{tipe_sub}</span></span>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    with s_kanan:
        with _ov_card():
            st.markdown('<div class="ios-card-title">Tren Pendapatan Harian</div>', unsafe_allow_html=True)
            st.markdown('<div class="ios-card-sub">Fluktuasi omzet harian terhadap garis rata-rata periode</div>', unsafe_allow_html=True)
            st.plotly_chart(_chart_tren_ios(h), width="stretch", config=PLOT_CONFIG)

    # --------------------------------------------------------------------------
    # D. RINGKASAN PRODUK
    # --------------------------------------------------------------------------
    _ov_sec("Ringkasan Produk", "Menu dengan kontribusi penjualan tertinggi dan performa Top 5 produk")

    p = mt.ringkasan_produk(df_ov)
    by_unit = p.sort_values(["Unit", "Omzet"], ascending=False).reset_index(drop=True)
    by_omzet = p.sort_values(["Omzet", "Unit"], ascending=False).reset_index(drop=True)
    top_unit = by_unit.iloc[0] if not by_unit.empty else None
    top_omzet = by_omzet.iloc[0] if not by_omzet.empty else None
    total_unit_ov = max(int(p["Unit"].sum()), 1)

    with _ov_card():
        hl1 = ""
        if top_unit is not None:
            hl1 = (
                f'<div class="ios-hl-box">'
                f'<span class="ios-hl-tag">Produk Terlaris</span>'
                f'<div class="ios-hl-name">{html.escape(str(top_unit["Nama_Produk"]))}</div>'
                f'<div class="ios-hl-meta">{mt.angka(top_unit["Unit"])} porsi terjual · {mt.persen(top_unit["Unit"] / total_unit_ov * 100, 1)} dari total porsi</div>'
                f'</div>'
            )
        hl2 = ""
        if top_omzet is not None:
            hl2 = (
                f'<div class="ios-hl-box">'
                f'<span class="ios-hl-tag">Pendapatan Terbesar</span>'
                f'<div class="ios-hl-name">{html.escape(str(top_omzet["Nama_Produk"]))}</div>'
                f'<div class="ios-hl-meta">{mt.rp(top_omzet["Omzet"])} · Kontribusi {mt.persen(top_omzet["Kontribusi"], 1)} ke total omzet</div>'
                f'</div>'
            )
        st.markdown(f'<div class="ios-hl-grid">{hl1}{hl2}</div>', unsafe_allow_html=True)

        top5 = by_omzet.head(5).copy()
        max_kontrib = max(float(top5["Kontribusi"].max()), 1.0) if not top5.empty else 100.0
        nama_top_unit = str(top_unit["Nama_Produk"]) if top_unit is not None else ""
        nama_top_omzet = str(top_omzet["Nama_Produk"]) if top_omzet is not None else ""

        rows_html = []
        for idx, row in enumerate(top5.itertuples(), start=1):
            nm = str(row.Nama_Produk)
            tags = []
            if nm == nama_top_omzet:
                tags.append('<span class="ios-prod-tag">Omzet #1</span>')
            if nm == nama_top_unit:
                tags.append('<span class="ios-prod-tag">Terlaris</span>')
            bar_w = min(100.0, (float(row.Kontribusi) / max_kontrib) * 100.0)
            rows_html.append(
                f'<tr class="{"is-top" if idx == 1 else ""}">'
                f'<td><span class="ios-rank-badge{" gold" if idx == 1 else ""}">{idx}</span></td>'
                f'<td><b>{html.escape(nm)}</b>{"".join(tags)}</td>'
                f'<td style="color:#8C8178">{html.escape(str(row.Kategori))}</td>'
                f'<td class="num">{mt.angka(row.Unit)} porsi</td>'
                f'<td class="num"><b>{mt.rp(row.Omzet)}</b></td>'
                f'<td class="num">'
                f'<div class="ios-prog-cell">'
                f'<div class="ios-prog-track"><div class="ios-prog-fill" style="width:{bar_w:.1f}%"></div></div>'
                f'<span>{mt.persen(row.Kontribusi, 1)}</span>'
                f'</div>'
                f'</td>'
                f'</tr>'
            )

        st.markdown(
            f'<div class="ios-tbl-wrap">'
            f'<table class="ios-tbl">'
            f'<thead><tr>'
            f'<th style="width:44px">#</th>'
            f'<th>Nama Produk</th>'
            f'<th>Kategori</th>'
            f'<th class="num">Terjual</th>'
            f'<th class="num">Pendapatan</th>'
            f'<th class="num">Kontribusi</th>'
            f'</tr></thead>'
            f'<tbody>{"".join(rows_html)}</tbody>'
            f'</table>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # --------------------------------------------------------------------------
    # E. MODEL PREDIKSI
    # --------------------------------------------------------------------------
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
    info_model_teks = (
        f"Model {meta.get('nama_model', 'Forecasting Starbud')} · Basis data s.d. {tgl_akhir_data}"
        if (meta and not pakai_fallback)
        else f"Model Pola Historis Harian · Basis data s.d. {tgl_akhir_data}"
    )

    _ov_sec("Model Prediksi", "Simulasi proyeksi pendapatan, volume transaksi, dan kebutuhan operasional", right_pill=info_model_teks)

    with _ov_card():
        c1, c2, c3, c4 = st.columns([1.35, 1.55, 1.25, 1.15], gap="medium", vertical_alignment="bottom")
        tgl_mulai = c1.date_input("Tanggal mulai prediksi", value=default_mulai, key="ov_tgl_mulai")
        jml_hari = c2.slider("Horizon prediksi (hari)", min_value=1, max_value=60, value=7, key="ov_jml_hari")
        ada_menu = True if pakai_fallback else (models.get("menu") is not None)
        pakai_menu = c3.checkbox("Hitung par stok per menu", value=ada_menu, disabled=not ada_menu, key="ov_pakai_menu")
        tampil_interval = c4.checkbox("Rentang min–maks", value=True, key="ov_interval")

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

    tgl_pred_awal = tgl_id(pd.Timestamp(df_p["tanggal"].iloc[0]))
    tgl_pred_akhir = tgl_id(pd.Timestamp(df_p["tanggal"].iloc[-1]))
    rentang_pred_label = f"{tgl_pred_awal} – {tgl_pred_akhir}"
    hari_ramai = int((df_p["kategori_keramaian"] == "Ramai").sum())

    pk1, pk2, pk3 = st.columns(3, gap="medium")
    with pk1:
        _ov_kpi(
            label="Proyeksi Pendapatan",
            value=mt.rp(df_p["omzet_prediksi"].sum()),
            icon_name="wallet",
            foot_text=f"Rata-rata {mt.rp(df_p['omzet_prediksi'].mean())} / hari",
            delta_pct=None,
            accent=False,
        )
    with pk2:
        _ov_kpi(
            label="Proyeksi Transaksi",
            value=f"{mt.angka(df_p['transaksi_prediksi'].sum())} struk",
            icon_name="receipt",
            foot_text=f"{hari_ramai} dari {len(df_p)} hari tergolong ramai",
            delta_pct=None,
            accent=True,
        )
    with pk3:
        _ov_kpi(
            label="Proyeksi Porsi Terjual",
            value=f"{mt.angka(df_p['unit_prediksi'].sum())} porsi",
            icon_name="cup",
            foot_text=f"Periode {rentang_pred_label}",
            delta_pct=None,
            accent=False,
        )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    with _ov_card():
        st.markdown('<div class="ios-card-title">Aktual vs Proyeksi Pendapatan</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="ios-card-sub">Perbandingan 14 hari aktual terakhir (garis solid) dengan proyeksi {len(df_p)} hari ke depan ({rentang_pred_label})</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(_chart_prediksi_ios(mt.harian(df_all), df_p, tampil_interval), width="stretch", config=PLOT_CONFIG)

    if pakai_menu:
        daftar_tgl = [r["tanggal"] for r in hasil["data"]]
        with _ov_card():
            m_top1, m_top2 = st.columns([1.4, 1.4], vertical_alignment="bottom")
            with m_top1:
                st.markdown('<div class="ios-card-title">Rekomendasi Par Stok Harian per Menu</div>', unsafe_allow_html=True)
                st.markdown('<div class="ios-card-sub">Estimasi porsi keluar dan target persiapan stok per tanggal</div>', unsafe_allow_html=True)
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

    # --------------------------------------------------------------------------
    # F. BUSINESS INSIGHTS (DINAMIS DARI DATA)
    # --------------------------------------------------------------------------
    _ov_sec("Business Insights", "Rekomendasi strategis berdasarkan pola transaksi dan proyeksi berjalan")

    h2, r_hari = mt.hari_rata(df_ov)
    sel_wk = mt.selisih_akhir_pekan(h2)
    hari_teramai = str(r_hari.idxmax()) if not r_hari.empty else "-"
    avg_hari_teramai = float(r_hari.max()) if not r_hari.empty else 0.0

    # Insight 1: Konsentrasi Produk
    top3_share = float(by_omzet["Kontribusi"].head(3).sum()) if not by_omzet.empty else 0.0
    menu_utama = str(top_omzet["Nama_Produk"]) if top_omzet is not None else "-"
    ins1_title = f"{menu_utama} memimpin kontribusi pendapatan"
    ins1_body = (
        f"Tiga menu teratas menyumbang {mt.persen(top3_share, 1)} dari total pendapatan 30 hari terakhir, "
        f"dengan {menu_utama} berkontribusi {mt.persen(top_omzet['Kontribusi'], 1) if top_omzet is not None else '0%'}."
    )
    ins1_rec = f"Rekomendasi: Jaga ketersediaan bahan baku utama {menu_utama} dan tawarkan paket bundling dengan menu pendamping."

    # Insight 2: Pola Hari & Kanal Transaksi
    if sel_wk:
        arah_wk = "lebih tinggi" if sel_wk["persen"] >= 0 else "lebih rendah"
        ins2_title = f"Puncak trafik terjadi pada hari {hari_teramai}"
        ins2_body = (
            f"Rata-rata pendapatan pada hari {hari_teramai} mencapai {mt.rp(avg_hari_teramai)}. "
            f"Secara keseluruhan, pendapatan akhir pekan {arah_wk} {mt.persen(abs(sel_wk['persen']), 1)} dibanding hari kerja."
        )
    else:
        ins2_title = f"Aktivitas tertinggi tercatat pada hari {hari_teramai}"
        ins2_body = f"Rata-rata pendapatan harian terbaik berada di hari {hari_teramai} sebesar {mt.rp(avg_hari_teramai)} per hari."
    kanal_info = (
        f"Metode {top_bayar['Metode_Pembayaran']} ({mt.persen(top_bayar['Persen'], 1)}) menjadi pilihan bayar utama."
        if top_bayar is not None
        else "Optimalkan kesiapan kasir pada jam sibuk."
    )
    ins2_rec = f"Rekomendasi: Sesuaikan jadwal barista di hari {hari_teramai}. {kanal_info}"

    # Insight 3: Kesiapan Proyeksi & Operasional
    avg_pred_harian = float(df_p["omzet_prediksi"].mean())
    selisih_proj = ((avg_pred_harian - k["avg_hari"]) / k["avg_hari"] * 100.0) if k["avg_hari"] > 0 else 0.0
    arah_proj = "naik" if selisih_proj >= 0 else "turun"
    ins3_title = f"Proyeksi {len(df_p)} hari ke depan {arah_proj} {mt.persen(abs(selisih_proj), 1)}"
    ins3_body = (
        f"Estimasi rata-rata pendapatan harian sebesar {mt.rp(avg_pred_harian)} dibanding rata-rata aktual {mt.rp(k['avg_hari'])}, "
        f"dengan total kebutuhan sekitar {mt.angka(df_p['unit_prediksi'].sum())} porsi."
    )
    ins3_rec = (
        f"Rekomendasi: Antisipasi {hari_ramai} hari ramai pada periode {rentang_pred_label} dengan menyiapkan stok sesuai tabel par harian."
        if hari_ramai > 0
        else f"Rekomendasi: Pertahankan efisiensi stok harian pada periode {rentang_pred_label} dengan promo ringan di jam sepi."
    )

    st.markdown(
        f'<div class="ios-insight-grid">'
        f'<div class="ios-insight-card">'
        f'<div class="ios-insight-head"><span class="ios-insight-ico">{_OV_SVG["award"]}</span><span class="ios-insight-label">Performa Menu</span></div>'
        f'<div class="ios-insight-title">{html.escape(ins1_title)}</div>'
        f'<div class="ios-insight-body">{html.escape(ins1_body)}</div>'
        f'<div class="ios-insight-rec">{html.escape(ins1_rec)}</div>'
        f'</div>'
        f'<div class="ios-insight-card">'
        f'<div class="ios-insight-head"><span class="ios-insight-ico">{_OV_SVG["trend"]}</span><span class="ios-insight-label">Pola Operasional</span></div>'
        f'<div class="ios-insight-title">{html.escape(ins2_title)}</div>'
        f'<div class="ios-insight-body">{html.escape(ins2_body)}</div>'
        f'<div class="ios-insight-rec">{html.escape(ins2_rec)}</div>'
        f'</div>'
        f'<div class="ios-insight-card">'
        f'<div class="ios-insight-head"><span class="ios-insight-ico">{_OV_SVG["spark"]}</span><span class="ios-insight-label">Proyeksi & Stok</span></div>'
        f'<div class="ios-insight-title">{html.escape(ins3_title)}</div>'
        f'<div class="ios-insight-body">{html.escape(ins3_body)}</div>'
        f'<div class="ios-insight-rec">{html.escape(ins3_rec)}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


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
