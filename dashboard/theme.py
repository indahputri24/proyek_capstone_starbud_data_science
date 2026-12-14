import html
import streamlit as st

# Palet Warna Modern iOS Coffee
PALETTE = {
    "bg": "#F7F4EF",          # Warm cream / off-white
    "card": "#FFFEFC",        # Ivory / soft white
    "primary": "#4A3025",     # Espresso brown
    "secondary": "#795548",   # Coffee brown
    "accent": "#B98555",      # Caramel
    "soft_accent": "#E8D8C5", # Latte beige
    "muted": "#8C8178",       # Warm gray
    "text": "#30251F",        # Dark espresso
    "border": "#EBE3D7",      # Subtle latte border
    "sage": "#5A7D65",        # Subtle sage accent
    "amber": "#C48A47",       # Warm honey amber
    "alert": "#B44C43",       # Muted terracotta red
}

CHART_COLORS = [
    "#4A3025",  # Espresso
    "#B98555",  # Caramel
    "#795548",  # Coffee brown
    "#C8A47E",  # Warm latte
    "#5A7D65",  # Botanical sage
    "#8D6E63",  # Mocha
    "#D7BEA2",  # Cream roast
]

_TONE_COLOR = {
    "caramel": ("#B98555", "#F7EFE5"),
    "brown": ("#4A3025", "#EFE7DE"),
    "sage": ("#5A7D65", "#EAF2EC"),
    "amber": ("#C48A47", "#F8EFE2"),
    "alert": ("#B44C43", "#FBECEB"),
}

_SVG_ICONS = {
    "banknote": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="12" x="2" y="6" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/></svg>',
    "receipt": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"/><path d="M12 17.5v-11"/></svg>',
    "bag": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><line x1="6" x2="6" y1="2" y2="4"/><line x1="10" x2="10" y1="2" y2="4"/><line x1="14" x2="14" y1="2" y2="4"/></svg>',
    "trophy": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>',
    "pie": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/></svg>',
    "calendar": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>',
    "clock": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "down": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/></svg>',
}

_GLOBAL_IOS_COFFEE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* 1. Base & Typography */
html, body, .stApp, [class*="css"] {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif !important;
  color: #30251F;
}

.stApp {
  background-color: #F7F4EF !important;
}

[data-testid="stHeader"] {
  background: rgba(247, 244, 239, 0.85) !important;
  backdrop-filter: blur(12px);
}

.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 3rem !important;
  max-width: 1380px !important;
}

/* 2. Top Navigation Bar (iOS Segmented Control Style) */
[class*="st-key-navbar"] {
  background: #EFE8DE !important;
  border: 1px solid #E5D9C8 !important;
  border-radius: 16px !important;
  padding: 5px !important;
  margin-bottom: 18px !important;
  box-shadow: inset 0 1px 2px rgba(48, 37, 31, 0.04) !important;
}

[class*="st-key-nav_"] button,
[class*="st-key-navon_"] button {
  width: 100% !important;
  border-radius: 12px !important;
  border: none !important;
  font-size: 0.86rem !important;
  font-weight: 600 !important;
  padding: 0.52rem 0.9rem !important;
  transition: all 0.2s ease !important;
  box-shadow: none !important;
}

[class*="st-key-nav_"] button {
  background: transparent !important;
  color: #795548 !important;
}

[class*="st-key-nav_"] button:hover {
  background: rgba(255, 254, 252, 0.55) !important;
  color: #30251F !important;
}

[class*="st-key-navon_"] button {
  background: #FFFEFC !important;
  color: #30251F !important;
  box-shadow: 0 2px 8px rgba(48, 37, 31, 0.08), 0 1px 2px rgba(48, 37, 31, 0.04) !important;
}

/* 3. Global Card Containers */
[class*="st-key-card_"] {
  background: #FFFEFC !important;
  border: 1px solid #EBE3D7 !important;
  border-radius: 18px !important;
  padding: 20px 22px !important;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.035), 0 1px 3px rgba(48, 37, 31, 0.02) !important;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
}

[class*="st-key-card_"]:hover {
  box-shadow: 0 10px 26px rgba(74, 48, 37, 0.065), 0 2px 6px rgba(48, 37, 31, 0.03) !important;
  border-color: #DFCEBA !important;
}

/* 4. Filter Expander */
[data-testid="stExpander"] {
  background: #FFFEFC !important;
  border: 1px solid #EBE3D7 !important;
  border-radius: 18px !important;
  box-shadow: 0 4px 16px rgba(48, 37, 31, 0.03) !important;
  margin-bottom: 16px !important;
  overflow: hidden;
}

[data-testid="stExpander"] summary {
  font-weight: 600 !important;
  color: #4A3025 !important;
  padding: 12px 18px !important;
}

/* 5. Buttons, Inputs & Controls */
.stButton > button[kind="primary"] {
  background: #4A3025 !important;
  color: #FFFEFC !important;
  border: none !important;
  border-radius: 12px !important;
  font-weight: 600 !important;
  box-shadow: 0 2px 8px rgba(74, 48, 37, 0.2) !important;
  transition: all 0.18s ease !important;
}

.stButton > button[kind="primary"]:hover {
  background: #3A241B !important;
  transform: translateY(-1px);
}

.stButton > button[kind="secondary"],
.stDownloadButton > button {
  background: #F7F4EF !important;
  color: #4A3025 !important;
  border: 1px solid #E2D5C5 !important;
  border-radius: 12px !important;
  font-weight: 600 !important;
  transition: all 0.18s ease !important;
}

.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover {
  background: #EFE7DC !important;
  border-color: #B98555 !important;
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
  background-color: #FAF8F5 !important;
  border-color: #E5D9C8 !important;
  border-radius: 12px !important;
}

[data-baseweb="tag"] {
  background-color: #E8D8C5 !important;
  color: #30251F !important;
  border-radius: 8px !important;
}

/* 6. Tabs & Metrics */
[data-baseweb="tab-list"] {
  gap: 8px;
  border-bottom: 1px solid #EBE3D7 !important;
}

[data-baseweb="tab"] {
  border-radius: 10px 10px 0 0 !important;
  color: #8C8178 !important;
  font-weight: 600 !important;
}

[aria-selected="true"][data-baseweb="tab"] {
  color: #4A3025 !important;
  border-bottom-color: #4A3025 !important;
}

[data-testid="stMetric"] {
  background: #FAF7F2;
  border: 1px solid #EBE3D7;
  border-radius: 14px;
  padding: 12px 14px;
}

[data-testid="stMetricLabel"] {
  color: #8C8178 !important;
  font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
  color: #30251F !important;
  font-weight: 700 !important;
}

/* 7. Dataframes */
[data-testid="stDataFrame"] {
  border-radius: 14px !important;
  overflow: hidden !important;
  border: 1px solid #EFE8DE !important;
}

/* 8. Custom iOS Coffee Components */
.ios-banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-radius: 18px;
  padding: 16px 22px;
  margin-bottom: 16px;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.035), 0 1px 3px rgba(48, 37, 31, 0.02);
}
.ios-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #B98555;
  background: #F7EFE5;
  padding: 4px 10px;
  border-radius: 999px;
}
.ios-banner-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: #30251F;
  margin-top: 6px;
  letter-spacing: -0.015em;
}
.ios-pill {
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

/* KPI Cards */
.sb-kpi, .ov-kpi {
  position: relative;
  overflow: hidden;
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-radius: 18px;
  padding: 18px 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.035), 0 1px 3px rgba(48, 37, 31, 0.02);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.sb-kpi:hover, .ov-kpi:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 26px rgba(74, 48, 37, 0.07), 0 2px 6px rgba(48, 37, 31, 0.03);
  border-color: #DFCEBA;
}
.ov-kpi::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: #B98555;
  opacity: 0.85;
}
.sb-kpi-top, .ov-kpi-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.sb-kpi-lbl, .ov-kpi-title {
  font-size: 0.78rem;
  font-weight: 600;
  color: #795548;
  letter-spacing: -0.005em;
}
.sb-kpi-ico {
  width: 34px;
  height: 34px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  flex: none;
}
.sb-kpi-val, .ov-kpi-val {
  font-size: 1.52rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.025em;
  line-height: 1.22;
  margin: 12px 0 6px;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}
.ov-kpi-val.sm, .sb-kpi-val.sm {
  font-size: 1.22rem;
}
.sb-kpi-sub, .ov-kpi-sub {
  font-size: 0.8rem;
  color: #8C8178;
  line-height: 1.4;
}
.ov-kpi-bar {
  height: 4px;
  border-radius: 999px;
  background: #F1ECE4;
  overflow: hidden;
  margin-top: 12px;
}
.ov-kpi-bar > span {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: #B98555;
}
.ov-kpi-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px solid #F2ECE3;
  font-size: 0.76rem;
  color: #8C8178;
}
.ov-kpi-foot b {
  color: #4A3025;
  font-weight: 600;
}

/* Section Headers */
.sec-wrap {
  margin: 24px 0 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 10px;
}
.sec-eye {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: #B98555;
  margin-bottom: 3px;
}
.sec-title {
  font-size: 1.12rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.015em;
  margin: 0;
}
.sec-title.lg {
  font-size: 1.24rem;
}
.sec-sub {
  font-size: 0.83rem;
  color: #8C8178;
  margin-top: 2px;
}
.sec-pill {
  background: #E8D8C5;
  color: #4A3025;
  font-size: 0.78rem;
  font-weight: 600;
  padding: 5px 12px;
  border-radius: 999px;
}

/* Box Headers & Mini Cards */
.ios-box-head {
  font-size: 0.96rem;
  font-weight: 700;
  color: #30251F;
  letter-spacing: -0.01em;
  line-height: 1.3;
}
.ios-box-sub {
  font-size: 0.8rem;
  color: #8C8178;
  margin-top: 2px;
  margin-bottom: 8px;
  line-height: 1.4;
}
.ios-peak-pill {
  background: #F7F4EF;
  border: 1px solid #EBE3D7;
  border-radius: 12px;
  padding: 7px 12px;
  font-size: 0.76rem;
  color: #30251F;
}
.ios-peak-pill span {
  color: #8C8178;
}
.ios-peak-pill b.caramel {
  color: #795548;
}
.ios-mini-lbl {
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #795548;
  text-align: center;
  margin-bottom: 2px;
}
.ov-mini-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
  margin-top: 10px;
  margin-bottom: 10px;
}
.ov-mini-box {
  background: #F7F4EF;
  border: 1px solid #EBE3D7;
  border-radius: 14px;
  padding: 11px 13px;
  transition: background 0.18s ease, border-color 0.18s ease;
}
.ov-mini-box:hover {
  background: #FBF8F4;
  border-color: #DFCEBA;
}
.ov-mini-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  font-size: 0.76rem;
  font-weight: 600;
  color: #30251F;
}
.ov-mini-pct {
  background: #E8D8C5;
  color: #4A3025;
  font-size: 0.7rem;
  font-weight: 700;
  padding: 1px 7px;
  border-radius: 999px;
}
.ov-mini-val {
  font-size: 0.96rem;
  font-weight: 700;
  color: #30251F;
  margin-top: 5px;
  font-variant-numeric: tabular-nums;
}
.ov-mini-sub {
  font-size: 0.73rem;
  color: #8C8178;
  margin-top: 2px;
}

/* Insight Strip & Cards */
.sb-insight {
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-left: 3.5px solid #B98555;
  border-radius: 14px;
  padding: 12px 16px;
  margin: 10px 0 6px;
  font-size: 0.85rem;
  color: #4A3025;
  line-height: 1.5;
  box-shadow: 0 2px 10px rgba(48, 37, 31, 0.025);
}
.sb-icard {
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-radius: 16px;
  padding: 16px 18px;
  height: 100%;
  box-shadow: 0 3px 14px rgba(48, 37, 31, 0.03);
}
.sb-icard-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 0.76rem;
  font-weight: 600;
  color: #8C8178;
}
.sb-icard-val {
  font-size: 1.08rem;
  font-weight: 700;
  color: #30251F;
  margin: 8px 0 3px;
}
.sb-icard-sub {
  font-size: 0.79rem;
  color: #795548;
}

/* Header & Stepper (Upload & Error State) */
.sb-hdr {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  background: #FFFEFC;
  border: 1px solid #EBE3D7;
  border-radius: 18px;
  padding: 16px 22px;
  margin-bottom: 16px;
  box-shadow: 0 4px 18px rgba(48, 37, 31, 0.035);
}
.sb-hdr-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.sb-hdr-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: #30251F;
}
.sb-hdr-sub {
  font-size: 0.84rem;
  color: #8C8178;
}
.sb-chip {
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  background: #FBECEB;
  color: #B44C43;
}
.sb-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
}
.sb-step {
  flex: 1;
  min-width: 110px;
  padding: 9px 14px;
  border-radius: 12px;
  background: #F7F4EF;
  border: 1px solid #EBE3D7;
  font-size: 0.8rem;
  font-weight: 600;
  color: #8C8178;
  text-align: center;
}
.sb-step.on {
  background: #4A3025;
  border-color: #4A3025;
  color: #FFFEFC;
}
.sb-step.done {
  background: #E8D8C5;
  border-color: #DFCEBA;
  color: #4A3025;
}
.hasil {
  border-radius: 16px;
  padding: 16px 20px;
  margin-bottom: 16px;
}
.hasil.ok {
  background: #EAF2EC;
  border: 1px solid #CBE0D1;
  color: #2E5A3C;
}
.hasil.gagal {
  background: #FBECEB;
  border: 1px solid #F0C9C5;
  color: #9C3A32;
}
.hasil-t {
  font-size: 1rem;
  font-weight: 700;
}
.hasil-d {
  font-size: 0.84rem;
  margin-top: 2px;
}
</style>
"""


def apply_theme():
    st.markdown(_GLOBAL_IOS_COFFEE_CSS, unsafe_allow_html=True)


def chip(text: str, tone: str = "alert") -> str:
    return f'<span class="sb-chip">{html.escape(text)}</span>'


def header_html(judul: str, deskripsi: str = "", meta=(), logo_uri: str | None = None) -> str:
    logo = f'<img src="{logo_uri}" alt="Starbud" style="height:36px;width:auto">' if logo_uri else ""
    sub = f'<div class="sb-hdr-sub">{html.escape(deskripsi)}</div>' if deskripsi else ""
    chips = "".join(meta)
    return (
        f'<div class="sb-hdr">'
        f'<div class="sb-hdr-left">{logo}<div><div class="sb-hdr-title">{html.escape(judul)}</div>{sub}</div></div>'
        f'<div>{chips}</div>'
        f'</div>'
    )


def langkah(aktif: int, daftar: list[str]) -> str:
    items = []
    for i, nama in enumerate(daftar, start=1):
        cls = "on" if i == aktif else ("done" if i < aktif else "")
        items.append(f'<div class="sb-step {cls}">{i}. {html.escape(nama)}</div>')
    return f'<div class="sb-steps">{"".join(items)}</div>'


def section(judul: str, sub: str = "", eyebrow: str = "", besar: bool = False, badge: str | None = None):
    if not judul and not sub and not eyebrow and not badge:
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        return
    eye = f'<div class="sec-eye">{html.escape(eyebrow)}</div>' if eyebrow else ""
    sub_h = f'<div class="sec-sub">{html.escape(sub)}</div>' if sub else ""
    pill = f'<span class="sec-pill">{html.escape(badge)}</span>' if badge else ""
    cls = " lg" if besar else ""
    st.markdown(
        f'<div class="sec-wrap">'
        f'<div>{eye}<div class="sec-title{cls}">{html.escape(judul)}</div>{sub_h}</div>'
        f'{pill}'
        f'</div>',
        unsafe_allow_html=True,
    )


def kpi_card(
    judul: str,
    nilai: str,
    sub: str = "",
    ikon: str = "banknote",
    tone: str = "caramel",
    utama: bool = False,
    teks: bool = False,
):
    fg, bg = _TONE_COLOR.get(tone, _TONE_COLOR["caramel"])
    svg = _SVG_ICONS.get(ikon, _SVG_ICONS["banknote"])
    val_cls = " sm" if teks else ""
    border_style = "border-color:#DFCEBA;" if utama else ""
    st.markdown(
        f'<div class="sb-kpi" style="{border_style}">'
        f'<div class="sb-kpi-top">'
        f'<span class="sb-kpi-lbl">{html.escape(judul)}</span>'
        f'<span class="sb-kpi-ico" style="color:{fg};background:{bg}">{svg}</span>'
        f'</div>'
        f'<div class="sb-kpi-val{val_cls}">{html.escape(str(nilai))}</div>'
        f'<div class="sb-kpi-sub">{html.escape(sub)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def ov_kpi_card(
    judul: str,
    nilai: str,
    sub_html: str = "",
    foot_kiri: str = "",
    foot_kanan: str = "",
    sisi: str = "sales",
    tip: str = "",
    kecil: bool = False,
    pct: float = 0.0,
):
    ikon_map = {"sales": ("banknote", "brown"), "mix": ("receipt", "caramel"), "prod": ("bag", "sage")}
    ikon_key, tone_key = ikon_map.get(sisi, ("banknote", "caramel"))
    fg, bg = _TONE_COLOR.get(tone_key, _TONE_COLOR["caramel"])
    svg = _SVG_ICONS[ikon_key]
    val_cls = " sm" if kecil else ""
    bar_w = max(0.0, min(100.0, float(pct)))
    title_attr = f' title="{html.escape(tip)}"' if tip else ""
    st.markdown(
        f'<div class="ov-kpi"{title_attr}>'
        f'<div class="ov-kpi-head">'
        f'<span class="ov-kpi-title">{html.escape(judul)}</span>'
        f'<span class="sb-kpi-ico" style="color:{fg};background:{bg}">{svg}</span>'
        f'</div>'
        f'<div class="ov-kpi-val{val_cls}">{nilai}</div>'
        f'<div class="ov-kpi-sub">{sub_html}</div>'
        f'<div class="ov-kpi-bar"><span style="width:{bar_w:.1f}%"></span></div>'
        f'<div class="ov-kpi-foot"><span>{html.escape(foot_kiri)}</span><b>{html.escape(foot_kanan)}</b></div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def insight(teks_html: str):
    st.markdown(f'<div class="sb-insight">{teks_html}</div>', unsafe_allow_html=True)


def insight_card(judul: str, nilai: str, sub: str = "", ikon: str = "trophy", tone: str = "caramel"):
    fg, bg = _TONE_COLOR.get(tone, _TONE_COLOR["caramel"])
    svg = _SVG_ICONS.get(ikon, _SVG_ICONS["trophy"])
    st.markdown(
        f'<div class="sb-icard">'
        f'<div class="sb-icard-top">'
        f'<span>{html.escape(judul)}</span>'
        f'<span class="sb-kpi-ico" style="width:28px;height:28px;border-radius:9px;color:{fg};background:{bg}">{svg}</span>'
        f'</div>'
        f'<div class="sb-icard-val">{html.escape(str(nilai))}</div>'
        f'<div class="sb-icard-sub">{html.escape(sub)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def style_fig(fig, height: int = 340, legend: bool = True):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color="#30251F", size=12),
        margin=dict(l=10, r=12, t=42, b=12),
        showlegend=legend,
        separators=",.",
        hoverlabel=dict(
            bgcolor="#30251F",
            bordercolor="#4A3025",
            font=dict(color="#FFFEFC", size=12, family="Inter, sans-serif"),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11, color="#795548"),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#EBE3D7",
        tickfont=dict(color="#8C8178", size=11),
    )
    fig.update_yaxes(
        gridcolor="#F1ECE4",
        zeroline=False,
        tickfont=dict(color="#8C8178", size=11),
    )
    return fig
