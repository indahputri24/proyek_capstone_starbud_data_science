import html
import streamlit as st

PALETTE = {
    "espresso": "#3B2416",
    "coffee": "#2A1B14",
    "latte": "#7A4E33",
    "cream": "#F6F2EC",
    "white": "#FFFFFF",
    "beige": "#EFE8DE",
    "sand": "#CDB08C",
    "amber": "#C2702E",
    "gold": "#E3A72F",
    "teal": "#2F7D6B",
    "danger": "#C2412D",
    "muted": "#6B5B4E",
    "ink": "#2A1B14",
    "line": "#E8DFD3",
    "text2": "#5A4A3E",
}
# Nama lama yang masih dipakai app.py dipetakan ke palet baru, supaya tidak ada KeyError.
PALETTE.update({
    "primary": PALETTE["espresso"], "dark": PALETTE["coffee"], "text": PALETTE["ink"],
    "accent": PALETTE["amber"], "secondary": PALETTE["gold"], "sage": PALETTE["teal"],
    "caramel": PALETTE["amber"], "ivory": PALETTE["cream"], "brown": PALETTE["espresso"],
    "success": PALETTE["teal"], "warning": PALETTE["gold"], "red": PALETTE["danger"],
    "border": PALETTE["line"], "background": PALETTE["cream"], "bg": PALETTE["cream"],
})


class _Palet(dict):
    """Kunci warna yang tidak dikenal jatuh ke espresso, bukan menghentikan halaman."""

    def __missing__(self, kunci):
        return self["espresso"]


PALETTE = _Palet(PALETTE)
# Urutan warna untuk grafik komposisi: tiap irisan beda rona.
WARNA_URUT = ["#3B2416", "#C2702E", "#2F7D6B", "#E3A72F", "#4E6E8E", "#8A4B6B", "#7A4E33", "#CDB08C"]
# Tiap kategori punya rona berbeda (bukan sesama cokelat) supaya langsung terbedakan di grafik.
WARNA_KATEGORI = {"Kopi": "#3B2416", "Makanan": "#C2702E", "Teh": "#2F7D6B", "Milo": "#4E6E8E", "Jeruk": "#E3A72F"}
WARNA_TIPE_HARI = {"Hari Kerja": "#3B2416", "Akhir Pekan": "#C2702E"}

TONE = {
    "brown": ("#3B2416", "#F1E8DD"),
    "caramel": ("#C2702E", "#FBEBDC"),
    "sage": ("#2F7D6B", "#E3F1EC"),
    "red": ("#C2412D", "#FBE6E1"),
    "amber": ("#B98312", "#FBF0D4"),
    "teal": ("#2F7D6B", "#E3F1EC"),
}

_P = {
    "banknote": "M2 6h20v12H2z|M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z|M6 12h.01|M18 12h.01",
    "receipt": "M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1z|M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8|M12 17.5v-11",
    "bag": "M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z|M3 6h18|M16 10a4 4 0 0 1-8 0",
    "trend": "M22 7l-8.5 8.5-5-5L2 17|M16 7h6v6",
    "calendar": "M8 2v4|M16 2v4|M3 10h18|M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
    "alert": "M21.73 18l-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3z|M12 9v4|M12 17h.01",
    "xcircle": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0z|M15 9l-6 6|M9 9l6 6",
    "shield": "M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z|M9 12l2 2 4-4",
    "layers": "M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z|M22 17.65l-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65|M22 12.65l-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65",
    "trash": "M3 6h18|M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6|M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2",
    "bulb": "M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5|M9 18h6|M10 22h4",
    "trophy": "M6 9H4.5a2.5 2.5 0 0 1 0-5H6|M18 9h1.5a2.5 2.5 0 0 0 0-5H18|M4 22h16|M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22|M14 14.66V17c0 .55-.47.98-.97 1.21C16.15 18.75 17 20.24 17 22|M18 2H6v7a6 6 0 0 0 12 0V2z",
    "pie": "M21.21 15.89A10 10 0 1 1 8 2.83|M22 12A10 10 0 0 0 12 2v10z",
    "clock": "M12 6v6l4 2|M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0z",
    "down": "M12 5v14|M19 12l-7 7-7-7",
    "cup": "M10 2v2|M14 2v2|M6 2v2|M16 8a1 1 0 0 1 1 1v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1h14a4 4 0 1 1 0 8h-1",
}


def icon(nama: str, size: int = 20) -> str:
    paths = "".join(f'<path d="{d}"/>' for d in _P[nama].split("|"))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    )


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --font: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif; --font-display: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;
  --ivory: #F6F2EC; --espresso: #3B2416; --coffee: #2A1B14; --caramel: #C2702E; --sage: #2F7D6B; --latte: #7A4E33;
  --white: #FFFFFF; --line: #E8DFD3; --line-strong: #D6C5B0; --muted: #6B5B4E; --field: #FFFFFF;
  --text2: #5A4A3E; --up: #1F6B58; --up-bg: #E3F1EC; --down: #A8321F; --down-bg: #FBE6E1;
  --r: 16px; --r-sm: 10px;
  --shadow: 0 1px 2px rgba(53,39,31,.05), 0 10px 26px rgba(53,39,31,.14);
  --shadow-up: 0 2px 6px rgba(53,39,31,.07), 0 18px 34px rgba(53,39,31,.20);
  --ease: cubic-bezier(.22,.8,.3,1);
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"],
.stApp p, .stApp label, .stApp li, .stApp div,
.stApp span:not([translate="no"]):not([data-testid="stIconMaterial"]):not([class*="material"]),
.stApp button, .stApp input, .stApp textarea, .stApp select,
.stApp [data-baseweb="tab"], .stApp [data-testid="stMarkdownContainer"],
[data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stMetric"],
div[role="dialog"], div[role="dialog"] p, div[role="dialog"] label, div[role="dialog"] button,
div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3, div[role="dialog"] h4, div[role="dialog"] h5,
[data-baseweb="popover"], [data-baseweb="menu"], [data-baseweb="tag"],
.sb-head, .kpi, .icard, .callout, .sec, .stp, .sb-chip, .hasil, .ov-kpi {
  font-family: var(--font) !important;
}

.stApp, .stApp p, .stApp li, .sb-desc, .sec-sub, .kpi-sub, .icard-d, .callout, .hasil-d,
[data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] {
  font-weight: 400;
  line-height: 1.6;
}
.stApp { background: var(--ivory); color: var(--espresso); font-size: 15px; }

.stApp label, [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
.stApp button, .stApp input, .stApp textarea, .stApp select,
.stApp [data-baseweb="tab"], [data-baseweb="popover"] li, [data-baseweb="menu"] li, [data-baseweb="tag"],
.sb-chip, .stp, [data-testid="stDataFrame"] th, [data-testid="stDataFrame"] td, [data-testid="stTable"] th, [data-testid="stTable"] td {
  font-weight: 500;
  line-height: 1.5;
}
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label {
  font-size: .84rem !important;
  color: #6E5F52 !important;
}

[data-testid="stHorizontalBlock"] {
  align-items: stretch !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
  display: flex !important;
  flex-direction: column !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div > [data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] [data-testid="stElementContainer"],
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] [data-testid="stMarkdownContainer"] {
  flex: 1 1 auto !important;
  display: flex !important;
  flex-direction: column !important;
}

.sec { margin: 26px 0 12px; }
.sec.big { margin: 18px 0 16px; }
.sec-sub { font-size: .9rem; color: #6E5F52; margin-top: 4px; line-height: 1.55; }
.sec.big .sec-sub { font-size: .95rem; margin-top: 6px; }
.sec-eye {
  display: flex; align-items: center; gap: 10px;
  font-size: .75rem; font-weight: 500; letter-spacing: .12em;
  text-transform: uppercase; color: var(--latte); margin-bottom: 6px; line-height: 1.3;
}
.sec-eye::before { content: ""; width: 20px; height: 1.5px; background: var(--caramel); flex: none; }
.sec-title {
  display: flex; align-items: center;
  font-size: 1.15rem; font-weight: 600; color: var(--coffee);
  letter-spacing: .005em; line-height: 1.35;
}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 1280px; padding: 2.3rem 2rem 4rem; overflow-x: clip; }
::selection { background: #E9D3BC; color: var(--coffee); }

.st-key-header { position: relative; overflow: hidden; border-radius: 18px; padding: 24px 30px; margin-bottom: 16px;
  background: #2B1E17; border: 1px solid #4A3528; box-shadow: var(--shadow); }
.st-key-header::before { content: ""; position: absolute; inset: 0;
  background: radial-gradient(circle at 85% 20%, rgba(185,130,85,.22), transparent 55%),
              linear-gradient(180deg, rgba(255,252,247,.03) 0%, rgba(20,13,9,.28) 100%); pointer-events: none; }
.st-key-header [data-testid="stHorizontalBlock"] { position: relative; z-index: 1; align-items: center; }
.sb-brand { display: flex; align-items: center; gap: 9px; font-size: .78rem; font-weight: 500; letter-spacing: .13em;
  text-transform: uppercase; color: #D8B48E; line-height: 1.3; }
.sb-brand .mk { display: grid; place-items: center; width: 26px; height: 26px; border-radius: 7px;
  background: rgba(185,130,85,.2); border: 1px solid rgba(216,180,142,.28); color: #E8BF96; }
.sb-brand .dot { width: 3px; height: 3px; border-radius: 50%; background: #9C7E62; }

.sb-title { font-size: 2.15rem; font-weight: 700; line-height: 1.16; letter-spacing: .002em; margin: 10px 0 8px; color: #FFFCF7; }
.sb-desc { color: #D7C7B5; font-size: .95rem; max-width: 650px; line-height: 1.6; font-weight: 400; margin: 0; }
.sb-meta { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.sb-chip { display: inline-flex; align-items: center; gap: 6px; border-radius: 999px; padding: 5px 12px;
  font-size: .82rem; font-weight: 500; line-height: 1.35;
  background: rgba(255,252,247,.08); color: #EADFCF; border: 1px solid rgba(255,252,247,.14); }
.sb-chip svg { color: #D6A67A; }
.sb-side { display: flex; flex-direction: column; align-items: flex-end; gap: 10px; }
.st-key-btn_unggah button { background: var(--caramel) !important; border: 0 !important; border-radius: 10px !important;
  padding: .72rem 1.2rem !important; box-shadow: 0 8px 20px rgba(0,0,0,.35); transition: transform .2s var(--ease), box-shadow .2s, background .2s; }
.st-key-btn_unggah button, .st-key-btn_unggah button p, .st-key-btn_unggah button span { color: #241812 !important; font-weight: 500 !important; font-size: .9rem !important; }
.st-key-btn_unggah button:hover { background: #C99467 !important; transform: translateY(-2px); box-shadow: 0 14px 26px rgba(0,0,0,.45); }
.st-key-btn_unggah button:active { transform: translateY(0) scale(.98); }

.st-key-navbar { position: sticky; top: .6rem; z-index: 60; margin: 4px 0 14px; }
.st-key-navbar [data-testid="stHorizontalBlock"] { display: inline-flex !important; width: auto !important; flex-wrap: nowrap !important; gap: 4px !important;
  padding: 5px; border-radius: 999px; background: rgba(255,252,247,.94); border: 1px solid var(--line);
  box-shadow: var(--shadow); backdrop-filter: blur(8px); }
.st-key-navbar [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.st-key-navbar button { border: 0 !important; background: transparent !important; color: var(--muted) !important; border-radius: 999px !important;
  padding: .52rem 1.15rem !important; font-weight: 500 !important; font-size: .9rem !important; white-space: nowrap;
  transition: background .25s var(--ease), color .25s, box-shadow .25s, transform .15s; }
.st-key-navbar button p { color: inherit !important; font-weight: 500 !important; font-size: .9rem !important; }
.st-key-navbar button:hover { background: #EFE5D6 !important; color: var(--espresso) !important; }
.st-key-navbar button:active { transform: scale(.97); }
[class*="st-key-navon_"] button { background: var(--espresso) !important; color: #FFFCF7 !important; font-weight: 500 !important;
  box-shadow: 0 6px 14px rgba(73,51,38,.45) !important; }
[class*="st-key-navon_"] button p { font-weight: 500 !important; }
[class*="st-key-navon_"] button:hover { background: var(--coffee) !important; color: #FFFCF7 !important; }


[class*="st-key-card_"] {
  background: var(--white); border: 1px solid var(--line); border-radius: var(--r);
  padding: 20px 22px !important; box-shadow: var(--shadow); margin-bottom: 10px;
  height: 100% !important; display: flex !important; flex-direction: column !important;
  justify-content: space-between !important;
  transition: box-shadow .25s var(--ease), border-color .25s;
}
[class*="st-key-card_"] > [data-testid="stVerticalBlock"] {
  flex: 1 1 auto !important;
  justify-content: space-between !important;
  gap: 0.85rem !important;
}
[class*="st-key-card_"] [data-testid="stPlotlyChart"] { margin: 0 !important; }
[class*="st-key-card_"]:hover { box-shadow: var(--shadow-up); border-color: var(--line-strong); }

.kpi {
  position: relative; overflow: visible; display: flex; flex-direction: column; justify-content: space-between;
  background: var(--white); border: 1px solid var(--line); border-radius: var(--r);
  padding: 20px 22px; width: 100%; height: 100%; min-height: 154px; box-shadow: var(--shadow);
  transition: transform .25s var(--ease), box-shadow .25s;
}
.kpi::before { content: ""; position: absolute; left: 0; top: 20px; bottom: 20px; width: 3px; border-radius: 0 2px 2px 0; background: var(--c); }
.kpi:hover { transform: translateY(-2px); box-shadow: var(--shadow-up); }
.kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.kpi-lbl { font-size: .78rem; font-weight: 500; letter-spacing: .09em; text-transform: uppercase; color: #6E5F52; line-height: 1.35; }
.kpi-ico { width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; flex: none; color: var(--c); background: var(--bg); }

.kpi-val { font-weight: 700; font-size: 2rem; color: var(--coffee); letter-spacing: .002em; line-height: 1.18; margin-top: 14px;
  overflow-wrap: anywhere; font-variant-numeric: tabular-nums; }
.kpi.txt .kpi-val { font-size: 1.32rem; font-weight: 600; line-height: 1.3; letter-spacing: .002em; }
.kpi-sub { font-size: .86rem; font-weight: 400; color: #6E5F52; margin-top: 8px; line-height: 1.45; }
.kpi.featured { background: #2B1E17; border-color: #4A3528; }
.kpi.featured::before { background: var(--caramel); }
.kpi.featured .kpi-lbl { color: #D8B48E; } .kpi.featured .kpi-sub { color: #D4C3B0; }
.kpi.featured .kpi-val { color: #FFFCF7; font-size: 2.3rem; font-weight: 700; }
.kpi.featured.txt .kpi-val { font-size: 1.65rem; font-weight: 600; }
.kpi.featured .kpi-ico { background: rgba(185,130,85,.22); color: #E8BF96; }

.ov-kpi {
  position: relative; overflow: visible; z-index: 2; background: var(--white); border: 1px solid var(--line); border-radius: 16px;
  padding: 18px 20px; width: 100%; height: 100%; min-height: 158px;
  display: flex; flex-direction: column; justify-content: space-between;
  box-shadow: var(--shadow); transition: transform .2s var(--ease), box-shadow .2s;
}
.ov-kpi:hover { transform: translateY(-2px); box-shadow: var(--shadow-up); z-index: 30; }
.ov-kpi::before {
  content: ""; position: absolute; left: 0; top: 14px; bottom: 14px; width: 3.5px;
  border-radius: 0 4px 4px 0; background: var(--accent);
}
.ov-kpi-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; position: relative; z-index: 40; }
.ov-kpi-title { display: inline-flex; align-items: center; gap: 6px; font-size: .74rem; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; color: #7A6C61; }
.ov-tip { position: relative; display: inline-flex; align-items: center; justify-content: center; width: 16px; height: 16px; border-radius: 999px; background: #EFE6DA; color: #5C3A21; font-size: 10px; font-weight: 700; cursor: help; z-index: 50; }
.ov-tip-box {
  visibility: hidden; opacity: 0; position: fixed; top: auto; left: auto;
  width: 225px; background: #3B2313; color: #FAF7F2; font-size: .74rem; font-weight: 400; line-height: 1.45;
  padding: 9px 11px; border-radius: 10px; box-shadow: 0 12px 28px rgba(36,24,18,.35); z-index: 9999; pointer-events: none;
  text-transform: none; letter-spacing: normal; transition: opacity .15s ease;
}
.ov-tip:hover .ov-tip-box {
  visibility: visible; opacity: 1;
  transform: translate(-24px, 24px);
}
.ov-kpi-val { font-size: 1.5rem; font-weight: 700; color: #3B2313; line-height: 1.22; margin: 10px 0 4px; overflow-wrap: anywhere; }
.ov-kpi-val.sm { font-size: 1.18rem; }
.ov-kpi-sub { font-size: .8rem; font-weight: 500; color: #7A6C61; }
.ov-kpi-foot { margin-top: 12px; padding-top: 9px; border-top: 1px solid #EFE6DA; display: flex; justify-content: space-between; gap: 8px; font-size: .76rem; color: #7A6C61; }
.ov-kpi-foot b { color: #3B2313; font-weight: 600; text-align: right; }

.ov-mini-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 14px; margin-bottom: 6px; }
.ov-mini-box {
  background: #FAF7F2; border: 1px solid #EAE2D6; border-radius: 12px; padding: 11px 12px;
  display: flex; flex-direction: column; justify-content: space-between; min-height: 82px;
}
.ov-mini-top { display: flex; justify-content: space-between; align-items: center; font-size: .76rem; font-weight: 600; color: #3B2313; }
.ov-mini-pct { color: #C88A55; font-weight: 700; }
.ov-mini-val { font-size: .82rem; font-weight: 600; color: #5C3A21; margin-top: 4px; }
.ov-mini-sub { font-size: .71rem; color: #7A6C61; margin-top: 2px; }

.icard {
  display: flex; gap: 14px; align-items: flex-start; background: var(--white); border: 1px solid var(--line); border-radius: var(--r);
  padding: 18px 20px; width: 100%; height: 100%; min-height: 112px; box-shadow: var(--shadow);
  transition: transform .25s var(--ease), box-shadow .25s;
}
.icard:hover { transform: translateY(-2px); box-shadow: var(--shadow-up); }
.icard-ico { width: 40px; height: 40px; border-radius: 10px; display: grid; place-items: center; flex: none; color: var(--c); background: var(--bg); }
.icard-t { font-size: .75rem; font-weight: 500; letter-spacing: .08em; text-transform: uppercase; color: #6E5F52; line-height: 1.35; }
.icard-b { font-size: 1.12rem; font-weight: 600; color: var(--coffee); line-height: 1.3; margin-top: 4px; }
.icard-d { font-size: .85rem; font-weight: 400; color: #6E5F52; margin-top: 4px; line-height: 1.45; }

.callout {
  display: flex; gap: 10px; align-items: center; background: #F8F0E2; border: 1px solid #EBDDC6; border-left: 3px solid var(--caramel);
  border-radius: 10px; padding: 12px 16px; font-size: .9rem; font-weight: 400; color: var(--espresso); line-height: 1.5; margin: 10px 0 20px;
}
.callout svg { color: var(--caramel); flex: none; }
.callout b { color: var(--coffee); font-weight: 500; }

[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
[data-baseweb="base-input"],
[data-testid="stDateInput"] [data-baseweb="input"] {
  background: #FFFDF9 !important;
  border: 1px solid #DFD2C2 !important;
  border-radius: var(--r-sm) !important;
  color: var(--coffee) !important;
  font-size: .9rem !important;
  font-weight: 500 !important;
  transition: border-color .2s, box-shadow .2s, background .2s;
}
[data-baseweb="select"] > div:hover,
[data-baseweb="input"] > div:hover {
  background: #FFFFFF !important;
  border-color: #C9B296 !important;
}
[data-baseweb="select"] > div:focus-within,
[data-baseweb="input"] > div:focus-within {
  background: #FFFFFF !important;
  border-color: var(--caramel) !important;
  box-shadow: 0 0 0 3px rgba(185,130,85,.18) !important;
}
[data-baseweb="select"] input,
[data-baseweb="input"] input {
  color: var(--coffee) !important;
  background: transparent !important;
}
[data-baseweb="select"] input::placeholder,
[data-baseweb="input"] input::placeholder {
  color: #9A8A7B !important;
  opacity: 1 !important;
}
[data-baseweb="select"] svg {
  color: #7A5640 !important;
}

[data-baseweb="tag"], [data-tag] {
  background: var(--espresso) !important;
  border: 0 !important;
  border-radius: 999px !important;
  padding-left: 10px !important;
  box-shadow: 0 2px 6px rgba(59,36,22,.28);
  transition: background .18s, transform .18s var(--ease);
}
[data-baseweb="tag"]:hover, [data-tag]:hover {
  background: #A85A1F !important;
  transform: translateY(-1px);
}
[data-baseweb="tag"], [data-baseweb="tag"] span, [data-tag], [data-tag] span, [data-tag] button {
  color: #FFF8EE !important;
  font-weight: 500 !important;
  font-size: .82rem !important;
}
[data-baseweb="select"] [data-baseweb="tag"] svg, [data-baseweb="tag"] [role="presentation"] svg {
  color: #F1C99B !important; fill: #F1C99B !important;
}
[data-baseweb="tag"] [role="presentation"]:hover svg { color: #FFFFFF !important; fill: #FFFFFF !important; }

[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"] {
  background: #FFFDF9 !important;
  color: var(--coffee) !important;
  border: 1px solid #DFD2C2 !important;
  border-radius: 12px !important;
  box-shadow: 0 14px 34px rgba(53,39,31,.16) !important;
}
[data-baseweb="menu"] li,
[role="option"] {
  background: #FFFDF9 !important;
  color: var(--coffee) !important;
  font-size: .9rem !important;
  transition: background .15s ease;
}
[data-baseweb="menu"] li:hover,
[role="option"]:hover {
  background: #F4E9DA !important;
  color: var(--coffee) !important;
}
[role="option"][aria-selected="true"] {
  background: #F3D9BC !important;
  color: var(--coffee) !important;
  font-weight: 600 !important;
  box-shadow: inset 4px 0 0 var(--caramel);
}
[data-baseweb="calendar"],
[data-baseweb="calendar"] * {
  background-color: #FFFDF9 !important;
  color: var(--coffee) !important;
}
[data-baseweb="calendar"] [aria-selected="true"] {
  background-color: var(--caramel) !important;
  color: #FFFCF7 !important;
}

.stButton > button, .stDownloadButton > button { border-radius: var(--r-sm); font-weight: 500; font-size: .9rem;
  border: 1px solid var(--line); background: var(--white); color: var(--espresso);
  transition: transform .2s var(--ease), box-shadow .2s, border-color .2s, background .2s; }
.stButton > button:hover, .stDownloadButton > button:hover { border-color: var(--caramel); background: #FBF4E9; transform: translateY(-1px);
  box-shadow: 0 8px 18px rgba(73,51,38,.32); color: var(--espresso); }
.stButton > button:active, .stDownloadButton > button:active { transform: translateY(0) scale(.98); box-shadow: none; }
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] { background: var(--espresso); color: #FFFCF7; border-color: var(--espresso); font-weight: 500; }
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover { background: var(--coffee); color: #FFFCF7; border-color: var(--coffee); }
.stButton > button[kind="primary"] p { color: #FFFCF7; font-weight: 500; }
button:disabled { opacity: .45 !important; transform: none !important; box-shadow: none !important; }
[data-testid="stExpander"] { background: var(--white); border: 1px solid var(--line) !important; border-radius: var(--r) !important; box-shadow: var(--shadow); overflow: hidden; }
[data-testid="stExpander"] summary { font-weight: 500; font-size: .95rem; padding: .75rem 1rem; background: #FFFDF9; }
[data-testid="stExpander"] summary:hover { background: #FBF4E9; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--line-strong); }
.stTabs [data-baseweb="tab"] { font-weight: 500; font-size: .92rem; color: #6E5F52; padding: .6rem 1rem; }
.stTabs [aria-selected="true"] { color: var(--coffee); font-weight: 500; }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--caramel) !important; height: 2px; border-radius: 2px; }
[data-testid="stMetric"] { background: #F8F2E8; border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px; }
[data-testid="stMetricLabel"] p { font-size: .78rem !important; font-weight: 500 !important; letter-spacing: .06em; text-transform: uppercase; line-height: 1.35; }
[data-testid="stMetricValue"] { font-weight: 600 !important; font-size: 1.45rem !important; color: var(--coffee); line-height: 1.25; }
[data-testid="stAlert"] { border-radius: 12px; border: 1px solid var(--line); font-weight: 400; line-height: 1.55; }

[data-testid="stDataFrame"] th, [data-testid="stTable"] th {
  font-size: .86rem !important; font-weight: 500 !important; color: var(--coffee) !important; line-height: 1.45 !important;
}
[data-testid="stDataFrame"] td, [data-testid="stTable"] td {
  font-size: .88rem !important; font-weight: 500 !important; color: var(--espresso) !important;
  line-height: 1.5 !important; font-variant-numeric: tabular-nums;
}

div[role="dialog"] { background: var(--white) !important; border-radius: 20px !important; border: 1px solid var(--line-strong);
  box-shadow: 0 36px 90px rgba(36,24,18,.48) !important; animation: sbPop .28s var(--ease); }
div[role="dialog"] h2 { font-size: 1.55rem; font-weight: 600; color: var(--coffee); line-height: 1.25; }
div[role="dialog"] h5 { font-size: 1.02rem; font-weight: 500; color: var(--coffee); line-height: 1.35; }
@keyframes sbPop { from { opacity: 0; transform: translateY(14px) scale(.985); } to { opacity: 1; transform: none; } }
[data-testid="stFileUploaderDropzone"] { background: #F8F2E8; border: 1.5px dashed #CDB79C; border-radius: 14px; padding: 22px; transition: background .2s, border-color .2s; }
[data-testid="stFileUploaderDropzone"]:hover { background: #F4E9D8; border-color: var(--caramel); }
.stp-row { display: flex; gap: 8px; flex-wrap: wrap; margin: 2px 0 14px; }
.stp { display: inline-flex; align-items: center; gap: 8px; font-size: .84rem; font-weight: 500; color: #6E5F52; padding: 5px 12px 5px 6px;
  border-radius: 999px; background: #F3EDE3; border: 1px solid var(--line); }
.stp i { font-style: normal; display: grid; place-items: center; width: 20px; height: 20px; border-radius: 50%; font-size: .75rem; font-weight: 500;
  background: #E4D9CC; color: var(--espresso); }
.stp.on { background: var(--espresso); border-color: var(--espresso); color: #FFFCF7; font-weight: 500; }
.stp.on i { background: var(--caramel); color: #241812; }
.stp.done { color: var(--espresso); } .stp.done i { background: #899487; color: #fff; }
.hasil { border-radius: 14px; padding: 18px 20px; margin: 6px 0 12px; border: 1px solid var(--line); background: #F8F2E8; }
.hasil.ok { border-left: 4px solid #899487; } .hasil.gagal { border-left: 4px solid #B5564B; }
.hasil-t { font-size: 1.25rem; font-weight: 600; color: var(--coffee); line-height: 1.3; }
.hasil-d { font-size: .9rem; font-weight: 400; color: #6E5F52; margin-top: 5px; line-height: 1.5; }

/* ===== Kejelasan informasi: angka besar, label kontras, aksen tegas ===== */
.sec { margin: 30px 0 12px; }
.sec-title { font-size: 1.22rem; font-weight: 700; gap: 10px; }
.sec-title:not(:empty)::before { content: ""; width: 5px; height: 1.1em; border-radius: 3px; background: var(--caramel); flex: none; }
.kpi::before, .ov-kpi::before { width: 5px; }
.kpi-lbl, .ov-kpi-title, .icard-t { color: var(--text2); font-weight: 600; }
.kpi-val { font-size: 2.15rem; color: var(--coffee); }
.kpi-sub { font-size: .88rem; font-weight: 500; color: var(--text2); }
.ov-kpi-val { font-size: 1.85rem; color: var(--coffee); letter-spacing: -.01em; font-variant-numeric: tabular-nums; }
.ov-kpi-val.sm { font-size: 1.3rem; }
.ov-kpi-sub { font-size: .84rem; color: var(--text2); display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.ov-kpi-foot { font-size: .8rem; color: var(--text2); border-top-color: var(--line); }
.ov-kpi-foot b { color: var(--coffee); }
.delta { display: inline-flex; align-items: center; gap: 3px; border-radius: 999px; padding: 2px 9px; font-size: .78rem;
  font-weight: 700; line-height: 1.5; white-space: nowrap; font-variant-numeric: tabular-nums; }
.delta.up { background: var(--up-bg); color: var(--up); }
.delta.down { background: var(--down-bg); color: var(--down); }
.delta-note { font-size: .78rem; font-weight: 500; color: var(--muted); }
.icard-b { font-size: 1.2rem; font-weight: 700; color: var(--coffee); }
.icard-d { font-size: .88rem; font-weight: 500; color: var(--text2); }
.callout { background: var(--white); border: 1px solid var(--line); border-left: 4px solid var(--caramel);
  font-size: .93rem; font-weight: 500; color: var(--text2); }
.callout b { color: var(--coffee); font-weight: 700; }
.ov-mini-box { background: var(--ivory); border-color: var(--line); }
.ov-mini-top { font-size: .8rem; color: var(--coffee); }
.ov-mini-pct { color: #A85A1F; }
.ov-mini-val { font-size: .98rem; font-weight: 700; color: var(--coffee); }
.ov-mini-sub { font-size: .76rem; color: var(--text2); }
.chart-head { font-size: 1rem; font-weight: 700; color: var(--coffee); line-height: 1.3; }
.chart-fact { font-size: .84rem; font-weight: 500; color: var(--text2); margin-top: 2px; line-height: 1.45; }
.chart-fact b { color: var(--coffee); font-weight: 700; }


/* ===== Blok iOS: banner, judul kotak, pil ===== */
.ios-banner { display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
  padding: 18px 22px; border-radius: 20px; margin: 4px 0 16px; color: #FFF8EE;
  background: linear-gradient(120deg, #2A1B14 0%, #4A2D1C 55%, #8A5327 130%);
  box-shadow: 0 14px 30px rgba(42,27,20,.28); }
.ios-eyebrow { display: block; font-size: .72rem; font-weight: 600; letter-spacing: .13em; text-transform: uppercase; color: #F1C99B; }
.ios-banner-title { font-size: 1.4rem; font-weight: 700; color: #FFFFFF; line-height: 1.25; margin-top: 3px; }
.ios-pill { display: inline-flex; align-items: center; padding: 7px 14px; border-radius: 999px; font-size: .84rem; font-weight: 600;
  color: #2A1B14; background: #F6D9A8; white-space: nowrap; font-variant-numeric: tabular-nums; }
.ios-box-head { font-size: 1.04rem; font-weight: 700; color: var(--coffee); line-height: 1.3; }
.ios-box-sub { font-size: .82rem; font-weight: 500; color: var(--text2); line-height: 1.4; margin-top: -6px; }
.ios-peak-pill { margin-left: auto; width: fit-content; text-align: right; padding: 8px 13px; border-radius: 12px; font-size: .78rem; line-height: 1.6;
  color: var(--text2); background: var(--ivory); border: 1px solid var(--line); font-variant-numeric: tabular-nums; }
.ios-peak-pill b { color: var(--coffee); font-weight: 700; }
.ios-peak-pill b.caramel, .caramel { color: #A85A1F; }
.ios-mini-lbl { font-size: .74rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--text2); text-align: center; }
.ov-kpi-bar { height: 6px; border-radius: 999px; background: #EFE6DA; overflow: hidden; margin-top: 12px; }
.ov-kpi-bar i { display: block; height: 100%; border-radius: 999px; background: var(--accent); animation: tbGrow .7s var(--ease) backwards; transform-origin: left; }
.ov-kpi-bar + .ov-kpi-foot { margin-top: 9px; border-top: 0; padding-top: 0; }

/* ===== Filter: kolom isian jelas terpisah dari latar ===== */
[data-testid="stExpander"] details { background: var(--white); }
[data-testid="stExpander"] summary svg, [data-testid="stExpander"] summary [data-testid="stIconMaterial"] { color: var(--caramel) !important; }
[data-testid="stExpander"] [data-baseweb="select"] > div,
[data-testid="stExpander"] [data-baseweb="input"] > div,
[data-testid="stExpander"] [data-testid="stDateInput"] [data-baseweb="input"] {
  background: #FBF7F1 !important; border: 1.5px solid #D9C8B2 !important; border-radius: 12px !important; min-height: 44px;
}
[data-testid="stExpander"] [data-baseweb="select"] > div:focus-within,
[data-testid="stExpander"] [data-baseweb="input"] > div:focus-within {
  background: #FFFFFF !important; border-color: var(--caramel) !important; box-shadow: 0 0 0 4px rgba(194,112,46,.18) !important;
}
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label { color: var(--coffee) !important; font-weight: 600 !important; }

/* Kolom isian Streamlit versi baru (react-aria) dan lama (baseweb): putih, garis tegas, cincin fokus karamel */
.react-aria-ComboBox > [role="group"],
[data-testid="stDateInputField"],
[data-testid="stTextInputRootElement"],
[data-testid="stNumberInputContainer"] {
  background: #FFFFFF !important; border: 1.5px solid #D9C8B2 !important; border-radius: 12px !important;
  min-height: 44px; transition: border-color .2s, box-shadow .2s;
}
.react-aria-ComboBox > [role="group"]:hover, [data-testid="stDateInputField"]:hover,
[data-testid="stTextInputRootElement"]:hover, [data-testid="stNumberInputContainer"]:hover { border-color: #B99673 !important; }
.react-aria-ComboBox > [role="group"]:focus-within, [data-testid="stDateInputField"]:focus-within,
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within {
  border-color: var(--caramel) !important; box-shadow: 0 0 0 4px rgba(194,112,46,.18) !important;
}
.react-aria-ComboBox input, [data-testid="stTextInputRootElement"] input, [data-testid="stNumberInputContainer"] input,
[data-testid="stTextInputRootElement"] [data-baseweb="base-input"], [data-testid="stNumberInputContainer"] [data-baseweb="base-input"],
[data-testid="stTextInputRootElement"] [data-baseweb="input"] > div {
  background: transparent !important; border: 0 !important; box-shadow: none !important; color: var(--coffee) !important; font-weight: 500 !important;
}
.react-aria-ComboBox input::placeholder, [data-testid="stTextInputRootElement"] input::placeholder { color: #9A8A7B !important; opacity: 1 !important; font-weight: 500 !important; }
.react-aria-ComboBox button svg, [data-testid="stDateInputField"] svg { color: #7A5640 !important; }
[data-tag] button svg { color: #F1C99B !important; fill: #F1C99B !important; }
[data-tag] button:hover svg { color: #FFFFFF !important; fill: #FFFFFF !important; }
[data-testid="stSelectboxVirtualDropdown"] { border-radius: 14px !important; overflow: hidden; box-shadow: 0 18px 40px rgba(53,39,31,.22) !important; border: 1px solid #DFD2C2 !important; }
[data-testid="stSelectboxVirtualDropdown"] [role="listbox"] { border: 0 !important; box-shadow: none !important; border-radius: 0 !important; }
[role="option"][data-focused="true"] { background: #F4E9DA !important; }
[role="option"][data-selected="true"] { background: #F3D9BC !important; font-weight: 600 !important; box-shadow: inset 4px 0 0 var(--caramel); }

/* ===== Tabel hidup (HTML) ===== */
.tb-wrap { border: 1px solid var(--line); border-radius: 16px; overflow: auto; background: var(--white);
  box-shadow: 0 1px 2px rgba(53,39,31,.04); scrollbar-width: thin; scrollbar-color: #D6C5B0 transparent; }
.tb { width: 100%; border-collapse: separate; border-spacing: 0; font-size: .88rem; color: var(--espresso); }
.tb thead th { position: sticky; top: 0; z-index: 2; background: #EFE3D3; color: var(--coffee); text-align: left;
  font-size: .71rem; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; white-space: nowrap;
  padding: 11px 14px; border-bottom: 1.5px solid #D9C8B2; }
.tb, .tb thead, .tb tbody, .tb tr { border: 0 !important; margin: 0 !important; }
.tb th, .tb td { border-left: 0 !important; border-right: 0 !important; border-top: 0 !important; }
.tb th.rk, .tb td.rk { width: 1%; padding-right: 4px; }
.tb-wrap { margin: 2px 0 12px; }
.tb th.num, .tb td.num { text-align: right; font-variant-numeric: tabular-nums; }
.tb tbody td { padding: 10px 14px; border-bottom: 1px solid #F1E9DE; font-weight: 500; vertical-align: middle; white-space: nowrap;
  transition: background .18s; }
.tb tbody tr:last-child td { border-bottom: 0; }
.tb tbody tr:nth-child(even) td { background: #FDFAF6; }
.tb tbody tr { animation: tbIn .4s var(--ease) backwards; }
.tb tbody tr:nth-child(2) { animation-delay: .03s; } .tb tbody tr:nth-child(3) { animation-delay: .06s; }
.tb tbody tr:nth-child(4) { animation-delay: .09s; } .tb tbody tr:nth-child(5) { animation-delay: .12s; }
.tb tbody tr:nth-child(6) { animation-delay: .15s; } .tb tbody tr:nth-child(7) { animation-delay: .18s; }
.tb tbody tr:nth-child(n+8) { animation-delay: .21s; }
.tb tbody tr:hover td { background: #FBEBDC; }
.tb tbody tr:hover td:first-child { box-shadow: inset 4px 0 0 var(--caramel); }
.tb td.utama { font-weight: 600; color: var(--coffee); white-space: normal; min-width: 150px; }
.tb td.kuat { font-weight: 700; color: var(--coffee); }
.tb-rank { display: inline-grid; place-items: center; min-width: 28px; height: 28px; padding: 0 6px; border-radius: 999px;
  font-size: .8rem; font-weight: 700; background: #F1E8DD; color: var(--text2); font-variant-numeric: tabular-nums; }
.tb-rank.r1 { background: #E3A72F; color: #2A1B14; box-shadow: 0 3px 8px rgba(227,167,47,.45); }
.tb-rank.r2 { background: #3B2416; color: #FFF8EE; }
.tb-rank.r3 { background: #C2702E; color: #FFFFFF; }
.tb-pill { display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; border-radius: 999px; font-size: .78rem; font-weight: 600;
  color: var(--c); background: color-mix(in srgb, var(--c) 14%, #FFFFFF); white-space: nowrap; }
.tb-pill::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--c); }
.tb-bar { display: flex; align-items: center; gap: 10px; min-width: 150px; }
.tb-bar span { flex: none; width: 54px; text-align: right; font-weight: 700; color: var(--coffee); font-variant-numeric: tabular-nums; }
.tb-bar i { flex: 1; height: 8px; border-radius: 999px; background: #F1E8DD; overflow: hidden; }
.tb-bar b { display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, #C2702E, #E3A72F);
  transform-origin: left; animation: tbGrow .7s var(--ease) backwards; }
.tb-kosong { padding: 22px; text-align: center; color: var(--text2); font-weight: 500; }
.tb-info { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; font-size: .8rem; font-weight: 500; color: var(--text2); margin: 8px 2px 0; }
.tb-info b { color: var(--coffee); font-weight: 700; }
.kv-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 10px; }
.kv { background: var(--ivory); border: 1px solid var(--line); border-radius: 12px; padding: 10px 13px; }
.kv span { display: block; font-size: .7rem; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; color: var(--text2); }
.kv b { display: block; font-size: .95rem; font-weight: 700; color: var(--coffee); margin-top: 2px; overflow-wrap: anywhere; }
@keyframes tbIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
@keyframes tbGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@media (prefers-reduced-motion: reduce) { .tb tbody tr, .tb-bar b, .ov-kpi-bar i { animation: none !important; } }

/* Tabel bawaan Streamlit (st.dataframe): bingkai membulat dan bayangan */
[data-testid="stDataFrame"] { border-radius: 16px; overflow: hidden; border: 1px solid var(--line-strong);
  box-shadow: 0 6px 18px rgba(53,39,31,.10); transition: box-shadow .25s var(--ease); }
[data-testid="stDataFrame"]:hover { box-shadow: 0 12px 26px rgba(53,39,31,.16); }
[data-testid="stMetric"] { background: var(--white); border-color: var(--line); box-shadow: 0 1px 2px rgba(53,39,31,.05); border-left: 4px solid var(--caramel); }
[data-testid="stMetricLabel"] p { color: var(--text2) !important; }

/* ===== Kartu sebaris selalu sama tinggi ===== */
[data-testid="stHorizontalBlock"]:has(.ov-kpi, .kpi, .icard, [data-testid="stMetric"]) { align-items: stretch !important; }
[data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] :is(.ov-kpi, .kpi, .icard)) > [data-testid="stVerticalBlock"] { height: 100%; }
[data-testid="stElementContainer"]:has(.ov-kpi, .kpi, .icard) { flex: 1 1 auto !important; display: flex !important; flex-direction: column !important; }
[data-testid="stElementContainer"]:has(.ov-kpi, .kpi, .icard) [data-testid="stMarkdown"],
[data-testid="stElementContainer"]:has(.ov-kpi, .kpi, .icard) [data-testid="stMarkdown"] > div,
[data-testid="stElementContainer"]:has(.ov-kpi, .kpi, .icard) [data-testid="stMarkdownContainer"] {
  flex: 1 1 auto !important; display: flex !important; flex-direction: column !important; align-items: stretch !important;
  height: auto !important; margin-bottom: 0 !important; }
.ov-kpi, .kpi, .icard { flex: 1 1 auto !important; height: auto !important; box-sizing: border-box; }
.ov-kpi { min-height: 176px; }
.kpi { min-height: 160px; }
.icard { min-height: 112px; }
.ov-kpi > div:last-child, .ov-kpi-foot { margin-top: auto; }
.ov-kpi-val, .kpi-val { overflow-wrap: break-word; }
.ov-kpi-val.sm, .kpi.txt .kpi-val, .icard-b { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; }
.ov-kpi-val.sm { min-height: 2.5em; line-height: 1.25; }
.ov-kpi-sub, .kpi-sub, .icard-d { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; }
.ov-kpi-sub { display: flex; max-height: 3em; }
.ov-kpi-foot { align-items: center; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] > [data-testid="stMetric"]) { height: 100%; }
[data-testid="stElementContainer"]:has(> [data-testid="stMetric"]) { flex: 1 1 auto !important; }
[data-testid="stMetric"] { height: 100%; box-sizing: border-box; min-height: 92px; border-color: #D9C8B2 !important; border-left: 5px solid var(--caramel) !important;
  box-shadow: 0 1px 2px rgba(53,39,31,.06), 0 8px 20px rgba(53,39,31,.10) !important; transition: transform .2s var(--ease), box-shadow .2s; }
[data-testid="stMetric"]:hover { transform: translateY(-2px); box-shadow: 0 2px 6px rgba(53,39,31,.08), 0 14px 28px rgba(53,39,31,.16) !important; }

/* Kotak grafik/tabel yang berjajar: kotak terakhir di tiap kolom mengisi sisa tinggi baris */
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:last-child:has(> [class*="st-key-card_"]) {
  flex: 1 1 auto !important; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:last-child > [class*="st-key-card_"] {
  flex: 1 1 auto !important; height: auto !important; justify-content: flex-start !important; }

[class*="st-key-card_"] > [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"]) { flex: 0 0 auto !important; }

[class*="st-key-card_"] .tb-wrap { margin-top: 12px; }

/* ===== Kotak berbingkai: putih, terangkat dari latar ===== */
[class*="st-key-kotak_"] { background: var(--white) !important; border: 1px solid #D9C8B2 !important; border-radius: 18px !important;
  box-shadow: var(--shadow) !important; padding: 18px 20px !important; }
[class*="st-key-kotak_"] [data-testid="stExpander"] { box-shadow: none; border-color: #D9C8B2 !important; }
[class*="st-key-kotak_"] [data-testid="stExpander"] details { background: #FBF6EE; }
[class*="st-key-kotak_"] [data-testid="stExpander"] summary { background: #F3E8D8; font-weight: 600; color: var(--coffee); }
[class*="st-key-kotak_"] [data-testid="stExpander"] summary:hover { background: #EEDFC9; }
.st-key-kotak_dd_rincian { border-left: 5px solid var(--caramel) !important; background: #FFFCF7 !important; }
.kv { background: #FBF1E3; border-color: #E6D3BA; }
[data-testid="stCaptionContainer"] p { color: var(--text2) !important; }


/* ===== Tema bersih: latar terang, garis tipis, bayangan lembut ===== */
:root {
  --ivory: #FAF8F5; --line: #ECE6DD; --line-strong: #DDD3C6; --r: 20px; --r-sm: 12px;
  --shadow: 0 1px 2px rgba(42,27,20,.04), 0 6px 20px rgba(42,27,20,.06);
  --shadow-up: 0 2px 4px rgba(42,27,20,.05), 0 14px 30px rgba(42,27,20,.10);
}
.stApp { background: var(--ivory); }
.st-key-header { background: #2A1B14; border: 0; border-radius: 24px; padding: 26px 30px; box-shadow: var(--shadow); }
.st-key-header::before { background: radial-gradient(circle at 92% 0%, rgba(194,112,46,.28), transparent 52%); }
.sb-title { font-size: 2rem; letter-spacing: -.02em; }

/* Tab utama: selebar halaman, tiap tab sama lebar */
.st-key-navbar { margin: 4px 0 18px; }
.st-key-navbar [data-testid="stHorizontalBlock"] { display: flex !important; width: 100% !important; gap: 4px !important; padding: 5px;
  border-radius: 16px; background: rgba(239,234,226,.92); border: 1px solid var(--line); box-shadow: none; backdrop-filter: blur(14px); }
.st-key-navbar [data-testid="stColumn"] { flex: 1 1 0 !important; width: auto !important; min-width: 0 !important; }
.st-key-navbar [data-testid="stColumn"] *, .st-key-navbar .stButton { width: 100% !important; }
.st-key-navbar [data-testid="stColumn"] button * { width: auto !important; }
.st-key-navbar button { width: 100% !important; justify-content: center !important; border-radius: 12px !important; padding: .6rem .6rem !important; }
.st-key-navbar button:hover { background: rgba(255,255,255,.75) !important; }
[class*="st-key-navon_"] button { box-shadow: 0 4px 12px rgba(42,27,20,.28) !important; }
[class*="st-key-navon_"] button:hover { background: var(--coffee) !important; }
.stTabs [data-baseweb="tab-list"] { gap: 4px; padding: 5px; border: 1px solid var(--line); border-radius: 14px; background: #EFEAE2; }
.stTabs [data-baseweb="tab"] { flex: 1 1 0; justify-content: center; border-radius: 10px; padding: .55rem 1rem; }
.stTabs [data-baseweb="tab"][aria-selected="true"] { background: var(--white); color: var(--coffee); font-weight: 600; box-shadow: 0 1px 3px rgba(42,27,20,.14); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }
[data-testid="stTabs"] [role="tablist"] { display: flex; gap: 4px; padding: 5px; border: 1px solid var(--line); border-radius: 14px; background: #EFEAE2; }
[data-testid="stTabs"] [role="tab"] { flex: 1 1 0; justify-content: center; text-align: center; border-radius: 10px; padding: .55rem 1rem;
  color: var(--muted); font-weight: 500; border: 0 !important; transition: background .2s, color .2s; }
[data-testid="stTabs"] [role="tab"] p { font-weight: inherit; color: inherit; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"], [data-testid="stTabs"] [role="tab"][data-selected="true"] {
  background: var(--white); color: var(--coffee); font-weight: 600; box-shadow: 0 1px 3px rgba(42,27,20,.14); }
[data-testid="stTabs"] [role="tablist"] > :not([role="tab"]), [data-testid="stTabs"] [role="tablist"]::after,
[data-testid="stTabs"] [role="tab"]::after, [data-testid="stTabs"] [role="tab"]::before { display: none !important; }
[data-testid="stTabs"] .react-aria-SelectionIndicator { display: none !important; }
[data-testid="stPopoverBody"], [data-testid="stPopoverBody"] div, [data-testid="stPopoverBody"] p, [data-testid="stPopoverBody"] label,
[data-testid="stPopoverBody"] input, [data-testid="stPopoverBody"] button { font-family: var(--font) !important; }
[data-testid="stPopoverBody"] .ios-box-head { margin-bottom: 8px; }

/* Kartu: tanpa garis tebal di sisi, penanda warna jadi titik kecil */
[class*="st-key-card_"], .kpi, .ov-kpi, .icard { border-color: var(--line); border-radius: var(--r); box-shadow: var(--shadow); }
[class*="st-key-card_"] { padding: 22px 24px !important; }
.kpi::before, .ov-kpi::before { display: none; }
.kpi, .ov-kpi { padding: 20px 22px; }
.kpi:hover, .ov-kpi:hover, .icard:hover { transform: translateY(-1px); box-shadow: var(--shadow-up); }
.ov-kpi-title::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); flex: none; }
.kpi-lbl, .ov-kpi-title, .icard-t, [data-testid="stMetricLabel"] p { font-size: .72rem !important; letter-spacing: .06em; font-weight: 600 !important; color: var(--muted) !important; }
.kpi-val, .ov-kpi-val { letter-spacing: -.02em; }
.kpi-ico, .icard-ico { border-radius: 12px; }
.kpi.featured { background: #2A1B14; border-color: #2A1B14; }
.kpi.featured .kpi-lbl { color: #E8C9A6 !important; }
.ov-kpi-bar { height: 5px; background: #F1ECE4; }
.sec-title { font-size: 1.18rem; letter-spacing: -.01em; }
.sec-title:not(:empty)::before { width: 4px; }
.callout { border-radius: 14px; border-left-width: 1px; border-color: var(--line); background: var(--white); box-shadow: var(--shadow); }
.ios-banner { background: #2A1B14; border-radius: var(--r); box-shadow: var(--shadow); padding: 20px 24px; }
.ios-banner-title { margin-top: 0; letter-spacing: -.01em; }
.ios-pill { background: rgba(255,255,255,.12); color: #FFF8EE; border: 1px solid rgba(255,255,255,.18); font-weight: 500; }
.ios-peak-pill { background: #FAF8F5; border-color: var(--line); }

[data-testid="stMetric"] { border: 1px solid var(--line) !important; border-left: 1px solid var(--line) !important; border-radius: 18px;
  padding: 16px 18px; box-shadow: var(--shadow) !important; }
[data-testid="stMetric"]:hover { transform: translateY(-1px); box-shadow: var(--shadow-up) !important; }
[data-testid="stMetricValue"] { letter-spacing: -.02em; }

/* Kolom isian & tombol: tinggi sama, garis tipis */
.react-aria-ComboBox > [role="group"], [data-testid="stDateInputField"], [data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"],
[data-testid="stExpander"] [data-baseweb="select"] > div, [data-testid="stExpander"] [data-baseweb="input"] > div {
  border-width: 1px !important; border-color: var(--line-strong) !important; border-radius: 12px !important; background: #FFFFFF !important; }
.react-aria-ComboBox > [role="group"]:focus-within, [data-testid="stDateInputField"]:focus-within,
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within {
  border-color: var(--caramel) !important; box-shadow: 0 0 0 3px rgba(194,112,46,.16) !important; }
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label { font-size: .8rem !important; font-weight: 500 !important; color: var(--text2) !important; }
.stButton > button, .stDownloadButton > button, [data-testid="stPopover"] button {
  min-height: 44px; border-radius: 12px !important; border: 1px solid var(--line-strong) !important; background: var(--white) !important;
  color: var(--coffee) !important; font-weight: 500 !important; box-shadow: none; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stPopover"] button:hover {
  border-color: var(--caramel) !important; background: #FDF6EE !important; transform: none; box-shadow: 0 4px 12px rgba(42,27,20,.08); }
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] { background: var(--coffee) !important; border-color: var(--coffee) !important; color: #FFF8EE !important; }
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover { background: var(--espresso) !important; }
.st-key-navbar button, .st-key-navbar button:hover { border: 0 !important; min-height: 0; box-shadow: none; }
.st-key-navbar button { background: transparent !important; color: var(--muted) !important; }
[class*="st-key-navon_"] button, [class*="st-key-navon_"] button:hover { background: var(--coffee) !important; color: #FFF8EE !important; }
.st-key-btn_unggah button { border: 0 !important; background: var(--caramel) !important; }
.stDownloadButton > button { background: var(--coffee) !important; border-color: var(--coffee) !important; color: #FFF8EE !important; }
.stDownloadButton > button p, .stDownloadButton > button span { color: #FFF8EE !important; }
.stDownloadButton > button:hover { background: #A85A1F !important; border-color: #A85A1F !important; }
[data-testid="stPopover"] button [data-testid="stIconMaterial"]:first-child { color: var(--caramel); }
[data-testid="stPopoverBody"] { min-width: min(560px, 92vw); border-radius: 20px !important; border: 1px solid var(--line) !important;
  box-shadow: 0 24px 60px rgba(42,27,20,.20) !important; padding: 20px 22px !important; background: var(--white) !important; }
[data-testid="stExpander"] { border-color: var(--line) !important; box-shadow: var(--shadow); border-radius: 18px !important; }
[data-testid="stExpander"] summary { background: var(--white); }
[data-testid="stExpander"] summary:hover { background: #FAF6F0; }
[data-testid="stAlert"] { border-radius: 14px; }
[data-testid="stFileUploaderDropzone"] { background: var(--white); border-color: var(--line-strong); border-radius: 18px; }

/* Tabel: kepala terang, garis halus */
.tb-wrap { border-color: var(--line); border-radius: 16px; box-shadow: none; }
.tb thead th { background: #FAF6F0; color: var(--muted); font-weight: 600; border-bottom: 1px solid var(--line); padding: 12px 16px; }
.tb tbody td { padding: 12px 16px; border-bottom-color: #F3EEE7; }
.tb tbody tr:nth-child(even) td { background: #FFFFFF; }
.tb tbody tr:hover td { background: #FCF3E8; }
.tb tbody tr:hover td:first-child { box-shadow: inset 3px 0 0 var(--caramel); }
.tb-bar i { height: 6px; background: #F1ECE4; }
[data-testid="stDataFrame"] { border-color: var(--line); box-shadow: none; }
[data-testid="stDataFrame"]:hover { box-shadow: var(--shadow); }

/* Kotak & Detail Data */
[class*="st-key-kotak_"] { border-color: var(--line) !important; border-radius: var(--r) !important; padding: 22px 24px !important; }
.st-key-kotak_dd_rincian { border-left: 1px solid var(--line) !important; background: var(--white) !important; }
.st-key-dd_bar { background: var(--white); border: 1px solid var(--line); border-radius: var(--r); padding: 16px 18px; box-shadow: var(--shadow); }
.st-key-dd_bar [data-testid="stPopover"], .st-key-dd_bar [data-testid="stPopover"] > div { width: 100%; }
.st-key-dd_bar [data-testid="stColumn"], .st-key-dd_aksi [data-testid="stColumn"] { justify-content: flex-end !important; }
.st-key-dd_bar [data-testid="stColumn"] > [data-testid="stVerticalBlock"], .st-key-dd_bar [data-testid="stColumn"] [data-testid="stElementContainer"],
.st-key-dd_aksi [data-testid="stColumn"] > [data-testid="stVerticalBlock"], .st-key-dd_aksi [data-testid="stColumn"] [data-testid="stElementContainer"],
.st-key-dd_aksi [data-testid="stMarkdownContainer"] { flex: 0 0 auto !important; }
.st-key-dd_aksi [data-testid="stColumn"] { justify-content: center !important; }
.st-key-dd_aksi [data-testid="stMarkdownContainer"] p { margin: 0; }
.dd-info { display: flex; align-items: center; gap: 10px; font-size: .86rem; font-weight: 500; color: var(--text2); line-height: 1.45; }
.dd-info i { flex: none; display: grid; place-items: center; width: 22px; height: 22px; border-radius: 50%; font-style: normal;
  font-size: .78rem; font-weight: 700; background: #FBEBDC; color: #A85A1F; }
.dd-info b { color: var(--coffee); font-weight: 600; }
.kv-grid { display: flex; flex-wrap: wrap; gap: 10px; }
.kv { flex: 1 1 150px; min-width: 0; background: #FAF8F5; border: 1px solid var(--line); border-radius: 14px; padding: 12px 14px; }
.kv span { font-size: .68rem; font-weight: 600; color: var(--muted); }
.kv b { font-weight: 600; margin-top: 3px; }
.kv.on { background: #FBEBDC; border-color: #F0D5B8; }
.kv.on b { color: #A85A1F; font-weight: 700; }

@media (max-width: 1100px) {
  [data-testid="stMainBlockContainer"], .block-container { padding: 2.2rem 1.2rem 3rem; }
  .sb-title { font-size: 1.85rem; }
}
@media (max-width: 900px) {
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: .9rem; }
  [data-testid="stColumn"] { min-width: calc(50% - 1rem) !important; flex: 1 1 calc(50% - 1rem) !important; }
  .st-key-navbar [data-testid="stHorizontalBlock"] { max-width: 100%; overflow-x: auto; }
  .st-key-navbar [data-testid="stColumn"] { min-width: 0 !important; flex: 0 0 auto !important; }
  .sb-side { align-items: flex-start; }
  .st-key-header { padding: 18px 20px; }
}
@media (max-width: 640px) {
  [data-testid="stColumn"] { min-width: 100% !important; }
  .st-key-navbar [data-testid="stColumn"] { min-width: 0 !important; }
  .st-key-navbar button { padding: .48rem .85rem !important; font-size: .86rem !important; }
  .sb-title { font-size: 1.6rem; } .kpi { min-height: 0; } .kpi-val, .kpi.featured .kpi-val { font-size: 1.65rem; }
  .sec-title {
    display: flex; align-items: center;
    font-size: 1.15rem; font-weight: 600; color: var(--coffee);
    letter-spacing: .005em; line-height: 1.35;
  }
  .ov-mini-grid { grid-template-columns: 1fr; }
}

/* ===== Tema v6: huruf lebih ringan, jarak judul lega, tab putih lembut ===== */
.stApp b, .stApp strong, .tb b, .tb strong { font-weight: 600; }
.stApp .sb-title, .stApp .sec-title, .stApp .ios-box-head, .stApp .chart-head, .stApp .kpi-val, .stApp .ov-kpi-val, .stApp .ios-banner-title, .stApp .hasil-t,
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] div, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 {
  font-family: var(--font-display) !important; letter-spacing: -.015em; }
.sb-title { font-weight: 700; }
.sec { margin: 34px 0 16px; }
.sec-title { font-size: 1.18rem; font-weight: 700; }
.sec-sub, .sec.big .sec-sub { margin-top: 8px; font-size: .9rem; }
.ios-box-head, .chart-head { font-size: 1.02rem; font-weight: 700; line-height: 1.35; padding-top: 2px; }
.ios-box-sub { font-weight: 400; font-size: .84rem; line-height: 1.5; margin-top: 5px; margin-bottom: 12px; }
.chart-fact { font-weight: 400; margin-top: 8px; margin-bottom: 6px; line-height: 1.5; }
.chart-fact b, .ios-peak-pill b { font-weight: 600; }
.kpi-val, .ov-kpi-val { font-weight: 700; }
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] div { font-weight: 600; }
.kpi-lbl, .ov-kpi-title, .icard-t, .ios-mini-lbl, .ios-eyebrow { font-weight: 500; }
.ov-mini-val { font-weight: 600; } .ov-mini-top { font-weight: 500; } .ov-mini-pct { font-weight: 600; }
.tb th { font-weight: 500; } .tb td { font-weight: 400; } .tb-pill, .tb-rank { font-weight: 500; }
.stApp label p, [data-testid="stWidgetLabel"] p { font-weight: 500; }
.stApp button p, .stApp button { font-weight: 500; }

/* Kartu: isi mulai dari atas, tidak direnggangkan */
[class*="st-key-card_"], [class*="st-key-card_"] > [data-testid="stVerticalBlock"] { justify-content: flex-start !important; }
/* Kartu komposisi: donat berada di tengah antara judul dan kotak ringkas */
[class*="st-key-card_"]:has(.pay-list) > [data-testid="stLayoutWrapper"],
[class*="st-key-card_"]:has(.pay-list) > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] { margin-top: auto; margin-bottom: auto; }
[class*="st-key-card_"]:has(.pay-list) .ov-mini-grid { margin: 0; }
.ios-mini-lbl { margin-bottom: -4px; }

/* Pilihan Jumlah Terjual / Total Omzet: berdampingan kiri-kanan */
.st-key-ov_rank_mode [role="radiogroup"] { display: flex; flex-direction: row !important; flex-wrap: nowrap !important; justify-content: flex-end;
  gap: 3px; padding: 4px; margin-left: auto; width: fit-content; border-radius: 12px; background: #F6F5F3; border: 1px solid var(--line); }
.st-key-ov_rank_mode [role="radiogroup"] label { margin: 0 !important; padding: 6px 11px !important; border-radius: 9px; white-space: nowrap; cursor: pointer;
  transition: background .2s; }
.st-key-ov_rank_mode [role="radiogroup"] label > div:first-child { display: none !important; }
.st-key-ov_rank_mode [role="radiogroup"] label > div > div:first-child:not([data-testid]) { display: none !important; }
.st-key-ov_rank_mode [role="radiogroup"] label[data-selected="true"] { background: var(--coffee); }
.st-key-ov_rank_mode [role="radiogroup"] label[data-selected="true"] p { color: #FFF8EE; }
.st-key-ov_rank_mode [role="radiogroup"] label > div { gap: 0; }
.ios-box-sub.rapat { margin-top: -14px; }
[class*="st-key-card_"] .tb th, [class*="st-key-card_"] .tb td { padding-left: 8px; padding-right: 8px; }
[class*="st-key-card_"] .tb th:first-child, [class*="st-key-card_"] .tb td:first-child { padding-left: 16px; }
[class*="st-key-card_"] .tb-bar { min-width: 76px; gap: 6px; }
[class*="st-key-card_"] .tb td.utama { min-width: 104px; }
[class*="st-key-card_"] .tb th:last-child, [class*="st-key-card_"] .tb td:last-child { padding-right: 14px; } [class*="st-key-card_"] .tb-bar span { width: 42px; }
[class*="st-key-card_"] .tb-pill { padding: 3px 8px; }
.tb-bar { min-width: 104px; gap: 8px; } .tb-bar span { width: 46px; }
.tb td.utama { min-width: 120px; }
.st-key-ov_rank_mode [role="radiogroup"] label p { font-size: .8rem; font-weight: 500; color: var(--muted); white-space: nowrap; }
.st-key-ov_rank_mode [role="radiogroup"] label:has(input:checked) { background: var(--coffee); }
.st-key-ov_rank_mode [role="radiogroup"] label:has(input:checked) p { color: #FFF8EE; }
.st-key-ov_rank_mode, .st-key-ov_rank_mode > div { width: 100%; display: flex; justify-content: flex-end; }

/* Latar tab: putih lembut, bukan krem */
.st-key-navbar [data-testid="stHorizontalBlock"] { background: #F6F5F3; border-color: #E9E7E3; }
.stTabs [data-baseweb="tab-list"], [data-testid="stTabs"] [role="tablist"] { background: #F6F5F3; border-color: #E9E7E3; }
[data-testid="stTabs"] [role="tab"] { font-weight: 500; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"], [data-testid="stTabs"] [role="tab"][data-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"] { font-weight: 600; box-shadow: 0 1px 2px rgba(42,27,20,.10), 0 0 0 1px #E9E7E3; }

/* ===== v7: kartu tanpa garis progress, kartu Komposisi ala referensi ===== */
.ov-kpi-bar { display: none !important; }
.ov-kpi-foot { margin-top: 14px; padding-top: 11px; border-top: 1px solid var(--line); }
.sec-badge { display: inline-flex; align-items: center; margin-left: 4px; padding: 3px 10px; border-radius: 999px; font-size: .74rem; font-weight: 600;
  letter-spacing: 0; color: #A85A1F; background: #F7EDE2; font-family: var(--font) !important; }
.pay-list { display: flex; flex-direction: column; gap: 8px; }
.pay-row { display: flex; align-items: center; gap: 11px; padding: 9px 13px; border-radius: 12px; background: #FAF8F5; border: 1px solid var(--line); }
.pay-dot { width: 11px; height: 11px; border-radius: 50%; flex: none; }
.pay-nama { flex: 1; min-width: 0; display: flex; flex-direction: column; line-height: 1.35; }
.pay-nama span { font-size: .84rem; font-weight: 600; color: var(--coffee); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.pay-nama small { font-size: .74rem; color: var(--text2); }
.pay-pct { font-size: .92rem; font-weight: 700; color: var(--coffee); font-variant-numeric: tabular-nums; }
.pay-sep { display: flex; justify-content: space-between; align-items: center; margin-top: 4px; padding-top: 14px; border-top: 1px solid var(--line);
  font-size: .74rem; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; color: var(--text2); }
.pay-sep span:last-child { letter-spacing: 0; text-transform: none; font-weight: 500; }
[class*="st-key-card_"]:has(.pay-list) .ov-mini-grid { margin: 0 0 16px; }

/* ===== v8: kartu Komposisi mengisi tinggi kartu, jarak atas-bawah seimbang ===== */
[class*="st-key-card_"]:has(.pay-list) > [data-testid="stLayoutWrapper"],
[class*="st-key-card_"]:has(.pay-list) > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] {
  flex: 1 1 auto !important; display: flex !important; margin: 10px 0 8px !important; }
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .pay-list) { align-items: stretch !important; }
[class*="st-key-card_"] [data-testid="stColumn"]:has(.pay-list) > [data-testid="stVerticalBlock"], [class*="st-key-card_"] [data-testid="stColumn"]:has(.pay-list) [data-testid="stElementContainer"],
[class*="st-key-card_"] [data-testid="stColumn"]:has(.pay-list) [data-testid="stMarkdown"], [class*="st-key-card_"] [data-testid="stColumn"]:has(.pay-list) [data-testid="stMarkdown"] > div, [class*="st-key-card_"] [data-testid="stColumn"]:has(.pay-list) [data-testid="stMarkdownContainer"] { display: flex !important; flex-direction: column !important;
  flex: 1 1 auto !important; height: auto !important; margin: 0 !important; }
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .pay-list) > [data-testid="stColumn"]:not(:has(.pay-list)) > [data-testid="stVerticalBlock"] {
  height: 100%; justify-content: center !important; }
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .pay-list) > [data-testid="stColumn"]:not(:has(.pay-list)) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
  flex: 0 0 auto !important; height: auto !important; }
.pay-list { flex: 1 1 auto; justify-content: center; gap: 10px; }
.pay-row { flex: 1 1 0; min-height: 54px; max-height: 84px; padding: 9px 14px; }
.pay-sep { margin-top: 0; padding-top: 16px; }

/* ===== v9: posisi KPI konsisten, isi lega, jarak tipe pesanan ===== */
[data-testid="stHorizontalBlock"]:has(.ov-kpi) > [data-testid="stColumn"] > [data-testid="stVerticalBlock"],
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(.ov-kpi) {
  display: flex !important; flex-direction: column !important; flex: 1 1 auto !important;
  align-self: stretch !important; width: 100%; }
.ov-kpi { padding: 24px !important; min-height: 268px; justify-content: flex-start; gap: 18px; }
.ov-kpi > div:first-child { display: grid; grid-template-rows: minmax(38px, auto) minmax(54px, auto) minmax(40px, auto); gap: 12px; }
.ov-kpi-head { align-items: flex-start; }
.ov-kpi-title { line-height: 1.55; align-items: flex-start; }
.ov-kpi-title::before { margin-top: 5px; }
.ov-tip { flex: none; margin-top: 1px; }
.ov-kpi-val, .ov-kpi-val.sm { margin: 0; min-height: 54px; line-height: 1.35; display: block;
  overflow: visible; -webkit-line-clamp: unset; }
.ov-kpi-sub { line-height: 1.6; align-content: flex-start; max-height: none; overflow: visible; }
.ov-kpi > div:last-child { margin-top: auto; }
.ov-kpi-foot { margin: 0; padding-top: 14px; min-height: 68px; box-sizing: border-box; line-height: 1.6; align-items: flex-start; }
.ov-kpi-foot span, .ov-kpi-foot b { flex: 1; min-width: 0; }
.rank-sub { font-size: clamp(.68rem, 1vw, .8rem); font-weight: 400; color: var(--text2); line-height: 1.5; white-space: nowrap; }
.st-key-ov_rank_mode [role="radiogroup"] label { padding: 6px 8px !important; }
.st-key-ov_rank_mode [role="radiogroup"] label p { font-size: .74rem; }
[class*="st-key-card_"]:has(.pay-list) { padding-bottom: 28px !important; }
.pay-sep { margin-top: 16px; gap: 12px; line-height: 1.6; flex-wrap: wrap; }
.pay-period { font-size: .74rem; color: var(--text2); line-height: 1.6; margin-top: 4px; }
[class*="st-key-card_"]:has(.pay-list) .tipe-grid { margin: 8px 0 24px !important; gap: 12px; }
.tipe-grid .ov-mini-box { padding: 16px 14px; gap: 8px; min-height: 110px; }
.tipe-grid .ov-mini-top { gap: 8px; flex-wrap: wrap; line-height: 1.5; }
.tipe-grid .ov-mini-val, .tipe-grid .ov-mini-sub { margin: 0; line-height: 1.5; }

/* v10: KPI padat tetapi sejajar; tabel proyeksi utuh */
.ov-kpi { min-height: 224px; padding: 22px !important; gap: 12px; }
.ov-kpi > div:first-child { grid-template-rows: minmax(30px, auto) minmax(44px, auto) minmax(32px, auto); gap: 8px; }
.ov-kpi-val, .ov-kpi-val.sm { min-height: 44px; }
.ov-kpi-foot { min-height: 60px; padding-top: 10px; }
.rank-sub { margin-top: 5px; margin-bottom: 12px; }
.st-key-rank_header { gap: 8px !important; }
.st-key-rank_header > [data-testid="stVerticalBlock"] { gap: 8px !important; }
.tb-wrap.tb-full { max-height: none !important; height: auto !important; overflow: visible !important; }
.tb-full .tb { width: 100%; min-width: 0 !important; table-layout: fixed; }
[class*="st-key-card_"] .tb-full .tb th, [class*="st-key-card_"] .tb-full .tb td {
  min-width: 0 !important; padding: 12px 8px !important; white-space: normal !important; overflow-wrap: anywhere; }
.tb-full .tb-pill { white-space: normal; max-width: 100%; box-sizing: border-box; }
.tb-full .tb th { position: static; line-height: 1.5; }
.tb-full .tb tbody tr { animation: none !important; transform: none !important; }

/* v11: judul dan pilihan peringkat berada pada baris yang sama */
.st-key-rank_header { container-type: inline-size; }
.st-key-rank_header [data-testid="stHorizontalBlock"] { align-items: flex-start !important; }
.st-key-rank_header .ios-box-head { font-size: clamp(.66rem, 3.2cqw, 1.02rem); white-space: nowrap; line-height: 1.5; padding-top: 6px; }
.st-key-rank_header .st-key-ov_rank_mode [role="radiogroup"] { padding: 3px; gap: 2px; }
.st-key-rank_header .st-key-ov_rank_mode [role="radiogroup"] label { padding: 6px 5px !important; }
.st-key-rank_header .st-key-ov_rank_mode [role="radiogroup"] label p { font-size: clamp(.58rem, 2.5cqw, .74rem); }

/* ---------- v16: insight di luar kartu grafik (kotak sendiri di bawahnya) ---------- */
.callout.in-card, .callout.luar {
  align-items: flex-start; gap: 10px; padding: 13px 16px;
  border: 1px solid var(--line); border-radius: 14px;
  font-size: .86rem; font-weight: 400; line-height: 1.55; color: var(--text2);
}
.callout.in-card { margin: 6px 0 14px; background: #FAF7F2; box-shadow: none; }
.callout.luar { margin: 0 0 6px; background: var(--white); box-shadow: var(--shadow); height: 100%; box-sizing: border-box; }
.callout.in-card svg, .callout.luar svg { margin-top: 2px; }
.callout.in-card b, .callout.luar b { font-weight: 600; color: var(--coffee); }
[class*="st-key-card_"] > [data-testid="stElementContainer"]:has(.callout.in-card) { margin-top: auto; }
/* v17: tinggi alami baris mengikuti insight terpanjang, tanpa tinggi maksimum.
   Selektor anak langsung tidak menyentuh kolom/filter di dalam kartu grafik. */
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] .callout.luar) {
  align-items: stretch !important;
}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .callout.luar) {
  display: flex !important; flex-direction: column !important; flex: 1 1 auto !important;
  height: auto !important; min-height: 0;
}
/* Kartu grafik tetap memakai tinggi aslinya; hanya kotak insight yang meregang. */
[data-testid="stColumn"] > [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .callout.luar) > [data-testid="stLayoutWrapper"] {
  flex: 0 0 auto !important;
}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.callout.luar) {
  flex: 1 0 auto !important;
}
[data-testid="stElementContainer"]:has(.callout.luar) { margin-top: -12px; }
[data-testid="stElementContainer"]:has(.callout.luar),
[data-testid="stElementContainer"]:has(.callout.luar) :is([data-testid="stMarkdown"], [data-testid="stMarkdown"] > div, [data-testid="stMarkdownContainer"]) {
  display: flex !important; flex-direction: column !important; align-items: stretch !important;
  flex: 1 0 auto !important; margin-bottom: 0 !important;
}
.callout.luar {
  display: flex; flex-direction: row; align-items: center; flex: 1 0 auto;
  min-height: 5.5rem; height: auto; max-height: none; margin: 0;
  box-sizing: border-box; overflow: visible;
}
.callout.luar > div { min-width: 0; overflow-wrap: anywhere; }
.callout.luar svg { flex: 0 0 auto; margin-top: 0; }
@media (max-width: 768px) {
  .callout.in-card, .callout.luar { font-size: .875rem; line-height: 1.6; padding: .75rem; }
  .callout.luar { min-height: 0; }
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.callout.luar) { margin-bottom: 12px !important; }
}

/* v18: tabel ringkas, nama menu utuh; gulir hanya di tabel pada layar sempit. */
.tb-wrap:not(.tb-full) { max-width: 100%; min-width: 0; }
.tb-wrap:not(.tb-full) .tb { table-layout: auto; font-size: .82rem; line-height: 1.5; }
.tb-wrap:not(.tb-full) .tb th { font-size: .7rem; letter-spacing: .035em; }
.tb-wrap:not(.tb-full) .tb td.utama { white-space: nowrap; min-width: 12rem; font-weight: 500; }
.tb-wrap:not(.tb-full) .tb td.num { white-space: nowrap; font-weight: 400; }
.tb-wrap:not(.tb-full) .tb td.kuat { font-weight: 600; }
.tb-wrap:not(.tb-full) .tb-bar { min-width: 5.8rem; gap: .5rem; }
.tb-wrap:not(.tb-full) .tb-bar span { width: auto; min-width: 3.2rem; font-weight: 500; }
.tb-wrap:not(.tb-full) .tb-bar i { min-width: 1.8rem; }
.tb-wrap:not(.tb-full) .tb th, .tb-wrap:not(.tb-full) .tb td { padding: .7rem .65rem; }
.tb-wrap:not(.tb-full) .tb-pill { font-weight: 400; white-space: nowrap; }
@media (max-width: 768px) {
  /* Hanya baris berinsight langsung: filter dan kolom di dalam grafik tidak berubah. */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] .callout.luar) {
    flex-direction: column !important; gap: 1rem !important;
  }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] .callout.luar) > [data-testid="stColumn"] {
    width: 100% !important; flex: 1 1 auto !important; min-width: 0 !important;
  }
  .tb-wrap:not(.tb-full) .tb { font-size: .8rem; }
  .tb-wrap:not(.tb-full) .tb th, .tb-wrap:not(.tb-full) .tb td { padding: .6rem; }
}

/* Navigasi utama v14: target tab Streamlit langsung, tidak bergantung pada key container.
   Tab di dalam tabpanel (misalnya Riwayat unggahan) tetap memakai gaya sebelumnya. */
:root { --ivory: #F6F4F1; --nav-surface: #E7E1DA; --nav-border: #D6CCC1; --nav-active: #3B2416; --nav-ink: #5A4636; }
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) {
  display: flex !important; flex-wrap: nowrap !important; box-sizing: border-box;
  width: 100%; gap: 6px !important; padding: 7px !important; margin-bottom: 20px;
  border-radius: 999px !important; background: var(--nav-surface) !important;
  border: 1px solid var(--nav-border) !important;
  box-shadow: inset 0 1px 2px rgba(255,255,255,.75), 0 5px 14px rgba(59,36,22,.07) !important;
  overflow-x: auto; scrollbar-width: thin;
}
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"] {
  flex: 1 1 0 !important; min-width: 0; white-space: nowrap !important;
  justify-content: center; min-height: 46px; padding: 10px 14px !important;
  background: transparent !important; color: var(--nav-ink) !important;
  border: 1px solid transparent !important; border-radius: 999px !important;
  font-weight: 500 !important; box-shadow: none !important;
  transition: background-color .15s, color .15s, box-shadow .15s;
}
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"] p { color: inherit !important; font-weight: inherit !important; }
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"]:hover { background: rgba(255,255,255,.45) !important; }
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"][aria-selected="true"],
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"][data-selected="true"] {
  background: var(--nav-active) !important; color: #FFF8EE !important;
  border-color: #503522 !important; font-weight: 600 !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.16), 0 3px 8px rgba(59,36,22,.24) !important;
}
:is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"]:focus-visible { outline: 2px solid var(--caramel); outline-offset: -3px; }
.ov-kpi-foot-date { column-gap: 8px; }
.ov-kpi-foot-date span { flex: 1 1 auto; }
.ov-kpi-foot-date b { flex: 0 0 auto; white-space: nowrap; overflow-wrap: normal; font-size: .78rem; }
@media (max-width: 640px) {
  :is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"] { flex: 0 0 auto !important; min-width: 110px; padding: 10px 12px !important; }
  .ov-kpi-foot-date b { font-size: .76rem; }
}
@media (prefers-reduced-motion: reduce) { :is([data-testid="stTabs"], .stTabs) [role="tablist"]:not([role="tabpanel"] *) > [role="tab"] { transition: none; } }

/* ===== v19: responsif di semua halaman (HP, tablet, laptop) =====
   Prinsip: kata/angka tidak pernah terpotong per huruf; yang tidak muat disusun ke bawah
   atau digulir di dalam kotaknya sendiri, bukan dipersempit. */
.tb th, .tb td, .tb-pill, .pay-nama small, .pay-pct, .ov-mini-val, .ov-mini-sub, .ov-mini-top span,
.kv b, .ov-kpi-foot b, .ios-pill, .sec-badge, .detail-filter { overflow-wrap: normal; word-break: normal; }
.ov-kpi-val { overflow-wrap: break-word; }

/* Tabel: isi sel satu baris; bila layar lebih sempit dari tabel, hanya tabel yang digulir ke samping. */
.tb-wrap { max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: thin; overscroll-behavior-x: contain; }
.tb thead th { white-space: nowrap; }
.tb-wrap.tb-full { overflow-x: auto !important; overflow-y: hidden !important; }
.tb-full .tb { table-layout: auto; width: 100%; }
[class*="st-key-card_"] .tb-full .tb th, [class*="st-key-card_"] .tb-full .tb td {
  white-space: nowrap !important; overflow-wrap: normal; padding: 12px !important; }
.tb-full .tb-pill { white-space: nowrap; max-width: none; }

/* Kotak ringkas (tipe pesanan, kategori): jumlah kolom mengikuti lebar kartu. */
.ov-mini-grid, [class*="st-key-card_"]:has(.pay-list) .tipe-grid { grid-template-columns: repeat(auto-fit, minmax(8.25rem, 1fr)); }
.ov-mini-top { gap: 6px; flex-wrap: wrap; }
.ov-mini-box { min-width: 0; }

/* Kartu Komposisi: donat di atas daftar metode bayar saat kartunya sempit (berapa pun lebar layarnya). */
[class*="st-key-card_"]:has(.pay-list) { container-type: inline-size; container-name: kartu-bayar; }
.pay-nama small { white-space: normal; }
@container kartu-bayar (max-width: 500px) {  /* lebar isi kartu, tanpa tepi dalamnya */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .pay-list) { flex-direction: column !important; flex-wrap: nowrap !important; gap: .5rem !important; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .pay-list) > [data-testid="stColumn"] {
    width: 100% !important; min-width: 100% !important; flex: 0 0 auto !important; }
  .pay-row { flex: 0 0 auto; min-height: 52px; max-height: none; }
}

/* Keterangan (i) tidak keluar dari tepi kanan layar. */
.ov-tip-box { max-width: calc(100vw - 32px); }
[data-testid="stColumn"]:last-child .ov-tip:hover .ov-tip-box { transform: translate(-200px, 24px); }

/* Judul + pilihan peringkat: bersusun saat kartunya sempit, dengan ukuran huruf normal. */
@container (max-width: 400px) {
  .st-key-rank_header [data-testid="stHorizontalBlock"] { flex-direction: column !important; flex-wrap: nowrap !important; gap: .25rem !important; }
  .st-key-rank_header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { width: 100% !important; min-width: 100% !important; flex: 0 0 auto !important; }
  .st-key-rank_header .ios-box-head { font-size: 1.02rem; white-space: normal; padding-top: 2px; }
  .st-key-rank_header .rank-sub { font-size: .8rem; white-space: normal; margin-bottom: 4px; }
  .st-key-rank_header .st-key-ov_rank_mode, .st-key-rank_header .st-key-ov_rank_mode > div { justify-content: flex-start; }
  .st-key-rank_header .st-key-ov_rank_mode [role="radiogroup"] label { padding: 7px 12px !important; }
  .st-key-rank_header .st-key-ov_rank_mode [role="radiogroup"] label p { font-size: .8rem; }
}

/* Peta jam: angka di tiap kotak hanya tampil bila kotaknya cukup lebar; nilainya tetap muncul saat disentuh. */
[class*="st-key-card_"]:has(.heatmap-label) { container-type: inline-size; container-name: kartu-peta; }
@container kartu-peta (max-width: 480px) { .js-plotly-plot .heatmap-label { display: none; } }

@media (min-width: 641px) and (max-width: 1100px) {
  /* Laptop kecil/tablet: baris berisi 4 kotak atau lebih menjadi 2 per baris (di HP tetap 1 per baris). */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)) { flex-wrap: wrap !important; row-gap: .9rem; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)) > [data-testid="stColumn"] {
    min-width: calc(50% - 1rem) !important; flex: 1 1 calc(50% - 1rem) !important; }
}

/* Judul grafik sebagai teks biasa: turun baris sendiri, tidak terpotong. */
.chart-judul { margin-bottom: 0; overflow-wrap: break-word; }
@media (min-width: 901px) and (max-width: 1279px) {
  /* Dua grafik berdampingan: sediakan dua baris judul agar kartu kiri-kanan tetap sama tinggi. */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] + [data-testid="stColumn"]) > [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] > [class*="st-key-card_"] .chart-judul { min-height: calc(2.7em + 2px); }
}

@media (max-width: 900px) {
  /* Tablet: baris berisi kartu grafik/tabel menjadi satu kolom selebar halaman. */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] > [class*="st-key-card_"]) {
    flex-direction: column !important; flex-wrap: nowrap !important; gap: 1rem !important; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] > [class*="st-key-card_"]) > [data-testid="stColumn"] {
    width: 100% !important; min-width: 100% !important; flex: 0 0 auto !important; }
  .ov-tip:hover .ov-tip-box { transform: translate(-200px, 24px); }
}

@media (max-width: 640px) {
  /* HP: tepi halaman dan isi kartu lebih hemat ruang, tinggi kartu mengikuti isi. */
  [data-testid="stMainBlockContainer"], .block-container { padding: 1.25rem .9rem 3rem; }
  [class*="st-key-card_"] { padding: 16px !important; }
  [class*="st-key-kotak_"] { padding: 16px !important; }
  .st-key-dd_bar { padding: 14px; }
  .ov-kpi { min-height: 0; padding: 18px !important; gap: 10px; }
  .ov-kpi > div:first-child { grid-template-rows: auto; gap: 6px; }
  .ov-kpi-val, .ov-kpi-val.sm, .ov-kpi-foot { min-height: 0; }
  .icard { min-height: 0; padding: 16px; }
  .ios-banner { padding: 16px 18px; gap: 10px; }
  .ios-banner-title { font-size: 1.15rem; }
  .ios-pill { font-size: .78rem; padding: 6px 12px; }
  .ios-peak-pill { margin-left: 0; text-align: left; }
  .sec { margin: 24px 0 12px; }
  .sec-badge { margin-left: 0; }
  /* Angka ringkas (st.metric) tetap dua per baris agar halaman tidak terlalu panjang. */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) { gap: .75rem !important; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) > [data-testid="stColumn"] {
    min-width: calc(50% - .5rem) !important; flex: 1 1 calc(50% - .5rem) !important; }
  [data-testid="stMetric"] { padding: 12px 12px !important; min-height: 0; }
  [data-testid="stMetricValue"], .st-key-detail_data [data-testid="stMetricValue"] { font-size: 1.12rem !important; line-height: 1.35; }
  [data-testid="stMetricValue"] > div { white-space: normal; overflow-wrap: break-word; }
  [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; line-height: 1.35; }
  .detail-title { font-size: 1.2rem; }
  .dd-info { align-items: flex-start; font-size: .82rem; margin-bottom: 10px; }
  .kv { flex-basis: 130px; }
  .stp { font-size: .78rem; padding: 4px 10px 4px 5px; }
  .hasil-t { font-size: 1.1rem; }
}

</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def ov_kpi_card(judul: str, nilai: str, sub_html: str, foot_kiri: str, foot_kanan: str,
                sisi: str = "sales", tip: str = "", kecil: bool = False, pct: float | None = None, **_):
    """Kartu KPI. `pct` diterima tetapi tidak digambar (tanpa garis progress)."""
    accent = {"sales": "#3B2416", "prod": "#C2702E", "mix": "#2F7D6B"}.get(sisi, "#3B2416")
    tip_html = f'<span class="ov-tip">i<span class="ov-tip-box">{html.escape(tip)}</span></span>' if tip else ""
    foot_class = "ov-kpi-foot ov-kpi-foot-date" if foot_kiri == "Rentang prediksi" else "ov-kpi-foot"
    bar = ""  # garis progress tidak ditampilkan; `pct` tetap diterima agar pemanggilan lama aman
    st.markdown(
        f'<div class="ov-kpi" style="--accent:{accent}">'
        f'<div><div class="ov-kpi-head"><span class="ov-kpi-title">{html.escape(judul)}{tip_html}</span></div>'
        f'<div class="ov-kpi-val{" sm" if kecil else ""}">{nilai}</div>'
        f'<div class="ov-kpi-sub">{sub_html}</div></div>'
        f'<div>{bar}<div class="{foot_class}"><span>{html.escape(foot_kiri)}</span><b>{html.escape(foot_kanan)}</b></div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def header_html(judul: str, deskripsi: str, meta: list[str] | None = None, logo_uri: str | None = None) -> str:
    mk = f'<img src="{logo_uri}" alt="Starbud" style="width:18px;height:18px"/>' if logo_uri else icon("cup", 15)
    chips = "".join(meta or [])
    meta_html = f'<div class="sb-meta">{chips}</div>' if chips else ""
    desc_html = f'<p class="sb-desc">{deskripsi}</p>' if deskripsi else ""
    return (
        f'<div class="sb-head">'
        f'<div class="sb-brand"><span class="mk">{mk}</span>Starbud</div>'
        f'<div class="sb-title" role="heading" aria-level="1">{judul}</div>'
        f'{desc_html}{meta_html}</div>'
    )


def chip(teks: str, ikon: str | None = None) -> str:
    return f'<span class="sb-chip">{icon(ikon, 13) if ikon else ""}{teks}</span>'


def section(judul: str, sub: str = "", besar: bool = False, eyebrow: str | None = None, badge: str | None = None, **_):
    eye = f'<div class="sec-eye">{eyebrow}</div>' if eyebrow else ""
    s = f'<div class="sec-sub">{sub}</div>' if sub else ""
    b = f'<span class="sec-badge">{html.escape(str(badge))}</span>' if badge else ""
    st.markdown(f'<div class="sec{" big" if besar else ""}">{eye}<div class="sec-title">{judul}{b}</div>{s}</div>', unsafe_allow_html=True)


def kpi_card(label: str, value: str, sub: str = "", ikon: str = "banknote", tone: str = "brown", featured: bool = False,
             teks: bool = False):
    c, bg = TONE[tone]
    st.markdown(
        f'<div class="kpi{" featured" if featured else ""}{" txt" if teks else ""}" style="--c:{c};--bg:{bg}"><div class="kpi-top">'
        f'<span class="kpi-lbl">{label}</span><span class="kpi-ico">{icon(ikon, 18)}</span></div>'
        f'<div class="kpi-val">{value}</div><div class="kpi-sub">{sub}</div></div>', unsafe_allow_html=True)


def insight_card(judul: str, isi: str, detail: str = "", ikon: str = "bulb", tone: str = "caramel"):
    c, bg = TONE[tone]
    d = f'<div class="icard-d">{detail}</div>' if detail else ""
    st.markdown(
        f'<div class="icard" style="--c:{c};--bg:{bg}"><span class="icard-ico">{icon(ikon, 19)}</span><div>'
        f'<div class="icard-t">{judul}</div><div class="icard-b">{isi}</div>{d}</div></div>', unsafe_allow_html=True)


def delta_badge(persen: float | None, pembanding: str = "") -> str:
    """Lencana naik/turun (hijau/merah). `persen` = perubahan dalam persen; None = tidak ada pembanding."""
    if persen is None:
        return ""
    naik = persen >= 0
    angka = f"{abs(persen):.1f}".replace(".", ",")
    note = f'<span class="delta-note">{html.escape(pembanding)}</span>' if pembanding else ""
    return f'<span class="delta {"up" if naik else "down"}">{"&#9650;" if naik else "&#9660;"} {angka}%</span>{note}'


def judul_grafik(judul: str, fakta: str = ""):
    """Judul kartu grafik + satu baris fakta berisi angka (bukan kalimat penjelas)."""
    f = f'<div class="chart-fact">{fakta}</div>' if fakta else ""
    st.markdown(f'<div class="chart-head">{html.escape(judul)}</div>{f}', unsafe_allow_html=True)


WARNA_STATUS = {
    "Ramai": "#C2412D", "Normal": "#2F7D6B", "Sepi": "#4E6E8E",
    "Akhir Pekan": "#C2702E", "Hari Kerja": "#3B2416", "Promo": "#B98312", "Nonpromo": "#6B5B4E",
}
_WARNA_PIL = ["#3B2416", "#C2702E", "#2F7D6B", "#4E6E8E", "#B98312", "#8A4B6B"]
_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def _ribuan(v: float, desimal: int = 0) -> str:
    return f"{v:,.{desimal}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def _warna_pil(teks: str) -> str:
    if teks in WARNA_KATEGORI:
        return WARNA_KATEGORI[teks]
    if teks in WARNA_STATUS:
        return WARNA_STATUS[teks]
    return _WARNA_PIL[sum(map(ord, teks)) % len(_WARNA_PIL)]


def _angka(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) or (
        hasattr(v, "dtype") and getattr(v.dtype, "kind", "") in "iuf")


def html_tabel(df, rupiah=(), bar=(), pil=(), peringkat: str | None = None, tinggi: int | None = None,
               label: dict | None = None, desimal: int = 2, penuh: bool = False) -> str:
    """Tabel HTML bergaya iOS: lencana peringkat, pil berwarna, batang persen, sorot baris saat disentuh.

    rupiah = kolom uang; bar = kolom persen (0-100) yang digambar sebagai batang; pil = kolom teks jadi pil warna;
    peringkat = kolom nomor urut; tinggi = tinggi maksimum (px) sebelum digulir.
    """
    rupiah, bar, pil, label = set(rupiah), set(bar), set(pil), label or {}
    kolom = list(df.columns)
    if df.empty:
        return '<div class="tb-wrap"><div class="tb-kosong">0 baris</div></div>'
    numerik = {c: (c in rupiah or c in bar or str(df[c].dtype)[:1].lower() in "iuf") and c not in pil for c in kolom}
    teks_utama = next((c for c in kolom if not numerik[c] and c != peringkat and c not in pil
                       and "tanggal" not in str(c).lower()), None)
    maks_bar = {}
    for c in bar:
        try:
            m = float(df[c].max())
        except (TypeError, ValueError):
            m = 100.0
        maks_bar[c] = m if m > 0 else 100.0
    kepala = "".join(
        f'<th class="{"rk" if c == peringkat else "num" if numerik[c] and c not in bar else ""}">'
        f'{html.escape(str(label.get(c, str(c).replace("_", " "))))}</th>' for c in kolom)
    baris = []
    for rec in df.itertuples(index=False, name=None):
        sel = []
        for c, v in zip(kolom, rec):
            kosong = v is None or (isinstance(v, float) and v != v) or str(v).strip() in ("", "NaT", "nan", "<NA>", "None")
            if kosong:
                sel.append('<td>-</td>')
            elif c == peringkat:
                try:
                    n = int(v)
                except (TypeError, ValueError):
                    n = 0
                sel.append(f'<td class="rk"><span class="tb-rank{f" r{n}" if 1 <= n <= 3 else ""}">{n}</span></td>')
            elif c in bar and _angka(v):
                f = float(v)
                lebar = max(0.0, min(100.0, f / maks_bar[c] * 100.0))
                sel.append(f'<td><div class="tb-bar"><span>{_ribuan(f, 1)}%</span><i><b style="width:{lebar:.1f}%"></b></i></div></td>')
            elif c in pil:
                s = str(v)
                sel.append(f'<td><span class="tb-pill" style="--c:{_warna_pil(s)}">{html.escape(s)}</span></td>')
            elif c in rupiah:
                try:
                    sel.append(f'<td class="num kuat">Rp{_ribuan(float(v))}</td>')
                except (TypeError, ValueError):
                    sel.append(f'<td class="num">{html.escape(str(v))}</td>')
            elif hasattr(v, "strftime"):
                jam = f" {v:%H:%M}" if getattr(v, "hour", 0) or getattr(v, "minute", 0) else ""
                sel.append(f'<td>{v.day:02d} {_BULAN[v.month - 1]} {v.year}{jam}</td>')
            elif _angka(v):
                f = float(v)
                sel.append(f'<td class="num">{_ribuan(f, 0 if f == int(f) else desimal)}</td>')
            else:
                sel.append(f'<td class="{"utama" if c == teks_utama else ""}">{html.escape(str(v))}</td>')
        baris.append(f'<tr>{"".join(sel)}</tr>')
    gaya = f' style="max-height:{int(tinggi)}px"' if tinggi and not penuh else ""
    kelas = "tb-wrap tb-full" if penuh else "tb-wrap"
    return (f'<div class="{kelas}"{gaya}><table class="tb"><thead><tr>{kepala}</tr></thead>'
            f'<tbody>{"".join(baris)}</tbody></table></div>')


def tabel_hidup(df, **kw):
    st.markdown(html_tabel(df, **kw), unsafe_allow_html=True)


def kartu_rincian(pasangan: list[tuple[str, str]], sorot=()):
    """Kisi label–nilai untuk rincian satu baris. Kotak melebar mengisi baris, jadi tidak ada sela kosong."""
    isi = "".join(
        f'<div class="kv{" on" if k in sorot else ""}"><span>{html.escape(str(k))}</span><b>{html.escape(str(v))}</b></div>'
        for k, v in pasangan
    )
    st.markdown(f'<div class="kv-grid">{isi}</div>', unsafe_allow_html=True)


def insight(teks: str, kartu: bool = False, luar: bool = False):
    """Kotak insight berikon lampu. `luar=True` = kotak sendiri di bawah kartu grafik; `kartu=True` = di dalam kartu."""
    kelas = "callout luar" if luar else ("callout in-card" if kartu else "callout")
    st.markdown(f'<div class="{kelas}">{icon("bulb", 17)}<div>{teks}</div></div>', unsafe_allow_html=True)


def langkah(aktif: int, daftar: list[str]) -> str:
    out = []
    for i, n in enumerate(daftar, 1):
        kelas = "on" if i == aktif else ("done" if i < aktif else "")
        out.append(f'<span class="stp {kelas}"><i>{"&#10003;" if i < aktif else i}</i>{n}</span>')
    return f'<div class="stp-row">{"".join(out)}</div>'


def style_fig(fig, height=380, legend=True):
    huruf = "Plus Jakarta Sans, Segoe UI, sans-serif"
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=huruf, color=PALETTE["ink"], size=13),
        margin=dict(l=8, r=8, t=92 if legend else 54, b=8),
        title=dict(font=dict(family=huruf, size=17, color=PALETTE["coffee"]),
                   x=0.0, xanchor="left", y=0.98, yanchor="top"),
        separators=",.",
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text="",
                    font=dict(family=huruf, size=12.5, color=PALETTE["ink"])),
        hoverlabel=dict(bgcolor=PALETTE["coffee"], font=dict(color="#FFFFFF", size=13, family=huruf),
                        bordercolor=PALETTE["coffee"]),
        bargap=0.28,
        uniformtext=dict(minsize=10, mode="show"),
        dragmode=False,  # usapan di atas grafik menggulir halaman (HP/tablet); zoom tetap ada di tombol grafik
    )
    judul = fig.layout.title.text
    if judul and not judul.startswith("<b>"):
        fig.update_layout(title_text=f"<b>{judul}</b>")
    sumbu = dict(gridcolor=PALETTE["beige"], zeroline=False, automargin=True,
                 tickfont=dict(family=huruf, size=12, color=PALETTE["text2"]),
                 title_font=dict(family=huruf, size=12.5, color=PALETTE["text2"]))
    fig.update_xaxes(linecolor=PALETTE["line"], **sumbu)
    fig.update_yaxes(**sumbu)
    return fig
