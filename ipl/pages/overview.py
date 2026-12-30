from __future__ import annotations
import streamlit as st
from .. import metrics as M, charts as C
from ..ui import *
from ..config import *


def render(ctx):
    k = M.league_kpis(ctx.fm, ctx.tm, ctx.aw)
    ts = M.toss_stats(ctx.tm)
    hero("Season 2008 - 2019 · 756 matches", "IPL Overview",
         "The league at a glance: volume, power rankings, toss strategy and how matches were won.",
         [(f"Seasons {ctx.lo}-{ctx.hi}", "o"), (f"{k['matches']} matches in view", "b"), ("Franchise-level (name changes merged)", "p")])
    note(DATA_NOTE)
    if ctx.fm.empty:
        st.warning("No matches in the selected seasons."); return
    kpi_row([("Matches", f"{k['matches']:,}", f"{k['decided']} decided · {k['no_results']} no result", ORANGE),
             ("Seasons", k["seasons"], f"{ctx.lo} - {ctx.hi}", BLUE),
             ("Franchises", k["franchises"], "merged from historical team names", PURPLE),
             ("Venues", k["venues"], f"in {k['cities']} cities", GREEN),
             ("POM winners", k["players_awarded"], f"{len(ctx.aw)} awards", ORANGE),
             ("Chasing wins", pct_s(ts["chase_win_pct"]), f"batting first: {pct_s(ts['bat_first_win_pct'])}", BLUE)])

    tt = M.team_table(ctx.tm, ctx.model.teams)
    section("Volume & power rankings", "matches per season and the all-time wins table")
    a, b = st.columns([1.05, 1])
    with a:
        show(C.matches_by_season(ctx.fm), "ov_mps")
    with b:
        show(C.wins_leaderboard(tt), "ov_wins")

    section("Season champions", "derived: the winner of each season's last-dated match (the data has no stage column)")
    s = ctx.model.seasons
    s = s[(s.season >= ctx.lo) & (s.season <= ctx.hi)]
    for i in range(0, len(s), 6):
        cols = st.columns(6)
        for col, r in zip(cols, s.iloc[i:i + 6].itertuples()):
            with col:
                st.markdown(f'<div class="champ" style="--ac:{ctx.color[r.champion_key]}"><div class="y">{r.season}</div>'
                            f'<div style="margin-top:6px">{team_badge(ctx.short[r.champion_key], ctx.color[r.champion_key], 54)}</div>'
                            f'<div class="n">{ctx.name[r.champion_key]}</div></div>', unsafe_allow_html=True)

    section("Toss decision analysis", "do captains prefer to chase, and does it pay off?")
    a, b, c = st.columns(3)
    with a: show(C.toss_decision_trend(ctx.fm), "ov_tdt")
    with b: show(C.toss_decision_outcome(ctx.fm), "ov_tdo")
    with c: show(C.result_distribution(ctx.fm), "ov_res")
    note(f"Toss winners won <b>{pct_s(ts['toss_win_conversion'])}</b> of normal-result matches - barely better than a coin flip. "
         f"They chose to field <b>{pct_s(ts['chose_field_pct'])}</b> of the time. (Ties and no-results are excluded; batting order is derived from the toss.)")

    section("Season-wise trends", "batting-order balance and margins of victory")
    a, b = st.columns(2)
    with a: show(C.batting_order_trend(ctx.fm), "ov_bot")
    with b: show(C.margin_by_season(ctx.fm), "ov_mar")
    st.markdown("**Franchise table**")
    d = tt[["team_name", "matches", "wins", "losses", "no_results", "win_pct", "titles", "finals"]].rename(columns={
        "team_name": "Franchise", "matches": "Matches", "wins": "Wins", "losses": "Losses", "no_results": "No result",
        "win_pct": "Win %", "titles": "Titles", "finals": "Finals"})
    st.dataframe(d, hide_index=True, width="stretch", column_config={
        "Win %": st.column_config.NumberColumn("Win %", format="percent")})
    footer()
