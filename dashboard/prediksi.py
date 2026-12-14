import argparse
import json
import os
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd
from scipy.stats import poisson

from fitur import NAMA_HARI, buat_fitur_kalender, fitur_menu, tipe_hari

BATAS_HARI_MAKSIMUM = 90
BATAS_HARI_WAJAR = 30
BATAS_KELAS_RAMAI = 0.5


@lru_cache(maxsize=4)
def muat_artefak(artefak_dir="artefak"):
    with open(os.path.join(artefak_dir, "metadata_model.json"), encoding="utf-8") as f:
        meta = json.load(f)
    model = {tg: joblib.load(os.path.join(artefak_dir, f"model_{tg.lower()}.joblib"))
             for tg in ("Omzet", "Transaksi", "Unit")}
    model["ramai"] = joblib.load(os.path.join(artefak_dir, "model_klasifikasi_ramai.joblib"))
    path_menu = os.path.join(artefak_dir, "model_menu_poisson.joblib")
    model["menu"] = joblib.load(path_menu) if os.path.exists(path_menu) else None
    return meta, model


def _rentang_tanggal(mulai, hari, selesai):
    mulai = pd.Timestamp(mulai).normalize()
    if selesai is not None:
        akhir = pd.Timestamp(selesai).normalize()
    else:
        if hari is None:
            hari = 7
        akhir = mulai + pd.Timedelta(days=int(hari) - 1)
    if akhir < mulai:
        raise ValueError("Tanggal selesai tidak boleh sebelum tanggal mulai.")
    jumlah = (akhir - mulai).days + 1
    if jumlah > BATAS_HARI_MAKSIMUM:
        raise ValueError(f"Maksimum {BATAS_HARI_MAKSIMUM} hari per permintaan (diminta {jumlah}).")
    return pd.date_range(mulai, akhir, freq="D")


def _dengan_interval(nilai, tg, is_weekend, meta, bulat):
    q = meta["interval_prediksi_80"][tg]
    bawah = nilai + np.array([q[str(int(w))]["bawah"] for w in is_weekend])
    atas = nilai + np.array([q[str(int(w))]["atas"] for w in is_weekend])
    nilai = np.clip(nilai, 0, None)
    bawah = np.clip(np.minimum(bawah, nilai), 0, None)
    atas = np.maximum(atas, nilai)
    return (np.round(nilai / bulat) * bulat, np.round(bawah / bulat) * bulat, np.round(atas / bulat) * bulat)


def prediksi_harian(mulai, hari=None, selesai=None, artefak_dir="artefak",
                    sertakan_menu=False, tingkat_layanan=0.9):
    if not 0.5 <= tingkat_layanan < 1:
        raise ValueError("tingkat_layanan harus di antara 0.5 dan 0.99.")
    meta, model = muat_artefak(artefak_dir)
    tanggal = _rentang_tanggal(mulai, hari, selesai)
    df = buat_fitur_kalender(pd.DataFrame({"Tanggal": tanggal}), meta["tanggal_awal_trend"])
    X = df[meta["fitur_input"]]
    wk = df["Is_Weekend"].values

    omzet = _dengan_interval(model["Omzet"].predict(X), "Omzet", wk, meta, 1000)
    trx = _dengan_interval(model["Transaksi"].predict(X), "Transaksi", wk, meta, 1)
    unit = _dengan_interval(model["Unit"].predict(X), "Unit", wk, meta, 1)
    peluang = model["ramai"].predict_proba(X)[:, 1]

    menu_hasil = None
    if sertakan_menu:
        if model["menu"] is None:
            raise RuntimeError("Model per menu tidak tersedia pada artefak ini.")
        daftar = meta["menu"]["daftar_menu"]
        panel = pd.DataFrame([(t, m) for t in tanggal for m in daftar], columns=["Tanggal", "Menu"])
        mu = np.clip(model["menu"].predict(fitur_menu(panel, daftar, meta["tanggal_awal_trend"])), 1e-9, None)
        panel["mu"] = mu
        panel["par"] = poisson.ppf(tingkat_layanan, mu).astype(int)
        menu_hasil = {t: g for t, g in panel.groupby("Tanggal")}

    data = []
    for i, t in enumerate(tanggal):
        rec = {
            "tanggal": t.strftime("%Y-%m-%d"),
            "hari": NAMA_HARI[t.dayofweek],
            "tipe_hari": str(tipe_hari([wk[i]])[0]),
            "omzet": {"prediksi": int(omzet[0][i]), "bawah": int(omzet[1][i]), "atas": int(omzet[2][i])},
            "transaksi": {"prediksi": int(trx[0][i]), "bawah": int(trx[1][i]), "atas": int(trx[2][i])},
            "unit": {"prediksi": int(unit[0][i]), "bawah": int(unit[1][i]), "atas": int(unit[2][i])},
            "peluang_ramai": round(float(peluang[i]), 3),
            "kategori_keramaian": "Ramai" if peluang[i] >= BATAS_KELAS_RAMAI else "Tidak ramai",
        }
        if menu_hasil is not None:
            g = menu_hasil[t].sort_values("mu", ascending=False)
            rec["menu"] = [{"menu": r.Menu, "prediksi_unit": round(float(r.mu), 2), "porsi_siap": int(r.par)}
                           for r in g.itertuples()]
        data.append(rec)

    peringatan = []
    terakhir = pd.Timestamp(meta["data_terakhir"])
    if tanggal[0] <= terakhir:
        peringatan.append("Sebagian tanggal berada dalam periode data latih; hasilnya bukan prediksi murni (in-sample).")
    jarak = (tanggal[-1] - terakhir).days
    if jarak > BATAS_HARI_WAJAR:
        peringatan.append(f"Tanggal terjauh berjarak {jarak} hari dari data terakhir; akurasi menurun karena tren diekstrapolasi.")
    if sertakan_menu and meta["menu"]["menu_dikecualikan_hari_aktif"]:
        peringatan.append("Menu belum cukup riwayat dan tidak diprediksi: "
                          + ", ".join(meta["menu"]["menu_dikecualikan_hari_aktif"]))
    return {
        "meta": {
            "data_terakhir": meta["data_terakhir"], "dilatih_pada": meta["dilatih_pada"],
            "model": meta["model_terpilih"], "interval": "80% (kuantil 10%-90% galat out-of-sample)",
            "batas_omzet_ramai_rp": meta["klasifikasi_ramai"]["batas_omzet_ramai_rp"],
            "tingkat_layanan_porsi": tingkat_layanan if sertakan_menu else None,
            "peringatan": peringatan,
        },
        "data": data,
    }


def ke_tabel(hasil):
    baris = []
    for r in hasil["data"]:
        baris.append({
            "tanggal": r["tanggal"], "hari": r["hari"], "tipe_hari": r["tipe_hari"],
            "omzet_prediksi": r["omzet"]["prediksi"], "omzet_bawah": r["omzet"]["bawah"], "omzet_atas": r["omzet"]["atas"],
            "transaksi_prediksi": r["transaksi"]["prediksi"], "transaksi_bawah": r["transaksi"]["bawah"],
            "transaksi_atas": r["transaksi"]["atas"],
            "unit_prediksi": r["unit"]["prediksi"], "unit_bawah": r["unit"]["bawah"], "unit_atas": r["unit"]["atas"],
            "peluang_ramai": r["peluang_ramai"], "kategori_keramaian": r["kategori_keramaian"],
        })
    return pd.DataFrame(baris)


def main():
    ap = argparse.ArgumentParser(description="Prediksi harian Starbud")
    ap.add_argument("--mulai", required=True, help="tanggal mulai YYYY-MM-DD")
    ap.add_argument("--hari", type=int, default=None, help="jumlah hari (default 7)")
    ap.add_argument("--selesai", default=None, help="tanggal selesai (alternatif --hari)")
    ap.add_argument("--artefak", default="artefak")
    ap.add_argument("--menu", action="store_true", help="sertakan prediksi per menu")
    ap.add_argument("--layanan", type=float, default=0.9, help="tingkat layanan porsi siap (0.5-0.99)")
    ap.add_argument("--format", choices=["json", "csv", "tabel"], default="tabel")
    ap.add_argument("--output", default=None, help="simpan ke berkas (opsional)")
    a = ap.parse_args()
    hasil = prediksi_harian(a.mulai, a.hari, a.selesai, a.artefak, a.menu, a.layanan)
    if a.format == "json":
        teks = json.dumps(hasil, ensure_ascii=False, indent=2)
    elif a.format == "csv":
        teks = ke_tabel(hasil).to_csv(index=False)
    else:
        teks = ke_tabel(hasil).to_string(index=False)
        if hasil["meta"]["peringatan"]:
            teks += "\n\nPeringatan:\n- " + "\n- ".join(hasil["meta"]["peringatan"])
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(teks)
        print("Tersimpan:", a.output)
    else:
        print(teks)


if __name__ == "__main__":
    main()
