import numpy as np
import pandas as pd

NAMA_HARI = {0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis", 4: "Jumat", 5: "Sabtu", 6: "Minggu"}

# Fitur yang diuji pada evaluasi feature engineering
FITUR_DASAR = ["Hari_Ke", "Bulan_Ke", "Tanggal_Bulan"]
FITUR_KALENDER = ["Trend_Hari", "Is_Weekend", "Is_Jumat"] + [f"Hari_{i}" for i in range(7)]
FITUR_LAG = ["Lag7", "Lag14", "Rata_Hari_Sama_4Minggu"]

KOLOM_HARIAN_WAJIB = ["Tanggal", "Omzet", "Transaksi", "Unit"]
KOLOM_PENJUALAN_WAJIB = ["Tanggal", "Nama_Produk", "Jumlah"]

# Pembacaan dan validasi data
def baca_data_harian(path):
    df = pd.read_csv(path, parse_dates=["Tanggal"])
    kurang = [k for k in KOLOM_HARIAN_WAJIB if k not in df.columns]
    if kurang:
        raise ValueError(f"Kolom wajib tidak ada di {path}: {kurang}")
    df = df.sort_values("Tanggal").reset_index(drop=True)
    if df["Tanggal"].duplicated().any():
        raise ValueError("Ada tanggal ganda pada data harian.")
    kalender = pd.date_range(df["Tanggal"].min(), df["Tanggal"].max(), freq="D")
    if len(kalender) != len(df):
        raise ValueError(f"Ada {len(kalender) - len(df)} tanggal yang hilang pada data harian.")
    if df[["Omzet", "Transaksi", "Unit"]].isna().any().any():
        raise ValueError("Ada nilai kosong pada Omzet/Transaksi/Unit.")
    return df


def baca_data_penjualan(path):
    df = pd.read_csv(path, parse_dates=["Tanggal"])
    kurang = [k for k in KOLOM_PENJUALAN_WAJIB if k not in df.columns]
    if kurang:
        raise ValueError(f"Kolom wajib tidak ada di {path}: {kurang}")
    return df

# Feature engineering
def buat_fitur_kalender(df_in, tanggal_awal):
    d = df_in.copy()
    d["Trend_Hari"] = (d["Tanggal"] - pd.Timestamp(tanggal_awal)).dt.days
    d["Hari_Ke"] = d["Tanggal"].dt.dayofweek
    d["Is_Weekend"] = (d["Hari_Ke"] >= 5).astype(int)
    d["Is_Jumat"] = (d["Hari_Ke"] == 4).astype(int)
    d["Bulan_Ke"] = d["Tanggal"].dt.month
    d["Tanggal_Bulan"] = d["Tanggal"].dt.day
    for i in range(7):
        d[f"Hari_{i}"] = (d["Hari_Ke"] == i).astype(int)
    return d


def tambah_fitur_lag(df_in, target):
    d = df_in.copy()
    s = d[target]
    d["Lag7"] = s.shift(7)
    d["Lag14"] = s.shift(14)
    d["Rata_Hari_Sama_4Minggu"] = pd.concat([s.shift(k) for k in (7, 14, 21, 28)], axis=1).mean(axis=1)
    return d


def tipe_hari(is_weekend):
    return np.where(np.asarray(is_weekend) == 1, "Akhir Pekan", "Hari Kerja")


# Data panel per menu
def buat_panel_menu(penjualan, tanggal_awal, tanggal_akhir):
    kalender = pd.date_range(tanggal_awal, tanggal_akhir, freq="D")
    pivot = (penjualan.groupby(["Tanggal", "Nama_Produk"])["Jumlah"].sum()
             .unstack("Nama_Produk").reindex(kalender).fillna(0))
    panel = (pivot.rename_axis("Tanggal").reset_index()
             .melt(id_vars="Tanggal", var_name="Menu", value_name="Unit"))
    return panel.sort_values(["Menu", "Tanggal"]).reset_index(drop=True)


def fitur_menu(df_in, daftar_menu, tanggal_awal):
    d = buat_fitur_kalender(df_in, tanggal_awal)
    d["Trend_100"] = d["Trend_Hari"] / 100.0
    menu_cat = pd.Categorical(d["Menu"], categories=list(daftar_menu))
    dummy = pd.get_dummies(menu_cat, prefix="Menu").astype(int)
    dummy.index = d.index
    kolom = ["Trend_100", "Is_Weekend", "Is_Jumat"] + [f"Hari_{i}" for i in range(7)]
    return pd.concat([dummy, d[kolom]], axis=1)
