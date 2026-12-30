"""UI building blocks: global CSS, KPI cards, badges, avatars, notes."""
from __future__ import annotations
import html
import streamlit as st
from .config import *

FONT = "'Inter','Segoe UI',system-ui,-apple-system,sans-serif"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Oswald:wght@500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family:{FONT}; }}
.stApp {{ background: radial-gradient(1200px 600px at 85% -10%, rgba(56,189,248,.10), transparent 60%),
                     radial-gradient(900px 500px at -5% 0%, rgba(255,159,28,.09), transparent 55%),
                     radial-gradient(800px 500px at 50% 110%, rgba(167,139,250,.08), transparent 60%), {BG}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1500px; }}
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg,{BG2} 0%,{BG} 100%); border-right:1px solid {BORDER}; }}
section[data-testid="stSidebar"] .block-container {{ padding-top: 1rem; }}
h1,h2,h3,h4 {{ color:{TEXT}; letter-spacing:-.01em; }}

/* hero */
.hero {{ position:relative; overflow:hidden; border:1px solid {BORDER}; border-radius:20px; padding:26px 30px; margin-bottom:18px;
        background: linear-gradient(120deg, rgba(255,159,28,.14) 0%, rgba(23,32,51,.95) 38%, rgba(56,189,248,.10) 100%); }}
.hero:before {{ content:""; position:absolute; inset:0; background:
        repeating-linear-gradient(115deg, rgba(255,255,255,.025) 0 2px, transparent 2px 14px); pointer-events:none; }}
.hero .eyebrow {{ color:{ORANGE}; font-weight:700; letter-spacing:.18em; font-size:.72rem; text-transform:uppercase; }}
.hero h1 {{ margin:.25rem 0 .2rem 0; font-family:'Oswald',{FONT}; font-weight:700; font-size:2.35rem; letter-spacing:.01em; text-transform:uppercase; }}
.hero p {{ color:{MUTED}; margin:0; font-size:.98rem; max-width:900px; }}
.chips {{ margin-top:14px; display:flex; flex-wrap:wrap; gap:8px; }}
.chip {{ display:inline-flex; align-items:center; gap:6px; padding:5px 12px; border-radius:999px; font-size:.78rem; font-weight:600;
        background:rgba(148,163,184,.10); border:1px solid {BORDER}; color:{TEXT}; transition:all .2s ease; }}
.chip:hover {{ border-color:{ORANGE}; transform:translateY(-1px); }}
.chip.o {{ color:{ORANGE}; }} .chip.b {{ color:{BLUE}; }} .chip.p {{ color:{PURPLE}; }}

/* KPI cards */
.kpi-grid {{ display:grid; gap:14px; margin:4px 0 8px 0; }}
.kpi {{ position:relative; overflow:hidden; background:linear-gradient(180deg,{CARD_HI} 0%,{CARD} 100%); border:1px solid {BORDER};
       border-radius:16px; padding:16px 18px 14px 18px; transition:transform .22s ease, border-color .22s ease, box-shadow .22s ease; }}
.kpi:hover {{ transform:translateY(-4px); border-color:var(--ac); box-shadow:0 12px 30px -12px var(--ac); }}
.kpi:before {{ content:""; position:absolute; left:0; top:0; height:3px; width:100%; background:linear-gradient(90deg,var(--ac),transparent); }}
.kpi .l {{ color:{MUTED}; font-size:.72rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }}
.kpi .v {{ color:{TEXT}; font-family:'Oswald',{FONT}; font-size:2.25rem; font-weight:600; line-height:1.15; margin-top:4px; }}
.kpi .s {{ color:{MUTED}; font-size:.78rem; margin-top:2px; min-height:1.1em; }}

/* sections / cards */
.sec {{ display:flex; align-items:baseline; gap:12px; margin:26px 0 6px 0; }}
.sec h3 {{ margin:0; font-size:1.12rem; font-weight:700; }}
.sec .bar {{ width:4px; height:18px; border-radius:4px; background:linear-gradient(180deg,{ORANGE},{BLUE}); align-self:center; }}
.sec span {{ color:{MUTED}; font-size:.84rem; }}
.note {{ border:1px solid {BORDER}; border-left:4px solid {BLUE}; background:rgba(56,189,248,.06); border-radius:10px; padding:10px 14px;
        color:#CBD5E1; font-size:.86rem; margin:8px 0 12px 0; }}
.note.warn {{ border-left-color:{ORANGE}; background:rgba(255,159,28,.07); }}
.note b {{ color:{TEXT}; }}
div[data-testid="stPlotlyChart"] {{ background:linear-gradient(180deg,rgba(30,42,68,.55),rgba(23,32,51,.55)); border:1px solid {BORDER};
        border-radius:16px; padding:8px 8px 2px 8px; transition:border-color .2s ease, box-shadow .2s ease; }}
div[data-testid="stPlotlyChart"]:hover {{ border-color:#33466b; box-shadow:0 10px 30px -18px {BLUE}; }}
div[data-testid="stDataFrame"] {{ border:1px solid {BORDER}; border-radius:14px; overflow:hidden; }}

/* profile / badges */
.profile {{ display:flex; gap:22px; align-items:center; background:linear-gradient(120deg,{CARD_HI},{CARD}); border:1px solid {BORDER};
           border-radius:20px; padding:20px 26px; margin:6px 0 14px 0; }}
.profile .nm {{ font-family:'Oswald',{FONT}; font-size:1.9rem; font-weight:700; text-transform:uppercase; letter-spacing:.01em; line-height:1.1; }}
.profile .sub {{ color:{MUTED}; font-size:.9rem; margin-top:4px; }}
.form {{ display:inline-flex; gap:6px; margin-top:10px; }}
.form i {{ font-style:normal; width:26px; height:26px; border-radius:7px; display:inline-flex; align-items:center; justify-content:center;
          font-size:.74rem; font-weight:800; color:#0B1120; }}
.form i.W {{ background:{GREEN}; }} .form i.L {{ background:{RED}; }} .form i.N {{ background:{DIM}; color:{TEXT}; }}
.champ {{ background:linear-gradient(180deg,{CARD_HI},{CARD}); border:1px solid {BORDER}; border-radius:14px; padding:12px 10px; text-align:center;
         transition:transform .2s ease, border-color .2s ease; height:100%; }}
.champ:hover {{ transform:translateY(-3px); border-color:var(--ac); }}
.champ .y {{ color:{MUTED}; font-size:.72rem; font-weight:700; letter-spacing:.12em; }}
.champ .n {{ color:{TEXT}; font-size:.8rem; font-weight:600; margin-top:6px; line-height:1.2; min-height:2.4em; }}
.mcard {{ background:linear-gradient(120deg,{CARD_HI},{CARD}); border:1px solid {BORDER}; border-radius:20px; padding:20px 26px; }}
.mcard .vs {{ display:flex; align-items:center; justify-content:center; gap:26px; }}
.mcard .res {{ text-align:center; font-family:'Oswald',{FONT}; font-size:1.5rem; margin-top:10px; }}
.mcard .meta {{ text-align:center; color:{MUTED}; font-size:.88rem; margin-top:4px; }}
/* widgets */
div[data-baseweb="select"] > div {{ background:{CARD}; border-color:{BORDER}; border-radius:12px; transition:border-color .2s; }}
div[data-baseweb="select"] > div:hover {{ border-color:{ORANGE}; }}
.stTabs [data-baseweb="tab-list"] {{ gap:6px; border-bottom:1px solid {BORDER}; }}
.stTabs [data-baseweb="tab"] {{ background:transparent; border-radius:10px 10px 0 0; color:{MUTED}; font-weight:600; padding:8px 16px; transition:color .2s; }}
.stTabs [aria-selected="true"] {{ color:{ORANGE}; }}
.stButton>button, .stDownloadButton>button {{ border-radius:12px; border:1px solid {BORDER}; background:{CARD}; color:{TEXT}; transition:all .2s ease; }}
.stButton>button:hover, .stDownloadButton>button:hover {{ border-color:{ORANGE}; color:{ORANGE}; transform:translateY(-1px); }}
.footer {{ color:{DIM}; font-size:.76rem; text-align:center; margin-top:34px; }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(eyebrow: str, title: str, subtitle: str, chips: list[tuple[str, str]] | None = None):
    chip_html = "".join(f'<span class="chip {c}">{html.escape(t)}</span>' for t, c in (chips or []))
    st.markdown(f'<div class="hero"><div class="eyebrow">{html.escape(eyebrow)}</div><h1>{html.escape(title)}</h1>'
                f'<p>{html.escape(subtitle)}</p><div class="chips">{chip_html}</div></div>', unsafe_allow_html=True)


def kpi_row(items: list[tuple]):
    """items: (label, value, sub, accent)"""
    cards = ""
    for it in items:
        label, value, sub, accent = (list(it) + ["", ORANGE])[:4] if len(it) < 4 else it
        cards += (f'<div class="kpi" style="--ac:{accent}"><div class="l">{html.escape(str(label))}</div>'
                  f'<div class="v">{html.escape(str(value))}</div><div class="s">{html.escape(str(sub))}</div></div>')
    st.markdown(f'<div class="kpi-grid" style="grid-template-columns:repeat({len(items)},minmax(0,1fr))">{cards}</div>',
                unsafe_allow_html=True)


def section(title: str, caption: str = ""):
    st.markdown(f'<div class="sec"><div class="bar"></div><h3>{html.escape(title)}</h3><span>{html.escape(caption)}</span></div>',
                unsafe_allow_html=True)


def note(text: str, warn: bool = False):
    st.markdown(f'<div class="note {"warn" if warn else ""}">{text}</div>', unsafe_allow_html=True)


def team_badge(short: str, color: str, size: int = 72) -> str:
    fs = int(size * (0.30 if len(short) <= 3 else 0.24))
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><linearGradient id="g{short}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{color}"/>'
            f'<stop offset="1" stop-color="{BLUE}"/></linearGradient></defs>'
            f'<circle cx="50" cy="50" r="46" fill="{BG}" stroke="url(#g{short})" stroke-width="5"/>'
            f'<text x="50" y="{50 + fs * 0.36}" text-anchor="middle" font-family="Oswald,Segoe UI,Arial" font-weight="700" '
            f'font-size="{fs * 100 / size * 1.0:.0f}" fill="{TEXT}">{html.escape(short)}</text></svg>')


def avatar(initials: str, size: int = 96) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><linearGradient id="av" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ORANGE}"/>'
            f'<stop offset="1" stop-color="{BLUE}"/></linearGradient></defs><rect width="100" height="100" rx="26" fill="url(#av)"/>'
            f'<text x="50" y="64" text-anchor="middle" font-family="Oswald,Segoe UI,Arial" font-weight="700" font-size="40" '
            f'fill="{BG}">{html.escape(initials)}</text></svg>')


def form_chips(form: list[str]) -> str:
    return '<div class="form">' + "".join(f'<i class="{f}">{f}</i>' for f in form) + "</div>"


def show(fig, key: str | None = None):
    st.plotly_chart(fig, width="stretch", key=key, config={"displayModeBar": False, "responsive": True})


def footer():
    st.markdown('<div class="footer">IPL Analytics · Data: matches_clean.csv, seasons 2008-2019 · Team colours approximate, '
                'badges and avatars generated (no official logos or photographs) · Built with Streamlit + Plotly</div>',
                unsafe_allow_html=True)


def pct_s(x, d=1):
    return "-" if x is None or x != x else f"{x*100:.{d}f}%"
