from __future__ import annotations

import numpy as np
import pandas as pd


def _cari_kolom(df: pd.DataFrame, kandidat: list[str], default: str | None = None) -> str | None:
    kol_map = {c.lower().strip(): c for c in df.columns}
    for k in kandidat:
        if k.lower() in kol_map:
            return kol_map[k.lower()]
    for k in kandidat:
        for c_low, c_asli in kol_map.items():
            if k.lower() in c_low:
                return c_asli
    return default


def _label_prioritas_singkat(skor: float) -> str:
    if skor >= 0.75:
        return "Sangat Prioritas"
    if skor >= 0.50:
        return "Prioritas"
    return "Cukup Disiapkan"


def siapkan_df_menu_spk(menu_data) -> pd.DataFrame:
    """Menormalkan struktur data menu harian menjadi DataFrame siap hitung SAW."""
    if menu_data is None:
        return pd.DataFrame()
    if isinstance(menu_data, pd.DataFrame):
        if menu_data.empty:
            return pd.DataFrame()
        raw = menu_data.copy()
    elif isinstance(menu_data, list) and len(menu_data) > 0:
        raw = pd.DataFrame(menu_data)
    else:
        return pd.DataFrame()
    kol_menu = _cari_kolom(raw, ["menu", "nama_menu", "item", "produk", "nama"])
    kol_unit = _cari_kolom(raw, ["prediksi_unit", "unit", "porsi", "terjual", "qty", "jumlah"])
    kol_par = _cari_kolom(raw, ["porsi_siap", "par_stok", "par", "stok", "rekomendasi_stok"])
    if not kol_menu:
        return pd.DataFrame()
    df = pd.DataFrame()
    df["menu"] = raw[kol_menu].astype(str)
    if kol_unit:
        df["prediksi_unit"] = pd.to_numeric(raw[kol_unit], errors="coerce").fillna(0.0)
    else:
        df["prediksi_unit"] = 1.0
    if kol_par:
        df["porsi_siap"] = pd.to_numeric(raw[kol_par], errors="coerce").fillna(0.0)
    else:
        df["porsi_siap"] = np.maximum(df["prediksi_unit"], 1.0)
    if (df["porsi_siap"] <= 0).all():
        df["porsi_siap"] = np.maximum(df["prediksi_unit"], 1.0)
    return df.reset_index(drop=True)


def hitung_saw_menu(df_menu: pd.DataFrame) -> pd.DataFrame:
    """
    Menghitung peringkat prioritas menu dengan metode Simple Additive Weighting (SAW).
    Bobot kriteria (total = 1.0):
    - Prediksi Unit/Porsi (C1): 0.50 (benefit)
    - Porsi Siap / Par Stok (C2): 0.30 (benefit)
    - Efisiensi Rasio Unit terhadap Par (C3): 0.20 (benefit)
    """
    if df_menu is None or df_menu.empty:
        return pd.DataFrame()
    df = df_menu.copy()
    df["efisiensi_par"] = np.where(
        df["porsi_siap"] > 0,
        df["prediksi_unit"] / np.maximum(df["porsi_siap"], 1.0),
        0.0,
    )
    bobot = {
        "prediksi_unit": 0.50,
        "porsi_siap": 0.30,
        "efisiensi_par": 0.20,
    }
    for kol, w in bobot.items():
        maks = float(df[kol].max())
        norm = (df[kol] / maks) if maks > 0 else 0.0
        df[f"norm_{kol}"] = np.round(norm, 4)
        df[f"terbobot_{kol}"] = np.round(norm * w, 4)
    df["skor_saw"] = (
        df["terbobot_prediksi_unit"]
        + df["terbobot_porsi_siap"]
        + df["terbobot_efisiensi_par"]
    ).round(4)
    df["peringkat"] = df["skor_saw"].rank(ascending=False, method="min").astype(int)
    df["prioritas"] = df["skor_saw"].apply(_label_prioritas_singkat)
    df["perkiraan_porsi"] = np.ceil(df["prediksi_unit"]).astype(int)
    df["saran_stok"] = np.ceil(df["porsi_siap"]).astype(int)
    return df.sort_values(["peringkat", "skor_saw"], ascending=[True, False]).reset_index(drop=True)


def evaluasi_fuzzy_stok(peluang_ramai: float, prediksi_unit: float, rata_unit: float) -> dict:
    """
    Logika Fuzzy (aturan linguistik Mamdani sederhana + defuzzifikasi rata-rata terbobot)
    untuk menentukan status rekomendasi stok operasional.
    """
    p_ramai = float(np.clip(peluang_ramai if peluang_ramai is not None else 0.5, 0.0, 1.0))
    rasio = (float(prediksi_unit) / float(rata_unit)) if (rata_unit and rata_unit > 0) else 1.0
    ramai_rendah = float(np.clip((0.45 - p_ramai) / 0.25, 0.0, 1.0))
    ramai_sedang = float(np.clip(1.0 - abs(p_ramai - 0.50) / 0.25, 0.0, 1.0))
    ramai_tinggi = float(np.clip((p_ramai - 0.55) / 0.25, 0.0, 1.0))
    permintaan_rendah = float(np.clip((0.95 - rasio) / 0.35, 0.0, 1.0))
    permintaan_tinggi = float(np.clip((rasio - 1.05) / 0.35, 0.0, 1.0))
    alpha_tambah = max(
        min(ramai_tinggi, permintaan_tinggi),
        min(ramai_tinggi, 1.0 - permintaan_rendah) * 0.75,
    )
    alpha_hemat = max(
        min(ramai_rendah, permintaan_rendah),
        min(1.0 - ramai_tinggi, permintaan_rendah) * 0.75,
    )
    alpha_normal = float(np.clip(1.0 - max(alpha_tambah, alpha_hemat), 0.0, 1.0))
    penyebut = alpha_hemat + alpha_normal + alpha_tambah
    skor_fuzzy = (
        (alpha_hemat * 20.0 + alpha_normal * 50.0 + alpha_tambah * 85.0) / penyebut
        if penyebut > 0
        else 50.0
    )
    if skor_fuzzy >= 65.0:
        saran_singkat = "Tambah Stok Lebih"
        penjelasan = "Hari ini cenderung ramai dan peminat menu teratas cukup tinggi. Sebaiknya siapkan stok lebih dan pastikan bahan baku aman."
    elif skor_fuzzy <= 35.0:
        saran_singkat = "Siapkan Secukupnya"
        penjelasan = "Potensi ramai cenderung santai dan permintaan relatif normal/rendah. Siapkan stok secukupnya agar tidak sisa menumpuk."
    else:
        saran_singkat = "Stok Seperti Biasa"
        penjelasan = "Kondisi penjualan diperkirakan normal seperti hari biasa. Ikuti takaran stok standar harian."
    return {
        "skor_fuzzy": round(float(skor_fuzzy), 1),
        "saran_singkat": saran_singkat,
        "penjelasan": penjelasan,
        "rasio_permintaan": round(float(rasio), 2),
        "keanggotaan": {
            "ramai_rendah": round(ramai_rendah, 2),
            "ramai_sedang": round(ramai_sedang, 2),
            "ramai_tinggi": round(ramai_tinggi, 2),
            "permintaan_rendah": round(permintaan_rendah, 2),
            "permintaan_tinggi": round(permintaan_tinggi, 2),
        },
    }


def tabel_keputusan_df() -> pd.DataFrame:
    """Panduan cepat ambil keputusan harian untuk pengelola warkop."""
    return pd.DataFrame(
        [
            {
                "Suasana Hari": "Cenderung Ramai",
                "Permintaan Menu": "Tinggi",
                "Saran Tindakan": "Siapkan stok penuh, pastikan kopi/susu/es & bahan utama aman, dan siaga antrean jam ramai.",
            },
            {
                "Suasana Hari": "Cenderung Ramai",
                "Permintaan Menu": "Normal",
                "Saran Tindakan": "Dahulukan stok menu yang paling sering dicari (peringkat atas) agar tidak cepat kehabisan.",
            },
            {
                "Suasana Hari": "Cenderung Santai",
                "Permintaan Menu": "Tinggi / Lumayan",
                "Saran Tindakan": "Siapkan stok terukur agar tidak mubazir, dan manfaatkan menu andalan atau promo ringan.",
            },
            {
                "Suasana Hari": "Cenderung Santai",
                "Permintaan Menu": "Rendah / Normal",
                "Saran Tindakan": "Pakai stok hemat/standar harian dan atur belanja bahan baku lebih efisien.",
            },
        ]
    )
