from __future__ import annotations
import pandas as pd
import streamlit as st
from .. import charts as C
from ..ui import *
from ..config import *


def render(ctx):
    hero("Search every match", "Match Explorer", "Filter the full match list and open any match for its details.",
         [(f"Seasons {ctx.lo}-{ctx.hi}", "o"), ("756 matches · 2008-2019", "b")])
    fm = ctx.fm.copy()
    if fm.empty:
        st.warning("No matches in the selected seasons."); return
    fm["Match"] = fm.team1_name + " vs " + fm.team2_name
    a, b, c, d = st.columns(4)
    seasons = a.multiselect("Season", ctx.seasons, key="ex_season", placeholder="All seasons in range")
    teams = b.multiselect("Team (either side)", sorted(fm.team1_key.unique().tolist() + [k for k in fm.team2_key.unique() if k not in fm.team1_key.unique()], key=lambda k: ctx.name[k]),
                          format_func=lambda k: ctx.name[k], key="ex_team", placeholder="Any franchise")
    venues = c.multiselect("Venue", sorted(fm.venue.unique()), key="ex_venue", placeholder="Any venue")
    cities = d.multiselect("City", sorted(fm.city.unique()), key="ex_city", placeholder="Any city")
    e, f, g, h = st.columns(4)
    winners = e.multiselect("Winner", sorted(fm.winner_key.dropna().unique(), key=lambda k: ctx.name[k]), format_func=lambda k: ctx.name[k],
                            key="ex_win", placeholder="Any winner")
    results = f.multiselect("Result", ["Normal", "Tie", "No Result"], key="ex_res", placeholder="Any result",
                            help="Tie = decided by Super Over")
    toss = g.multiselect("Toss decision", ["Bat", "Field"], key="ex_toss", placeholder="Any")
    q = h.text_input("Search text", placeholder="player, team, venue…", key="ex_q")
    if seasons: fm = fm[fm.season.isin(seasons)]
    if teams: fm = fm[fm.team1_key.isin(teams) | fm.team2_key.isin(teams)]
    if venues: fm = fm[fm.venue.isin(venues)]
    if cities: fm = fm[fm.city.isin(cities)]
    if winners: fm = fm[fm.winner_key.isin(winners)]
    if results: fm = fm[fm.result_type.isin(results)]
    if toss: fm = fm[fm.toss_decision.isin(toss)]
    if q:
        hay = (fm.Match + " " + fm.venue + " " + fm.city + " " + fm.pom.fillna("") + " " + fm.winner_name.fillna("")).str.lower()
        fm = fm[hay.str.contains(q.lower(), regex=False)]
    kpi_row([("Matches found", len(fm), f"of {len(ctx.fm)} in range", ORANGE),
             ("Decided", int((fm.is_no_result == 0).sum()), "", BLUE), ("Super Overs", int(fm.is_tie.sum()), "", PURPLE),
             ("No result", int(fm.is_no_result.sum()), "", RED), ("D/L matches", int((fm.dl_applied == 1).sum()), "", GREEN)])
    if fm.empty:
        note("No matches match these filters.", warn=True); return
    fm = fm.sort_values(["date", "match_id"], ascending=False)
    tbl = pd.DataFrame({"Date": fm.date, "Season": fm.season, "Match": fm.Match, "Venue": fm.venue, "City": fm.city,
                        "Toss": fm.toss_winner_name + " → " + fm.toss_decision.str.lower(),
                        "Winner": fm.winner_name.fillna("-"), "Margin": fm.margin_text, "Result": fm.result_type.replace({"Tie": "Super Over"}),
                        "Player of the Match": fm.pom.fillna("-")}).reset_index(drop=True)
    st.markdown("**Matches** - click a row to open its match card")
    ev = st.dataframe(tbl, hide_index=True, width="stretch", height=430, on_select="rerun", selection_mode="single-row", key="ex_table",
                      column_config={"Date": st.column_config.DateColumn(format="DD MMM YYYY"), "Season": st.column_config.NumberColumn(format="%d")})
    rows = ev.selection.rows if ev and hasattr(ev, "selection") else []
    idx = rows[0] if rows else 0
    r = fm.iloc[idx]
    section("Match card", "selected row" if rows else "showing the first match - click a row above to change")
    ca = ctx.color[r.team1_key]; cb = ctx.color[r.team2_key]
    if ca == cb: cb = BLUE
    win = f"{r.winner_name} won by {r.margin_text}" if r.is_normal else (f"{r.winner_name} won the Super Over" if r.is_tie else "No result")
    wcol = ORANGE
    st.markdown(f'<div class="mcard"><div class="vs">{team_badge(r.team1_short, ca, 84)}<div style="font-family:Oswald;font-size:1.6rem;color:{MUTED}">VS</div>'
                f'{team_badge(r.team2_short, cb, 84)}</div><div class="res" style="color:{wcol}">{win}</div>'
                f'<div class="meta">{r.date:%A, %d %B %Y} · IPL {r.season}{" · FINAL (derived)" if r.is_final else ""}</div>'
                f'<div class="meta">{r.venue}, {r.city}, {r.country}</div>'
                f'<div class="meta">{r.toss_winner_name} won the toss and chose to {r.toss_decision.lower()}'
                f'{" · Duckworth-Lewis applied" if r.dl_applied else ""}</div>'
                f'<div class="meta">Player of the Match: <b style="color:{TEXT}">{r.pom if isinstance(r.pom, str) else "not awarded"}</b></div></div>',
                unsafe_allow_html=True)
    st.download_button("Download filtered matches (CSV)", tbl.to_csv(index=False).encode("utf-8"), "ipl_filtered_matches.csv", "text/csv")
    footer()
