import html
import streamlit as st

PALETTE = {
    "espresso": "#35271F",
    "coffee": "#1E293B",
    "latte": "#6C5CE7",
    "cream": "#F4F6FB",
    "white": "#FFFFFF",
    "beige": "#EEF1F8",
    "sand": "#CBD5E1",
    "amber": "#C88A55",
    "gold": "#7C6CF0",
    "teal": "#38BDF8",
    "danger": "#DC2626",
    "muted": "#64748B",
    "ink": "#1E293B",
    "line": "#E5E8F0",
    "text2": "#64748B",
}
WARNA_KATEGORI = {
    "Kopi": "#6C5CE7",
    "Makanan": "#C88A55",
    "Teh": "#38BDF8",
    "Milo": "#8B5CF6",
    "Jeruk": "#EAB308",
}
WARNA_TIPE_HARI = {"Hari Kerja": "#6C5CE7", "Akhir Pekan": "#C88A55"}

TONE = {
    "brown": ("#6C5CE7", "#EEF0FF"),
    "caramel": ("#C88A55", "#FEF3E7"),
    "sage": ("#2E7D4F", "#E8F7EE"),
    "red": ("#DC2626", "#FEE2E2"),
    "amber": ("#D97706", "#FEF3C7"),
    "teal": ("#0284C7", "#E0F2FE"),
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


def icon(nama: str, size: int = 18) -> str:
    paths = "".join(f'<path d="{d}"/>' for d in _P[nama].split("|"))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    )


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --font: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;
  --ivory: #F4F6FB;
  --espresso: #1E293B;
  --coffee: #0F172A;
  --caramel: #6C5CE7;
  --sage: #2E7D4F;
  --white: #FFFFFF;
  --line: #E5E8F0;
  --line-strong: #CBD5E1;
  --muted: #64748B;
  --field: #FFFFFF;
  --r: 14px;
  --r-sm: 10px;
  --shadow: 0 4px 16px rgba(15, 23, 42, 0.035), 0 1px 3px rgba(15, 23, 42, 0.02);
  --shadow-up: 0 10px 26px rgba(108, 92, 231, 0.08), 0 2px 6px rgba(15, 23, 42, 0.04);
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
  line-height: 1.55;
}
.stApp { background: var(--ivory); color: var(--ink); font-size: 14.5px; }

.stApp label, [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
.stApp button, .stApp input, .stApp textarea, .stApp select,
.stApp [data-baseweb="tab"], [data-baseweb="popover"] li, [data-baseweb="menu"] li, [data-baseweb="tag"],
.sb-chip, .stp, [data-testid="stDataFrame"] th, [data-testid="stDataFrame"] td, [data-testid="stTable"] th, [data-testid="stTable"] td {
  font-weight: 500;
  line-height: 1.45;
}
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label {
  font-size: .82rem !important;
  color: #64748B !important;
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

.sec { margin: 22px 0 10px; }
.sec.big { margin: 18px 0 12px; }
.sec-sub { font-size: .85rem; color: #64748B; margin-top: 2px; line-height: 1.5; }
.sec.big .sec-sub { font-size: .88rem; margin-top: 4px; }
.sec-eye {
  display: flex; align-items: center; gap: 8px;
  font-size: .72rem; font-weight: 700; letter-spacing: .1em;
  text-transform: uppercase; color: #6C5CE7; margin-bottom: 4px; line-height: 1.3;
}
.sec-eye::before { content: ""; width: 16px; height: 2px; border-radius: 2px; background: #6C5CE7; flex: none; }
.sec-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 1.15rem; font-weight: 700; color: #0F172A;
  letter-spacing: -0.01em; line-height: 1.3;
}

[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 1320px; padding: 1.6rem 2rem 3.5rem; overflow-x: clip; }
::selection { background: #EEF0FF; color: #6C5CE7; }

.st-key-header {
  position: relative;
  border-radius: 16px;
  padding: 20px 26px;
  margin-bottom: 14px;
  background: #FFFFFF;
  border: 1px solid #E5E8F0;
  box-shadow: var(--shadow);
}
.sb-brand {
  display: inline-flex; align-items: center; gap: 8px;
  font-size: .74rem; font-weight: 700; letter-spacing: .08em;
  text-transform: uppercase; color: #6C5CE7; line-height: 1.3;
  background: #EEF0FF; padding: 4px 10px; border-radius: 999px;
}
.sb-brand .mk {
  display: grid; place-items: center; width: 20px; height: 20px; border-radius: 6px;
  background: #6C5CE7; color: #FFFFFF;
}
.sb-brand .dot { width: 4px; height: 4px; border-radius: 50%; background: #A59BF7; }

.sb-title {
  font-size: 1.65rem; font-weight: 800; line-height: 1.2;
  letter-spacing: -0.02em; margin: 8px 0 4px; color: #0F172A;
}
.sb-desc { color: #64748B; font-size: .9rem; max-width: 680px; line-height: 1.5; font-weight: 400; margin: 0; }
.sb-meta { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.sb-chip {
  display: inline-flex; align-items: center; gap: 6px; border-radius: 999px; padding: 4px 11px;
  font-size: .78rem; font-weight: 600; line-height: 1.3;
  background: #FEF3C7; color: #B45309; border: 1px solid #FDE68A;
}

.st-key-navbar { position: sticky; top: .55rem; z-index: 60; margin: 4px 0 14px; }
.st-key-navbar [data-testid="stHorizontalBlock"] {
  display: inline-flex !important; width: auto !important; flex-wrap: nowrap !important; gap: 4px !important;
  padding: 5px; border-radius: 12px; background: rgba(255,255,255,.95); border: 1px solid #E5E8F0;
  box-shadow: var(--shadow); backdrop-filter: blur(8px);
}
.st-key-navbar [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.st-key-navbar button {
  border: 0 !important; background: transparent !important; color: #64748B !important; border-radius: 9px !important;
  padding: .48rem 1.05rem !important; font-weight: 600 !important; font-size: .88rem !important; white-space: nowrap;
  transition: background .2s var(--ease), color .2s, box-shadow .2s;
}
.st-key-navbar button p { color: inherit !important; font-weight: 600 !important; font-size: .88rem !important; }
.st-key-navbar button:hover { background: #F4F6FB !important; color: #0F172A !important; }
[class*="st-key-navon_"] button {
  background: #EEF0FF !important; color: #6C5CE7 !important; font-weight: 700 !important;
  box-shadow: inset 0 0 0 1px rgba(108, 92, 231, 0.22) !important;
}
[class*="st-key-navon_"] button p { color: #6C5CE7 !important; font-weight: 700 !important; }
[class*="st-key-navon_"] button:hover { background: #E4E7FF !important; color: #5A4AD1 !important; }

@keyframes sbInRA { from { opacity: 0; transform: translateX(28px); } to { opacity: 1; transform: none; } }
@keyframes sbInRB { from { opacity: 0; transform: translateX(28px); } to { opacity: 1; transform: none; } }
@keyframes sbInLA { from { opacity: 0; transform: translateX(-28px); } to { opacity: 1; transform: none; } }
@keyframes sbInLB { from { opacity: 0; transform: translateX(-28px); } to { opacity: 1; transform: none; } }
@keyframes sbInFA { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@keyframes sbInFB { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.st-key-pg_r_a { animation: sbInRA .32s var(--ease) backwards; }
.st-key-pg_r_b { animation: sbInRB .32s var(--ease) backwards; }
.st-key-pg_l_a { animation: sbInLA .32s var(--ease) backwards; }
.st-key-pg_l_b { animation: sbInLB .32s var(--ease) backwards; }
.st-key-pg_f_a { animation: sbInFA .36s var(--ease) backwards; }
.st-key-pg_f_b { animation: sbInFB .36s var(--ease) backwards; }
@media (prefers-reduced-motion: reduce) { [class*="st-key-pg_"] { animation: none !important; } }

[class*="st-key-card_"] {
  background: #FFFFFF;
  border: 1px solid #E5E8F0;
  border-radius: 14px;
  padding: 18px 20px !important;
  box-shadow: var(--shadow);
  margin-bottom: 8px;
  height: 100% !important;
  display: flex !important;
  flex-direction: column !important;
  justify-content: space-between !important;
  transition: box-shadow .2s var(--ease), border-color .2s;
}
[class*="st-key-card_"] > [data-testid="stVerticalBlock"] {
  flex: 1 1 auto !important;
  justify-content: space-between !important;
  gap: 0.7rem !important;
}
[class*="st-key-card_"] [data-testid="stPlotlyChart"] { margin: 0 !important; }
[class*="st-key-card_"]:hover { box-shadow: var(--shadow-up); border-color: #D8DDF0; }

.kpi {
  position: relative; overflow: visible; display: flex; flex-direction: column; justify-content: space-between;
  background: #FFFFFF; border: 1px solid #E5E8F0; border-radius: 14px;
  padding: 18px 20px; width: 100%; height: 100%; min-height: 146px; box-shadow: var(--shadow);
  transition: transform .2s var(--ease), box-shadow .2s;
}
.kpi:hover { transform: translateY(-2px); box-shadow: var(--shadow-up); }
.kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.kpi-lbl { font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: #64748B; line-height: 1.3; }
.kpi-ico { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; flex: none; color: var(--c); background: var(--bg); }
.kpi-val {
  font-weight: 800; font-size: 1.75rem; color: #0F172A; letter-spacing: -0.02em; line-height: 1.2;
  margin-top: 10px; overflow-wrap: anywhere; font-variant-numeric: tabular-nums;
}
.kpi.txt .kpi-val { font-size: 1.25rem; font-weight: 700; line-height: 1.3; }
.kpi-sub { font-size: .8rem; font-weight: 500; color: #64748B; margin-top: 6px; line-height: 1.4; }
.kpi.featured { border-color: rgba(108, 92, 231, 0.35); background: linear-gradient(180deg, #FFFFFF 0%, #FAF9FF 100%); }
.kpi.featured .kpi-val { color: #6C5CE7; font-size: 1.95rem; }
.kpi.featured.txt .kpi-val { font-size: 1.45rem; }

.ov-kpi {
  position: relative; overflow: visible; z-index: 2;
  background: #FFFFFF; border: 1px solid #E5E8F0; border-radius: 14px;
  padding: 16px 18px; width: 100%; height: 100%; min-height: 150px;
  display: flex; flex-direction: column; justify-content: space-between;
  box-shadow: var(--shadow); transition: transform .2s var(--ease), box-shadow .2s, border-color .2s;
}
.ov-kpi:hover { transform: translateY(-2px); box-shadow: var(--shadow-up); z-index: 30; border-color: #D6DDF0; }
.ov-kpi-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; position: relative; z-index: 40; }
.ov-kpi-title {
  display: inline-flex; align-items: center; gap: 6px;
  font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: #64748B;
}
.ov-kpi-badge {
  width: 32px; height: 32px; border-radius: 9px; display: grid; place-items: center; flex: none;
  background: var(--badge-bg); color: var(--badge-fg);
}
.ov-tip {
  position: relative; display: inline-flex; align-items: center; justify-content: center;
  width: 15px; height: 15px; border-radius: 999px; background: #EEF1F8; color: #64748B;
  font-size: 10px; font-weight: 800; cursor: help; z-index: 50;
}
.ov-tip-box {
  visibility: hidden; opacity: 0; position: fixed; top: auto; left: auto;
  width: 220px; background: #0F172A; color: #F8FAFC; font-size: .73rem; font-weight: 400; line-height: 1.45;
  padding: 9px 11px; border-radius: 10px; box-shadow: 0 12px 28px rgba(15, 23, 42, 0.25);
  z-index: 9999; pointer-events: none; text-transform: none; letter-spacing: normal; transition: opacity .15s ease;
}
.ov-tip:hover .ov-tip-box { visibility: visible; opacity: 1; transform: translate(-24px, 24px); }
.ov-kpi-val {
  font-size: 1.55rem; font-weight: 800; color: #0F172A; letter-spacing: -0.02em;
  line-height: 1.2; margin: 8px 0 4px; overflow-wrap: anywhere; font-variant-numeric: tabular-nums;
}
.ov-kpi-val.sm { font-size: 1.15rem; font-weight: 700; }
.ov-kpi-sub { font-size: .78rem; font-weight: 500; color: #64748B; line-height: 1.35; }
.ov-kpi-bar {
  margin-top: 10px; height: 4px; width: 100%; border-radius: 999px; background: #EEF1F8; overflow: hidden;
}
.ov-kpi-bar > span { display: block; height: 100%; border-radius: 999px; background: var(--bar-c); }
.ov-kpi-foot {
  margin-top: 9px; padding-top: 8px; border-top: 1px solid #F1F5F9;
  display: flex; justify-content: space-between; align-items: center; gap: 8px;
  font-size: .75rem; color: #64748B;
}
.ov-kpi-foot b { color: #0F172A; font-weight: 700; text-align: right; }

.ov-mini-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 12px; margin-bottom: 4px; }
.ov-mini-box {
  background: #F8FAFC; border: 1px solid #E5E8F0; border-radius: 10px; padding: 10px 12px;
  display: flex; flex-direction: column; justify-content: space-between; min-height: 76px;
}
.ov-mini-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: .75rem; font-weight: 700; color: #0F172A; }
.ov-mini-pct {
  color: #6C5CE7; background: #EEF0FF; padding: 1px 7px; border-radius: 999px;
  font-size: .7rem; font-weight: 700; white-space: nowrap;
}
.ov-mini-val { font-size: .82rem; font-weight: 700; color: #1E293B; margin-top: 4px; }
.ov-mini-sub { font-size: .71rem; color: #64748B; margin-top: 2px; }

.icard {
  display: flex; gap: 12px; align-items: flex-start; background: #FFFFFF; border: 1px solid #E5E8F0; border-radius: 14px;
  padding: 16px 18px; width: 100%; height: 100%; min-height: 104px; box-shadow: var(--shadow);
  transition: transform .2s var(--ease), box-shadow .2s;
}
.icard:hover { transform: translateY(-2px); box-shadow: var(--shadow-up); }
.icard-ico { width: 38px; height: 38px; border-radius: 10px; display: grid; place-items: center; flex: none; color: var(--c); background: var(--bg); }
.icard-t { font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: #64748B; line-height: 1.3; }
.icard-b { font-size: 1.05rem; font-weight: 700; color: #0F172A; line-height: 1.3; margin-top: 3px; }
.icard-d { font-size: .82rem; font-weight: 400; color: #64748B; margin-top: 3px; line-height: 1.4; }

.callout {
  display: flex; gap: 10px; align-items: center;
  background: #FFFFFF; border: 1px solid #E5E8F0; border-left: 3.5px solid #6C5CE7;
  border-radius: 10px; padding: 11px 15px; font-size: .86rem; font-weight: 400; color: #334155;
  line-height: 1.5; margin: 8px 0 18px; box-shadow: var(--shadow);
}
.callout svg { color: #6C5CE7; flex: none; }
.callout b { color: #0F172A; font-weight: 600; }

.sec-pill {
  display: inline-flex; align-items: center; padding: 2px 9px; border-radius: 999px;
  font-size: .74rem; font-weight: 700; background: #EEF0FF; color: #6C5CE7; margin-left: 4px;
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
[data-baseweb="base-input"],
[data-testid="stDateInput"] [data-baseweb="input"] {
  background: #FFFFFF !important;
  border: 1px solid #DCE1EC !important;
  border-radius: 10px !important;
  color: #0F172A !important;
  font-size: .88rem !important;
  font-weight: 500 !important;
  transition: border-color .2s, box-shadow .2s;
}
[data-baseweb="select"] > div:hover,
[data-baseweb="input"] > div:hover {
  border-color: #B8C2D8 !important;
}
[data-baseweb="select"] > div:focus-within,
[data-baseweb="input"] > div:focus-within {
  border-color: #6C5CE7 !important;
  box-shadow: 0 0 0 3px rgba(108, 92, 231, 0.14) !important;
}
[data-baseweb="select"] input,
[data-baseweb="input"] input {
  color: #0F172A !important;
  background: transparent !important;
}
[data-baseweb="select"] input::placeholder,
[data-baseweb="input"] input::placeholder {
  color: #94A3B8 !important;
  opacity: 1 !important;
}
[data-baseweb="select"] svg { color: #6C5CE7 !important; }

[data-baseweb="tag"], [data-tag] {
  background: #EEF0FF !important;
  border: 1px solid #D9DDFF !important;
  border-radius: 7px !important;
}
[data-baseweb="tag"], [data-baseweb="tag"] span, [data-tag], [data-tag] span, [data-tag] button {
  color: #5A4AD1 !important;
  font-weight: 600 !important;
  font-size: .8rem !important;
}

[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"] {
  background: #FFFFFF !important;
  color: #0F172A !important;
  border: 1px solid #E5E8F0 !important;
  border-radius: 12px !important;
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.1) !important;
}
[data-baseweb="menu"] li,
[role="option"] {
  background: #FFFFFF !important;
  color: #0F172A !important;
  font-size: .88rem !important;
}
[data-baseweb="menu"] li:hover,
[role="option"]:hover,
[role="option"][aria-selected="true"] {
  background: #EEF0FF !important;
  color: #6C5CE7 !important;
}
[data-baseweb="calendar"],
[data-baseweb="calendar"] * {
  background-color: #FFFFFF !important;
  color: #0F172A !important;
}
[data-baseweb="calendar"] [aria-selected="true"] {
  background-color: #6C5CE7 !important;
  color: #FFFFFF !important;
}

.stButton > button, .stDownloadButton > button {
  border-radius: 10px; font-weight: 600; font-size: .86rem;
  border: 1px solid #E5E8F0; background: #FFFFFF; color: #1E293B;
  transition: transform .18s var(--ease), box-shadow .18s, border-color .18s, background .18s;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: #6C5CE7; background: #F8F9FF; transform: translateY(-1px);
  box-shadow: 0 6px 14px rgba(108, 92, 231, 0.12); color: #6C5CE7;
}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  background: #6C5CE7; color: #FFFFFF; border-color: #6C5CE7;
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  background: #5A4AD1; color: #FFFFFF; border-color: #5A4AD1;
}
.stButton > button[kind="primary"] p { color: #FFFFFF; font-weight: 600; }
button:disabled { opacity: .45 !important; transform: none !important; box-shadow: none !important; }

[data-testid="stExpander"] {
  background: #FFFFFF; border: 1px solid #E5E8F0 !important;
  border-radius: 14px !important; box-shadow: var(--shadow); overflow: hidden;
}
[data-testid="stExpander"] summary { font-weight: 600; font-size: .9rem; color: #0F172A; padding: .7rem 1rem; background: #FFFFFF; }
[data-testid="stExpander"] summary:hover { background: #F8FAFC; }

.stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid #E5E8F0; }
.stTabs [data-baseweb="tab"] { font-weight: 600; font-size: .88rem; color: #64748B; padding: .55rem 1rem; }
.stTabs [aria-selected="true"] { color: #6C5CE7; font-weight: 700; }
.stTabs [data-baseweb="tab-highlight"] { background-color: #6C5CE7 !important; height: 2px; border-radius: 2px; }

[data-testid="stMetric"] { background: #F8FAFC; border: 1px solid #E5E8F0; border-radius: 12px; padding: 12px 14px; }
[data-testid="stMetricLabel"] p { font-size: .74rem !important; font-weight: 700 !important; letter-spacing: .05em; text-transform: uppercase; color: #64748B !important; }
[data-testid="stMetricValue"] { font-weight: 800 !important; font-size: 1.35rem !important; color: #0F172A; }
[data-testid="stAlert"] { border-radius: 12px; border: 1px solid #E5E8F0; font-weight: 400; line-height: 1.5; }

[data-testid="stDataFrame"] th, [data-testid="stTable"] th {
  font-size: .76rem !important; font-weight: 700 !important; letter-spacing: .04em;
  text-transform: uppercase; color: #64748B !important; background: #F8FAFC !important;
}
[data-testid="stDataFrame"] td, [data-testid="stTable"] td {
  font-size: .86rem !important; font-weight: 500 !important; color: #1E293B !important;
  font-variant-numeric: tabular-nums;
}

[data-testid="stFileUploaderDropzone"] {
  background: #F8FAFC; border: 1.5px dashed #CBD5E1; border-radius: 12px; padding: 20px;
}
[data-testid="stFileUploaderDropzone"]:hover { background: #EEF0FF; border-color: #6C5CE7; }

.stp-row { display: flex; gap: 8px; flex-wrap: wrap; margin: 2px 0 12px; }
.stp {
  display: inline-flex; align-items: center; gap: 8px; font-size: .82rem; font-weight: 600;
  color: #64748B; padding: 5px 12px 5px 6px; border-radius: 999px; background: #F8FAFC; border: 1px solid #E5E8F0;
}
.stp i {
  font-style: normal; display: grid; place-items: center; width: 20px; height: 20px; border-radius: 50%;
  font-size: .72rem; font-weight: 700; background: #E2E8F0; color: #334155;
}
.stp.on { background: #EEF0FF; border-color: #C7CCFF; color: #6C5CE7; }
.stp.on i { background: #6C5CE7; color: #FFFFFF; }
.stp.done { color: #1E293B; }
.stp.done i { background: #2E7D4F; color: #FFFFFF; }

.hasil { border-radius: 12px; padding: 16px 18px; margin: 6px 0 12px; border: 1px solid #E5E8F0; background: #F8FAFC; }
.hasil.ok { border-left: 4px solid #2E7D4F; }
.hasil.gagal { border-left: 4px solid #DC2626; }
.hasil-t { font-size: 1.15rem; font-weight: 700; color: #0F172A; }
.hasil-d { font-size: .86rem; color: #64748B; margin-top: 4px; }

@media (max-width: 900px) {
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: .85rem; }
  [data-testid="stColumn"] { min-width: calc(50% - 1rem) !important; flex: 1 1 calc(50% - 1rem) !important; }
  .st-key-navbar [data-testid="stHorizontalBlock"] { max-width: 100%; overflow-x: auto; }
  .st-key-navbar [data-testid="stColumn"] { min-width: 0 !important; flex: 0 0 auto !important; }
  .st-key-header { padding: 16px 18px; }
}
@media (max-width: 640px) {
  [data-testid="stColumn"] { min-width: 100% !important; }
  .st-key-navbar [data-testid="stColumn"] { min-width: 0 !important; }
  .st-key-navbar button { padding: .45rem .8rem !important; font-size: .84rem !important; }
  .sb-title { font-size: 1.45rem; }
  .kpi { min-height: 0; }
  .kpi-val, .kpi.featured .kpi-val { font-size: 1.55rem; }
  .ov-mini-grid { grid-template-columns: 1fr; }
}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def ov_kpi_card(judul: str, nilai: str, sub_html: str, foot_kiri: str, foot_kanan: str,
                sisi: str = "sales", tip: str = "", kecil: bool = False, pct: float = 70.0):
    pal = {
        "sales": ("#6C5CE7", "#EEF0FF", "#6C5CE7"),
        "prod": ("#C88A55", "#FEF3E7", "#C88A55"),
        "mix": ("#2E7D4F", "#E8F7EE", "#2E7D4F"),
    }.get(sisi, ("#6C5CE7", "#EEF0FF", "#6C5CE7"))
    fg, bg, bar_c = pal
    ikon_map = {"sales": "banknote", "prod": "trophy", "mix": "receipt"}
    pct_clamped = max(12.0, min(100.0, float(pct)))
    tip_html = f'<span class="ov-tip">i<span class="ov-tip-box">{html.escape(tip)}</span></span>' if tip else ""
    st.markdown(
        f'<div class="ov-kpi" style="--badge-fg:{fg};--badge-bg:{bg};--bar-c:{bar_c}">'
        f'<div><div class="ov-kpi-head">'
        f'<span class="ov-kpi-title">{html.escape(judul)}{tip_html}</span>'
        f'<span class="ov-kpi-badge">{icon(ikon_map.get(sisi, "banknote"), 16)}</span>'
        f'</div>'
        f'<div class="ov-kpi-val{" sm" if kecil else ""}">{nilai}</div>'
        f'<div class="ov-kpi-sub">{sub_html}</div>'
        f'<div class="ov-kpi-bar"><span style="width:{pct_clamped:.0f}%"></span></div></div>'
        f'<div class="ov-kpi-foot"><span>{html.escape(foot_kiri)}</span><b>{html.escape(foot_kanan)}</b></div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def header_html(judul: str, deskripsi: str, meta: list[str] | None = None, logo_uri: str | None = None) -> str:
    mk = f'<img src="{logo_uri}" alt="Starbud" style="width:14px;height:14px"/>' if logo_uri else icon("cup", 13)
    chips = "".join(meta or [])
    meta_html = f'<div class="sb-meta">{chips}</div>' if chips else ""
    desc_html = f'<p class="sb-desc">{deskripsi}</p>' if deskripsi else ""
    return (
        f'<div class="sb-head">'
        f'<div class="sb-brand"><span class="mk">{mk}</span>Starbud<span class="dot"></span>Analitik Penjualan</div>'
        f'<div class="sb-title" role="heading" aria-level="1">{judul}</div>'
        f'{desc_html}{meta_html}</div>'
    )


def chip(teks: str, ikon: str | None = None) -> str:
    return f'<span class="sb-chip">{icon(ikon, 13) if ikon else ""}{teks}</span>'


def section(judul: str, sub: str = "", besar: bool = False, eyebrow: str | None = None, badge: str | None = None):
    eye = f'<div class="sec-eye">{eyebrow}</div>' if eyebrow else ""
    s = f'<div class="sec-sub">{sub}</div>' if sub else ""
    b = f'<span class="sec-pill">{html.escape(badge)}</span>' if badge else ""
    st.markdown(
        f'<div class="sec{" big" if besar else ""}">{eye}<div class="sec-title">{judul}{b}</div>{s}</div>',
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, sub: str = "", ikon: str = "banknote", tone: str = "brown", featured: bool = False,
             teks: bool = False):
    c, bg = TONE[tone]
    st.markdown(
        f'<div class="kpi{" featured" if featured else ""}{" txt" if teks else ""}" style="--c:{c};--bg:{bg}"><div class="kpi-top">'
        f'<span class="kpi-lbl">{label}</span><span class="kpi-ico">{icon(ikon, 17)}</span></div>'
        f'<div class="kpi-val">{value}</div><div class="kpi-sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def insight_card(judul: str, isi: str, detail: str = "", ikon: str = "bulb", tone: str = "caramel"):
    c, bg = TONE[tone]
    d = f'<div class="icard-d">{detail}</div>' if detail else ""
    st.markdown(
        f'<div class="icard" style="--c:{c};--bg:{bg}"><span class="icard-ico">{icon(ikon, 18)}</span><div>'
        f'<div class="icard-t">{judul}</div><div class="icard-b">{isi}</div>{d}</div></div>',
        unsafe_allow_html=True,
    )


def insight(teks: str):
    st.markdown(f'<div class="callout">{icon("bulb", 17)}<div>{teks}</div></div>', unsafe_allow_html=True)


def langkah(aktif: int, daftar: list[str]) -> str:
    out = []
    for i, n in enumerate(daftar, 1):
        kelas = "on" if i == aktif else ("done" if i < aktif else "")
        out.append(f'<span class="stp {kelas}"><i>{"&#10003;" if i < aktif else i}</i>{n}</span>')
    return f'<div class="stp-row">{"".join(out)}</div>'


def style_fig(fig, height=380, legend=True):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=PALETTE["ink"], size=12),
        margin=dict(l=8, r=8, t=86 if legend else 48, b=8),
        title=dict(
            font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=15.5, color=PALETTE["coffee"]),
            x=0.0, xanchor="left", y=0.98, yanchor="top",
        ),
        separators=",.",
        showlegend=legend,
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text="",
            font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=11),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font=dict(color="#FFFFFF", size=12, family="Plus Jakarta Sans, Segoe UI, sans-serif"),
            bordercolor="#0F172A",
        ),
    )
    fig.update_xaxes(
        gridcolor="#EEF1F8", zeroline=False, linecolor="#E5E8F0",
        tickfont=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=11, color=PALETTE["text2"]),
    )
    fig.update_yaxes(
        gridcolor="#EEF1F8", zeroline=False,
        tickfont=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=11, color=PALETTE["text2"]),
    )
    return fig
