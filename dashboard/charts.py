import pandas as pd
import plotly.graph_objects as go
import metrics as mt
from theme import CHART_COLORS, PALETTE, style_fig


def _title(fig, text: str):
    if text:
        fig.update_layout(
            title=dict(
                text=text,
                x=0,
                xanchor="left",
                font=dict(size=14.5, color=PALETTE["text"], family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            )
        )


def tren_omzet(h: pd.DataFrame) -> go.Figure:
    avg_val = float(h["Omzet"].mean()) if not h.empty else 0.0
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=h["Tanggal"],
            y=h["Omzet"],
            mode="lines+markers",
            name="Omzet Harian",
            line=dict(color=PALETTE["primary"], width=2.5),
            marker=dict(size=5.5, color=PALETTE["primary"], line=dict(color="#FFFEFC", width=1.4)),
            fill="tozeroy",
            fillcolor="rgba(232, 216, 197, 0.36)",
            hovertemplate="<b>%{x|%d %b %Y}</b><br>Omzet: Rp %{y:,.0f}<extra></extra>",
        )
    )
    if avg_val > 0:
        fig.add_hline(
            y=avg_val,
            line_dash="dot",
            line_color=PALETTE["accent"],
            line_width=1.6,
            annotation_text=f"Rata-rata {mt.rp_singkat(avg_val)}",
            annotation_position="top left",
            annotation_font=dict(size=11, color=PALETTE["secondary"]),
        )
    fig = style_fig(fig, height=350, legend=False)
    _title(fig, "Tren Omzet Harian")
    fig.update_yaxes(tickprefix="Rp ")
    return fig


def donut_kategori(kat: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Pie(
                labels=kat["Kategori"],
                values=kat["Omzet"],
                hole=0.58,
                marker=dict(colors=CHART_COLORS[: len(kat)], line=dict(color="#FFFEFC", width=2.5)),
                textinfo="percent",
                textfont=dict(color="#FFFEFC", size=11.5),
                hovertemplate="<b>%{label}</b><br>Omzet: Rp %{value:,.0f}<br>Porsi: %{percent}<extra></extra>",
            )
        ]
    )
    fig = style_fig(fig, height=350, legend=True)
    _title(fig, "Omzet per Kategori")
    return fig


def omzet_bulanan(b: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=b["Bulan"],
            y=b["Total"],
            marker=dict(color=PALETTE["primary"], cornerradius=8),
            hovertemplate="<b>%{x}</b><br>Total Omzet: Rp %{y:,.0f}<extra></extra>",
        )
    )
    fig = style_fig(fig, height=340, legend=False)
    _title(fig, "Perbandingan Omzet Bulanan")
    fig.update_yaxes(tickprefix="Rp ")
    return fig


def omzet_hari(r_hari: pd.Series, rata_all: float) -> go.Figure:
    colors = [PALETTE["primary"] if v >= rata_all else PALETTE["soft_accent"] for v in r_hari.values]
    fig = go.Figure(
        go.Bar(
            x=r_hari.index.tolist(),
            y=r_hari.values,
            marker=dict(color=colors, cornerradius=8),
            hovertemplate="<b>%{x}</b><br>Rata-rata Omzet: Rp %{y:,.0f}<extra></extra>",
        )
    )
    fig.add_hline(y=rata_all, line_dash="dot", line_color=PALETTE["accent"], line_width=1.5)
    fig = style_fig(fig, height=340, legend=False)
    _title(fig, "Rata-rata Omzet per Hari")
    fig.update_yaxes(tickprefix="Rp ")
    return fig


def unit_kategori(kat: pd.DataFrame) -> go.Figure:
    d = kat.sort_values("Unit", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=d["Unit"],
            y=d["Kategori"],
            orientation="h",
            marker=dict(color=PALETTE["accent"], cornerradius=7),
            hovertemplate="<b>%{y}</b><br>Terjual: %{x:,} porsi<extra></extra>",
        )
    )
    fig = style_fig(fig, height=340, legend=False)
    _title(fig, "Porsi Terjual per Kategori")
    return fig


def komposisi_bar(df_k: pd.DataFrame, col: str, title: str) -> go.Figure:
    d = df_k.sort_values("Omzet", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=d["Omzet"],
            y=d[col],
            orientation="h",
            marker=dict(color=PALETTE["secondary"], cornerradius=7),
            text=[f"{mt.persen(p, 1)}" for p in d["Persen"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Omzet: Rp %{x:,.0f}<extra></extra>",
        )
    )
    fig = style_fig(fig, height=310, legend=False)
    _title(fig, title)
    fig.update_xaxes(tickprefix="Rp ")
    return fig


def heatmap(hm: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        go.Heatmap(
            z=hm.values,
            x=hm.columns.tolist(),
            y=hm.index.tolist(),
            colorscale=[[0.0, "#FAF7F2"], [0.35, "#E8D8C5"], [0.7, "#B98555"], [1.0, "#4A3025"]],
            hovertemplate="<b>%{y} · %{x}</b><br>Transaksi: %{z}<extra></extra>",
        )
    )
    fig = style_fig(fig, height=340, legend=False)
    _title(fig, "Kepadatan Transaksi (Hari & Jam)")
    return fig


def bar_produk(df_p: pd.DataFrame, col: str, title: str = "", height: int = 340) -> go.Figure:
    d = df_p.sort_values(col, ascending=True)
    prefix = "Rp " if col == "Omzet" else ""
    suffix = "" if col == "Omzet" else " porsi"
    fig = go.Figure(
        go.Bar(
            x=d[col],
            y=d["Nama_Produk"],
            orientation="h",
            marker=dict(color=PALETTE["accent"], cornerradius=7),
            hovertemplate=f"<b>%{{y}}</b><br>{col}: {prefix}%{{x:,.0f}}{suffix}<extra></extra>",
        )
    )
    fig = style_fig(fig, height=height, legend=False)
    _title(fig, title)
    if col == "Omzet":
        fig.update_xaxes(tickprefix="Rp ")
    return fig


def treemap_kontribusi(p: pd.DataFrame, height: int = 480) -> go.Figure:
    d = p[p["Omzet"] > 0].copy()
    fig = go.Figure(
        go.Treemap(
            labels=d["Nama_Produk"],
            parents=d["Kategori"],
            values=d["Omzet"],
            marker=dict(colorscale=[[0, "#EFE7DC"], [0.5, "#B98555"], [1, "#4A3025"]]),
            textinfo="label+percent parent",
            hovertemplate="<b>%{label}</b><br>Omzet: Rp %{value:,.0f}<extra></extra>",
        )
    )
    fig = style_fig(fig, height=height, legend=False)
    _title(fig, "Peta Kontribusi Omzet per Kategori & Menu")
    return fig


def bar_kontribusi(p: pd.DataFrame, height: int = 480) -> go.Figure:
    d = p[p["Omzet"] > 0].sort_values("Kontribusi", ascending=True).tail(15)
    fig = go.Figure(
        go.Bar(
            x=d["Kontribusi"],
            y=d["Nama_Produk"],
            orientation="h",
            marker=dict(color=PALETTE["primary"], cornerradius=6),
            hovertemplate="<b>%{y}</b><br>Kontribusi: %{x:.2f}%<extra></extra>",
        )
    )
    fig = style_fig(fig, height=height, legend=False)
    _title(fig, "Kontribusi Omzet (%)")
    fig.update_xaxes(ticksuffix="%")
    return fig


def tren_produk_chart(w: pd.DataFrame, metrik: str, gran: str) -> go.Figure:
    fig = go.Figure()
    for i, col in enumerate(w.columns):
        fig.add_trace(
            go.Scatter(
                x=w.index,
                y=w[col],
                mode="lines+markers",
                name=str(col),
                line=dict(color=CHART_COLORS[i % len(CHART_COLORS)], width=2.3),
                marker=dict(size=5),
            )
        )
    fig = style_fig(fig, height=360, legend=True)
    _title(fig, f"Tren {metrik} ({gran})")
    if metrik == "Omzet":
        fig.update_yaxes(tickprefix="Rp ")
    return fig


def kategori_gabungan(k: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=k["Kategori"],
            y=k["Omzet"],
            name="Total Omzet",
            marker=dict(color=PALETTE["primary"], cornerradius=8),
        )
    )
    fig = style_fig(fig, height=350, legend=False)
    _title(fig, "Total Omzet per Kategori")
    fig.update_yaxes(tickprefix="Rp ")
    return fig


def sebaran_kategori(p: pd.DataFrame, urutan: list[str]) -> go.Figure:
    fig = go.Figure()
    for i, kat_nama in enumerate(urutan):
        sub = p[p["Kategori"] == kat_nama]
        fig.add_trace(
            go.Box(
                y=sub["Omzet"],
                name=kat_nama,
                marker_color=CHART_COLORS[i % len(CHART_COLORS)],
            )
        )
    fig = style_fig(fig, height=350, legend=False)
    _title(fig, "Sebaran Omzet Produk per Kategori")
    fig.update_yaxes(tickprefix="Rp ")
    return fig


def top_prioritas(s: pd.DataFrame, n: int) -> go.Figure:
    d = s.head(n).sort_values("Rata2_Unit", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=d["Rata2_Unit"],
            y=d["Nama_Produk"],
            orientation="h",
            error_x=dict(type="data", array=d["StdDev_Unit"], color=PALETTE["secondary"]),
            marker=dict(color=PALETTE["accent"], cornerradius=7),
            hovertemplate="<b>%{y}</b><br>Rata-rata: %{x:.2f} porsi/hari<extra></extra>",
        )
    )
    fig = style_fig(fig, height=370, legend=False)
    _title(fig, f"Rata-rata Permintaan Harian ({n} Menu Teratas)")
    return fig


def scatter_menu(s: pd.DataFrame, top_n: list[str]) -> go.Figure:
    colors = [PALETTE["primary"] if nm in top_n else PALETTE["soft_accent"] for nm in s["Nama_Produk"]]
    fig = go.Figure(
        go.Scatter(
            x=s["Rata2_Unit"],
            y=s["CV"],
            mode="markers",
            text=s["Nama_Produk"],
            marker=dict(size=10, color=colors, line=dict(color="#FFFEFC", width=1.2)),
            hovertemplate="<b>%{text}</b><br>Rata-rata: %{x:.2f} porsi/hari<br>CV: %{y:.2f}<extra></extra>",
        )
    )
    fig = style_fig(fig, height=370, legend=False)
    _title(fig, "Stabilitas vs Volume Permintaan Menu")
    fig.update_xaxes(title_text="Rata-rata Porsi / Hari")
    fig.update_yaxes(title_text="Koefisien Variasi (CV)")
    return fig
