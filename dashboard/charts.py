import math

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from theme import PALETTE as P, WARNA_KATEGORI, WARNA_TIPE_HARI, style_fig
from data_loader import URUT_HARI, URUT_SLOT

RP_TICK = dict(tickprefix="Rp", tickformat=",.0f")
LABEL = dict(size=12, color=P["ink"])


def rp_singkat(v) -> str:
    """Rp ringkas untuk label di dalam grafik: Rp1,2 jt / Rp850 rb."""
    v = float(v)
    a = abs(v)
    for batas, satuan in ((1e9, " M"), (1e6, " jt"), (1e3, " rb")):
        if a >= batas:
            n = v / batas
            angka = f"{n:.0f}" if abs(n) >= 100 or satuan == " rb" else f"{n:.1f}"
            return "Rp" + angka.replace(".0", "").replace(".", ",") + satuan
    return f"Rp{v:.0f}"


def _sumbu_rp(maks, n=5) -> dict:
    """Skala rupiah ringkas (Rp500 rb, Rp1,5 jt) agar sumbu tidak memakan lebar grafik di layar sempit."""
    try:
        maks = float(maks)
    except (TypeError, ValueError):
        maks = 0.0
    if not maks > 0:
        maks = 1.0
    kasar = maks / n
    pangkat = 10 ** math.floor(math.log10(kasar))
    langkah = next(m * pangkat for m in (1, 2, 5, 10) if m * pangkat >= kasar)
    nilai = [i * langkah for i in range(int(maks // langkah) + 1)]
    return dict(tickmode="array", tickvals=nilai, ticktext=[rp_singkat(v) for v in nilai])


def _persen(v, d=1) -> str:
    return f"{float(v):.{d}f}%".replace(".", ",")


def _catatan(f, x, y, teks, warna, atas=True):
    f.add_annotation(x=x, y=y, text=f"<b>{teks}</b>", showarrow=True, arrowhead=0, arrowwidth=1.5, arrowcolor=warna,
                     ax=0, ay=-26 if atas else 26, font=dict(size=11.5, color="#FFFFFF"),
                     bgcolor=warna, borderpad=4, bordercolor=warna)


def tren_omzet(h, height=380):
    f = go.Figure()
    f.add_trace(go.Scatter(x=h["Tanggal"], y=h["Omzet"], name="Omzet harian", mode="lines",
                           line=dict(color=P["amber"], width=1.6), fill="tozeroy", fillcolor="rgba(194,112,46,.13)",
                           hovertemplate="%{x|%d %b %Y}<br>Omzet: Rp%{y:,.0f}<extra></extra>"))
    f.add_trace(go.Scatter(x=h["Tanggal"], y=h["MA7"], name="Rata-rata 7 hari", mode="lines",
                           line=dict(color=P["espresso"], width=3.2),
                           hovertemplate="%{x|%d %b %Y}<br>Rata-rata 7 hari: Rp%{y:,.0f}<extra></extra>"))
    f.update_layout(title="Tren Omzet Harian", hovermode="x unified")
    f.update_yaxes(**RP_TICK, rangemode="tozero")
    if len(h):
        f.update_yaxes(**_sumbu_rp(float(h["Omzet"].max()) * 1.22))
        maks, mins = h.loc[h["Omzet"].idxmax()], h.loc[h["Omzet"].idxmin()]
        f.add_trace(go.Scatter(x=[maks["Tanggal"], mins["Tanggal"]], y=[maks["Omzet"], mins["Omzet"]], mode="markers",
                               marker=dict(size=10, color=[P["teal"], P["danger"]], line=dict(color="#FFFFFF", width=2)),
                               showlegend=False, hoverinfo="skip"))
        _catatan(f, maks["Tanggal"], maks["Omzet"], f"Tertinggi {rp_singkat(maks['Omzet'])}", P["teal"])
        if len(h) > 1:
            _catatan(f, mins["Tanggal"], mins["Omzet"], f"Terendah {rp_singkat(mins['Omzet'])}", P["danger"], atas=False)
        f.update_yaxes(range=[0, float(maks["Omzet"]) * 1.22 or 1])
    return style_fig(f, height=height)


def omzet_bulanan(b):
    total = b["Minuman"] + b["Makanan"]
    f = make_subplots(specs=[[{"secondary_y": True}]])
    f.add_bar(x=b["Bulan"], y=b["Minuman"], name="Minuman", marker_color=P["espresso"],
              hovertemplate="%{x}<br>Minuman: Rp%{y:,.0f}<extra></extra>")
    f.add_bar(x=b["Bulan"], y=b["Makanan"], name="Makanan", marker_color=P["amber"],
              text=[rp_singkat(v) for v in total], textposition="outside", textangle=0,
              textfont=dict(size=12, color=P["ink"]), cliponaxis=False,
              hovertemplate="%{x}<br>Makanan: Rp%{y:,.0f}<extra></extra>")
    f.add_trace(go.Scatter(x=b["Bulan"], y=b["Omzet_per_Hari"], name="Rata-rata omzet/hari (sumbu kanan)", mode="lines+markers",
                           line=dict(color=P["teal"], width=2.8), marker=dict(size=8, line=dict(color="#FFFFFF", width=1.5)),
                           hovertemplate="%{x}<br>Rata-rata/hari: Rp%{y:,.0f}<extra></extra>"), secondary_y=True)
    f.update_layout(barmode="stack", title="Omzet Bulanan: Minuman vs Makanan")
    # Batang memakai 2/3 tinggi grafik, garis rata-rata/hari di atasnya, supaya label total tidak tertimpa.
    maks_kiri = (float(total.max()) if len(total) else 1) * 1.5 or 1
    maks_kanan = (float(b["Omzet_per_Hari"].max()) if len(b) else 1) * 1.06 or 1
    f.update_yaxes(**RP_TICK, secondary_y=False, range=[0, maks_kiri])
    f.update_yaxes(**_sumbu_rp(maks_kiri), secondary_y=False)
    f.update_yaxes(**RP_TICK, secondary_y=True, showgrid=False, range=[0, maks_kanan])
    f.update_yaxes(**_sumbu_rp(maks_kanan), secondary_y=True)
    f = style_fig(f)
    # Label yang tidak muat di atas batang sempit disembunyikan, bukan ditumpuk.
    f.update_layout(uniformtext=dict(minsize=9, mode="hide"))
    return f


def top_menu(m, n=10, height=420):
    t = m.head(n).iloc[::-1].copy()
    t["Label"] = [f"{rp_singkat(o)} · {_persen(p)}" for o, p in zip(t["Omzet"], t["Persen"])]
    f = px.bar(t, x="Omzet", y="Nama_Produk", orientation="h", color="Kategori", text="Label",
               color_discrete_map=WARNA_KATEGORI, custom_data=["Persen", "Unit"],
               title=f"{len(t)} Menu dengan Omzet Tertinggi")
    f.update_traces(textposition="outside", textfont=LABEL, cliponaxis=False,
                    hovertemplate="%{y}<br>Omzet: Rp%{x:,.0f}<br>Kontribusi: %{customdata[0]:.2f}%<br>Unit: %{customdata[1]:,}<extra></extra>")
    mx = float(t["Omzet"].max()) if len(t) else 0
    f.update_xaxes(**RP_TICK, title="", nticks=5, range=[0, mx * 1.38 if mx > 0 else 1])
    f.update_yaxes(title="", categoryorder="array", categoryarray=t["Nama_Produk"].tolist())
    return style_fig(f, height=height)


def pareto(m):
    n80 = int((m["Kumulatif"] < 80).sum()) + 1 if len(m) else 0
    n80 = min(n80, len(m))
    warna = [P["espresso"] if r <= n80 else P["sand"] for r in range(1, len(m) + 1)]
    f = make_subplots(specs=[[{"secondary_y": True}]])
    f.add_bar(x=m["Rank"], y=m["Persen"], name="Kontribusi per menu (%)", marker_color=warna,
              customdata=m["Nama_Produk"], hovertemplate="#%{x} %{customdata}<br>%{y:.2f}%<extra></extra>")
    f.add_trace(go.Scatter(x=m["Rank"], y=m["Kumulatif"], name="Kumulatif (%)", mode="lines+markers",
                           line=dict(color=P["amber"], width=2.8), marker=dict(size=6), customdata=m["Nama_Produk"],
                           hovertemplate="s.d. #%{x} %{customdata}<br>Kumulatif %{y:.1f}%<extra></extra>"),
                secondary_y=True)
    f.add_hline(y=80, line_dash="dash", line_color=P["danger"], secondary_y=True,
                annotation_text="<b>80% omzet</b>", annotation_position="top left",
                annotation_font=dict(size=12, color=P["danger"]))
    if n80:
        f.add_vline(x=n80 + 0.5, line_dash="dot", line_color=P["muted"])
    f.update_layout(title=f"Pareto: {n80} dari {len(m)} menu menghasilkan 80% omzet")
    f.update_xaxes(title="Peringkat menu (gelap = penyumbang 80% omzet)")
    f.update_yaxes(title="Kontribusi (%)", secondary_y=False)
    f.update_yaxes(title="Kumulatif (%)", range=[0, 105], secondary_y=True, showgrid=False, tickmode="linear", tick0=0, dtick=20)
    return style_fig(f, height=420)


def donut_kategori(k, height=380):
    f = px.pie(k, names="Kategori", values="Omzet", hole=0.6, color="Kategori", color_discrete_map=WARNA_KATEGORI,
               title="Kontribusi Kategori terhadap Omzet")
    # Irisan kecil (< 8%) diberi label di luar lingkaran supaya persentasenya tidak terpotong atau bertumpuk.
    total = float(k["Omzet"].sum())
    porsi = [(float(v) / total * 100 if total else 0) for v in k["Omzet"]]
    f.update_traces(textinfo="percent", sort=False, textfont=dict(size=13), insidetextorientation="horizontal",
                    textposition=["inside" if p >= 8 else "outside" for p in porsi],
                    outsidetextfont=dict(size=12, color=P["ink"]), automargin=True,
                    texttemplate="%{percent:.1%}",
                    marker=dict(line=dict(color="#FFFFFF", width=2)),
                    hovertemplate="%{label}<br>Rp%{value:,.0f} (%{percent})<extra></extra>")
    f.add_annotation(x=0.5, y=0.5, showarrow=False, align="center",
                     text=f"<span style='font-size:11.5px;color:{P['text2']}'>Total omzet</span><br>"
                          f"<b style='font-size:17px;color:{P['coffee']}'>{rp_singkat(k['Omzet'].sum())}</b>")
    # Beri ruang eksplisit setelah style_fig (margin bawaan bawah hanya 8px).
    # Domain sedikit diperkecil agar label irisan kecil tetap di dalam area SVG.
    f = style_fig(f, height=height)
    f.update_traces(domain=dict(x=[0.08, 0.92], y=[0.05, 0.95]))
    f.update_layout(margin=dict(l=28, r=28, t=92, b=48), legend=dict(font=dict(size=11), y=1.02))
    return f


def unit_kategori(k, height=380):
    t = k.sort_values("Unit")
    f = px.bar(t, x="Unit", y="Kategori", orientation="h", color="Kategori", color_discrete_map=WARNA_KATEGORI,
               text="Unit", title="Unit Terjual per Kategori")
    f.update_traces(texttemplate="%{x:,.0f}", textposition="outside", textfont=LABEL, cliponaxis=False,
                    hovertemplate="%{y}<br>%{x:,} unit<extra></extra>")
    mx = float(t["Unit"].max()) if len(t) else 0
    f.update_xaxes(title="Unit", range=[0, mx * 1.18 if mx > 0 else 1])
    f.update_yaxes(title="")
    return style_fig(f, height=height, legend=False)


def omzet_hari(r, rata_all):
    warna = [P["amber"] if h in ("Sabtu", "Minggu") else P["espresso"] for h in r.index]
    f = go.Figure(go.Bar(x=r.index, y=r.values, marker_color=warna, text=[rp_singkat(v) for v in r.values],
                         textposition="outside", textfont=LABEL, cliponaxis=False,
                         hovertemplate="%{x}<br>Rata-rata: Rp%{y:,.0f}<extra></extra>"))
    f.add_hline(y=rata_all, line_dash="dash", line_color=P["teal"],
                annotation_text=f"<b>Rata-rata Rp{rata_all:,.0f}</b>".replace(",", "."), annotation_position="top left",
                annotation_font=dict(size=12, color=P["teal"]))
    f.update_layout(title="Rata-rata Omzet per Hari (oranye = akhir pekan)")
    maks = (float(max(r.values)) if len(r) else 1) * 1.18 or 1
    f.update_yaxes(**RP_TICK, range=[0, maks])
    f.update_yaxes(**_sumbu_rp(maks))
    f = style_fig(f, legend=False)
    f.update_layout(uniformtext=dict(minsize=9, mode="hide"))
    return f


def sebaran_tipe_hari(h):
    f = px.box(h, x="Tipe_Hari", y="Omzet", color="Tipe_Hari", color_discrete_map=WARNA_TIPE_HARI,
               points="all", category_orders={"Tipe_Hari": ["Hari Kerja", "Akhir Pekan"]},
               title="Sebaran Omzet Harian: Hari Kerja vs Akhir Pekan")
    f.update_traces(marker=dict(opacity=0.5, size=5))
    f.update_yaxes(**RP_TICK, title="")
    f.update_xaxes(title="")
    return style_fig(f, legend=False)


def slot_grouped(rata):
    f = go.Figure()
    for tipe in rata.columns:
        f.add_bar(x=rata.index, y=rata[tipe], name=tipe, marker_color=WARNA_TIPE_HARI.get(tipe),
                  text=rata[tipe].round(1), textposition="outside", textfont=LABEL, cliponaxis=False,
                  hovertemplate="%{x}<br>" + tipe + ": %{y:.1f} transaksi/hari<extra></extra>")
    f.update_layout(barmode="group", title="Rata-rata Transaksi per Hari menurut Slot Jam")
    f.update_xaxes(categoryorder="array", categoryarray=URUT_SLOT)
    f.update_yaxes(title="Transaksi/hari")
    return style_fig(f)


def heatmap(m):
    f = px.imshow(m, aspect="auto", text_auto=".1f", color_continuous_scale=["#FBF6EE", "#F0D2A8", "#C2702E", "#3B2416"],
                  labels=dict(x="Jam", y="Hari", color="Transaksi"), title="Rata-rata Transaksi per Hari dan Jam")
    f.update_traces(hovertemplate="%{y}, jam %{x}:00<br>%{z:.1f} transaksi<extra></extra>", textfont=dict(size=10),
                    xgap=2, ygap=2)
    f.update_xaxes(dtick=1, showgrid=False)
    f.update_yaxes(showgrid=False)
    f = style_fig(f, legend=False)
    # Skala warna ramping dan angka jam kecil-mendatar agar kotak peta tetap lebar di layar sempit.
    f.update_layout(coloraxis_colorbar=dict(thickness=10, len=0.85, title=dict(text="Transaksi", side="right"),
                                            tickfont=dict(size=11)))
    # Label jam tiap 2 jam agar tidak bertumpuk di layar sempit; setiap kotak tetap mewakili satu jam.
    try:
        jam_awal = int(min(m.columns))
    except (TypeError, ValueError):
        jam_awal = None
    f.update_xaxes(tickangle=0, tickfont=dict(size=11),
                   **(dict(tickmode="linear", tick0=jam_awal, dtick=2) if jam_awal is not None else {}))
    return f


def scatter_menu(s, top_nama):
    s = s.assign(Kelompok=s["Nama_Produk"].isin(top_nama).map({True: "10 menu teratas", False: "Menu lainnya"}))
    f = px.scatter(s, x="Rata2_Unit", y="StdDev_Unit", color="Kelompok", hover_name="Nama_Produk",
                   color_discrete_map={"10 menu teratas": P["amber"], "Menu lainnya": P["sand"]},
                   hover_data={"Rata2_Unit": ":.2f", "StdDev_Unit": ":.2f", "CV": ":.2f", "Kelompok": False},
                   title="Permintaan vs Fluktuasi Harian per Menu")
    f.update_traces(marker=dict(size=12, line=dict(color=P["espresso"], width=1.2)))
    f.add_vline(x=s["Rata2_Unit"].median(), line_dash="dash", line_color=P["muted"],
                annotation_text="Median permintaan", annotation_position="top right",
                annotation_font=dict(size=11, color=P["muted"]))
    f.add_hline(y=s["StdDev_Unit"].median(), line_dash="dash", line_color=P["muted"],
                annotation_text="Median fluktuasi", annotation_position="bottom right",
                annotation_font=dict(size=11, color=P["muted"]))
    f.update_xaxes(title="Rata-rata unit/hari")
    f.update_yaxes(title="Simpangan baku unit/hari")
    return style_fig(f, height=420)


def komposisi_bar(k, kolom, judul):
    teratas = k["Persen"].max() if len(k) else 0
    warna = [P["espresso"] if v == teratas else P["sand"] for v in k["Persen"]]
    f = px.bar(k, x=kolom, y="Persen", text=[_persen(v) for v in k["Persen"]], title=judul,
               hover_data={"Omzet": ":,.0f", "Transaksi": ":,"})
    f.update_traces(marker_color=warna, textposition="outside", textfont=dict(size=13, color=P["ink"]), cliponaxis=False)
    f.update_yaxes(title="% omzet", range=[0, float(teratas) * 1.2 if teratas else 1])
    f.update_xaxes(title="")
    return style_fig(f, height=320, legend=False)


def top_prioritas(s, n=10):
    t = s.head(n).iloc[::-1]
    f = go.Figure(go.Bar(x=t["Rata2_Unit"], y=t["Nama_Produk"], orientation="h", marker_color=P["espresso"],
                         error_x=dict(type="data", array=t["StdDev_Unit"], color=P["amber"], thickness=2),
                         hovertemplate="%{y}<br>Rata-rata %{x:.2f} unit/hari<extra></extra>"))
    f.update_layout(title=f"{len(t)} Menu Permintaan Harian Tertinggi (± simpangan baku)")
    f.update_xaxes(title="Unit terjual per hari")
    return style_fig(f, height=420, legend=False)


PALET_PRODUK = ["#3B2416", "#C2702E", "#2F7D6B", "#4E6E8E", "#E3A72F", "#A8321F", "#9A5B7A", "#7C8A3A"]


def bar_produk(t, kolom, judul, height=420):
    """Bar horizontal peringkat produk. t sudah terurut dari atas ke bawah; warna = kategori."""
    t = t.copy()
    t["Label"] = [f"{v:,.0f}".replace(",", ".") for v in t[kolom]] if kolom == "Unit" else [rp_singkat(v) for v in t[kolom]]
    f = px.bar(t, x=kolom, y="Nama_Produk", orientation="h", color="Kategori", color_discrete_map=WARNA_KATEGORI,
               text="Label", custom_data=["Kategori", "Unit", "Omzet", "Kontribusi"], title=judul)
    f.update_traces(
        hovertemplate="%{y}<br>Kategori: %{customdata[0]}<br>Unit: %{customdata[1]:,}<br>"
                      "Omzet: Rp%{customdata[2]:,.0f}<br>Kontribusi omzet: %{customdata[3]:.2f}%<extra></extra>",
        textposition="outside", textfont=LABEL, cliponaxis=False)
    mx = float(t[kolom].max()) if len(t) else 0
    f.update_xaxes(title="Unit terjual" if kolom == "Unit" else "Total omzet",
                   range=[0, mx * (1.22 if kolom == "Unit" else 1.36) if mx > 0 else 1],
                   **({} if kolom == "Unit" else dict(tickangle=0, **_sumbu_rp(mx * 1.36, 4))))
    f.update_yaxes(title="", autorange="reversed", categoryorder="array", categoryarray=t["Nama_Produk"].tolist())
    return style_fig(f, height=height)


def treemap_kontribusi(m, height=480):
    t = m[m["Omzet"] > 0]
    f = px.treemap(t, path=[px.Constant("Semua produk"), "Kategori", "Nama_Produk"], values="Omzet", color="Kategori",
                   color_discrete_map={**WARNA_KATEGORI, "(?)": P["beige"]}, title="Peta Kontribusi Omzet: Kategori dan Produk")
    f.update_traces(texttemplate="<b>%{label}</b><br>%{percentRoot:.1%}", textfont=dict(size=13),
                    hovertemplate="%{label}<br>Omzet: Rp%{value:,.0f}<br>%{percentRoot:.2%} dari total omzet<extra></extra>",
                    marker=dict(line=dict(color="#FFFFFF", width=2)), root_color=P["beige"])
    return style_fig(f, height=height, legend=False)


def bar_kontribusi(m, height=None):
    t = m[m["Omzet"] > 0].sort_values("Kontribusi", ascending=False)
    f = px.bar(t, x="Kontribusi", y="Nama_Produk", orientation="h", color="Kategori", color_discrete_map=WARNA_KATEGORI,
               custom_data=["Kategori", "Omzet"])
    f.update_traces(hovertemplate="%{y}<br>Kontribusi: %{x:.2f}%<br>Omzet: Rp%{customdata[1]:,.0f}<extra></extra>",
                    texttemplate="%{x:.2f}%", textposition="outside", textfont=LABEL, cliponaxis=False)
    rata = 100 / len(t) if len(t) else 0
    f.add_vline(x=rata, line_dash="dash", line_color=P["teal"])
    f.update_layout(title="Kontribusi Omzet per Produk (garis putus = rata-rata " + _persen(rata, 2) + ")")
    mx = float(t["Kontribusi"].max()) if len(t) else 1
    f.update_xaxes(title="% dari total omzet", range=[0, mx * 1.3])
    f.update_yaxes(title="", autorange="reversed", categoryorder="array", categoryarray=t["Nama_Produk"].tolist())
    return style_fig(f, height=height or max(480, 22 * len(t) + 130))


def tren_produk_chart(w, metrik, granularitas):
    long = w.reset_index().melt(id_vars="Periode", var_name="Nama_Produk", value_name="Nilai")
    f = px.line(long, x="Periode", y="Nilai", color="Nama_Produk", markers=granularitas != "Harian",
                color_discrete_sequence=PALET_PRODUK, title=f"Tren Penjualan Produk ({granularitas.lower()}, {metrik.lower()})")
    pre = "Rp" if metrik == "Omzet" else ""
    f.update_traces(line=dict(width=2.8), marker=dict(size=7),
                    hovertemplate="%{fullData.name}<br>%{x|%d %b %Y}<br>" + metrik + ": " + pre + "%{y:,.0f}<extra></extra>")
    f.update_xaxes(title="")
    f.update_yaxes(title="Unit terjual" if metrik == "Unit" else "Omzet",
                   **({} if metrik == "Unit" else dict(rangemode="tozero", **_sumbu_rp(float(long["Nilai"].max()) * 1.08 if len(long) else 1))))
    return style_fig(f, height=420)


def kategori_gabungan(k):
    f = make_subplots(specs=[[{"secondary_y": True}]])
    f.add_bar(x=k["Kategori"], y=k["Omzet"], name="Omzet", marker_color=[WARNA_KATEGORI.get(x, P["muted"]) for x in k["Kategori"]],
              customdata=k[["Kontribusi", "Jumlah_Produk"]],
              hovertemplate="%{x}<br>Omzet: Rp%{y:,.0f}<br>Kontribusi: %{customdata[0]:.1f}%<br>%{customdata[1]} produk<extra></extra>")
    f.add_trace(go.Scatter(x=k["Kategori"], y=k["Unit"], name="Unit terjual (sumbu kanan)", mode="lines+markers",
                           line=dict(color=P["teal"], width=2.8), marker=dict(size=10, color=P["teal"], line=dict(color="#FFFFFF", width=1.5)),
                           hovertemplate="%{x}<br>Unit: %{y:,.0f}<extra></extra>"), secondary_y=True)
    f.update_layout(title="Omzet dan Unit Terjual per Kategori")
    f.update_yaxes(secondary_y=False, rangemode="tozero", **_sumbu_rp(float(k["Omzet"].max()) * 1.08 if len(k) else 1))
    f.update_yaxes(title="Unit", tickformat=",.0f", secondary_y=True, showgrid=False, rangemode="tozero", tickmode="auto")
    return style_fig(f, height=420)


def sebaran_kategori(p, urut):
    t = p[p["Unit"] > 0]
    f = px.box(t, x="Kategori", y="Unit", color="Kategori", color_discrete_map=WARNA_KATEGORI, points="all",
               hover_name="Nama_Produk", hover_data={"Kategori": False, "Unit": ":,", "Omzet": ":,.0f"},
               category_orders={"Kategori": urut}, title="Sebaran Unit Terjual antarproduk dalam Kategori")
    f.update_traces(marker=dict(size=7, opacity=0.85))
    f.update_xaxes(title="")
    f.update_yaxes(title="Unit terjual per produk")
    return style_fig(f, height=420, legend=False)


WARNA_KERAMAIAN = {"Ramai": P["amber"], "Normal": P["espresso"], "Sepi": P["sand"]}


def proyeksi_omzet(df_p, interval=True, height=300):
    """Proyeksi omzet harian: garis tengah, pita min-maks, titik berwarna menurut keramaian."""
    x = pd.to_datetime(df_p["tanggal"])
    f = go.Figure()
    if interval and {"omzet_bawah", "omzet_atas"} <= set(df_p.columns):
        f.add_trace(go.Scatter(x=x, y=df_p["omzet_atas"], mode="lines", line=dict(width=0), showlegend=False,
                               hovertemplate="Maks: Rp%{y:,.0f}<extra></extra>"))
        f.add_trace(go.Scatter(x=x, y=df_p["omzet_bawah"], mode="lines", line=dict(width=0), fill="tonexty",
                               fillcolor="rgba(194,112,46,.18)", name="Rentang min–maks",
                               hovertemplate="Min: Rp%{y:,.0f}<extra></extra>"))
    f.add_trace(go.Scatter(x=x, y=df_p["omzet_prediksi"], mode="lines", name="Proyeksi omzet",
                           line=dict(color=P["espresso"], width=3),
                           hovertemplate="Proyeksi: Rp%{y:,.0f}<extra></extra>"))
    if "kategori_keramaian" in df_p.columns:
        for status, warna in WARNA_KERAMAIAN.items():
            d = df_p["kategori_keramaian"] == status
            if d.any():
                f.add_trace(go.Scatter(x=x[d], y=df_p.loc[d, "omzet_prediksi"], mode="markers", name=status,
                                       marker=dict(size=10, color=warna, line=dict(color="#FFFFFF", width=2)),
                                       hoverinfo="skip"))
    f.update_layout(hovermode="x unified")
    f.update_xaxes(tickformat="%d %b")
    f.update_yaxes(**RP_TICK, rangemode="tozero")
    f = style_fig(f, height=height)
    f.update_layout(title_text="", margin=dict(t=40, b=8, l=8, r=8))
    return f
