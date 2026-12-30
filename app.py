"""IPL Analytics - premium dashboard. Run:  streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="IPL Analytics · 2008-2019", page_icon="🏏", layout="wide", initial_sidebar_state="expanded")

from ipl.config import *
from ipl.data import build_model, DataError
from ipl.context import make_ctx
from ipl.ui import inject_css
from ipl.pages import overview, teams, players, venues, explorer, about

inject_css()


@st.cache_resource(show_spinner="Loading IPL data…")
def load():
    return build_model()


try:
    model = load()
except DataError as e:
    st.error(f"**Data problem:** {e}")
    st.stop()

with st.sidebar:
    st.markdown(f"""<div style="padding:4px 0 10px 0"><div style="font-family:Oswald,sans-serif;font-size:1.7rem;font-weight:700;letter-spacing:.04em">
        <span style="color:{ORANGE}">IPL</span> <span style="color:{TEXT}">ANALYTICS</span></div>
        <div style="color:{MUTED};font-size:.78rem;letter-spacing:.14em">SEASONS 2008 - 2019</div></div>""", unsafe_allow_html=True)
    lo, hi = st.slider("Season range (applies to every page)", FIRST_SEASON, LAST_SEASON, (FIRST_SEASON, LAST_SEASON), key="season_range")
    st.caption("Historical data only - the dataset ends with the 2019 season.")
    st.divider()

ctx = make_ctx(model, lo, hi)


def _p(render):
    def run():
        render(ctx)
    return run


pages = [
    st.Page(_p(overview.render), title="IPL Overview", icon=":material/dashboard:", url_path="overview", default=True),
    st.Page(_p(teams.render), title="Team Analytics", icon=":material/groups:", url_path="teams"),
    st.Page(_p(players.render), title="Player Analytics", icon=":material/emoji_events:", url_path="players"),
    st.Page(_p(venues.render), title="Venue Analytics", icon=":material/stadium:", url_path="venues"),
    st.Page(_p(explorer.render), title="Match Explorer", icon=":material/manage_search:", url_path="matches"),
    st.Page(_p(about.render), title="Data Notes & Validation", icon=":material/fact_check:", url_path="validation"),
]
st.navigation(pages).run()
