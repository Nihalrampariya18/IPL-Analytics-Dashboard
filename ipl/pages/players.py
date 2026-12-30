from __future__ import annotations
import pandas as pd
import streamlit as st
from .. import metrics as M, charts as C
from ..ui import *
from ..config import *


def _teams_str(teams, short, n=4):
    return ", ".join(f"{short[k]} {c}" for k, c in teams[:n]) + ("…" if len(teams) > n else "")


def render(ctx):
    hero("Player of the Match", "Player Analytics", "Award counts, history and comparisons - built only from what the data records.",
         [(f"Seasons {ctx.lo}-{ctx.hi}", "o"), ("No batting / bowling data exists", "p"), ("Team = winning side of the awarded match", "b")])
    note("<b>What this page can and cannot show.</b> The dataset records one <b>Player of the Match</b> per decided match - no runs, wickets, "
         "strike rates, roles, photographs or squads. Only players who won at least one award appear. A player's 'team' is the "
         "<b>winning side</b> of the match they were awarded in (a proxy - a POM can occasionally play for the losing side). "
         "Avatars are generated from initials.", warn=True)
    model = ctx.model
    c1, c2 = st.columns([1, 1.4])
    with c1:
        fteams = st.multiselect("Only awards for winning side…", sorted(ctx.aw.award_team_key.unique(), key=lambda k: ctx.name[k]),
                                format_func=lambda k: ctx.name[k], key="pl_teams", placeholder="All franchises")
    aw = ctx.aw[ctx.aw.award_team_key.isin(fteams)] if fteams else ctx.aw
    if aw.empty:
        st.warning("No awards for this selection."); return
    pt = M.player_table(aw, model.players)
    top = pt.iloc[0]
    kpi_row([("Awards", len(aw), "decided matches with a POM", ORANGE), ("Players", len(pt), "distinct award winners", BLUE),
             ("Most awards", int(top.awards), top.display_name, PURPLE),
             ("One-time winners", int((pt.awards == 1).sum()), f"{(pt.awards == 1).mean()*100:.0f}% of players", GREEN),
             ("Finals awards", int(aw.is_final.sum()), "derived finals", YELLOW)])
    tab1, tab2, tab3, tab4 = st.tabs(["Leaderboard", "Player profile", "Compare players", "Explore"])
    short = ctx.short

    with tab1:
        a, b = st.columns([1, 1.15])
        with a:
            n = st.slider("Show top", 5, 30, 15, key="pl_topn")
            show(C.player_leaderboard(pt, n), "pl_lb")
        with b:
            q = st.text_input("Search player", placeholder="e.g. Gayle, Kohli, Dhoni…", key="pl_q")
            d = pt if not q else pt[pt.display_name.str.contains(q, case=False, regex=False)]
            tbl = pd.DataFrame({"Rank": d["rank"], "Player": d.display_name, "Awards": d.awards, "Seasons": d.seasons,
                                "Active (awards)": d["first"].astype(str) + "–" + d["last"].astype(str), "Peak season": d.peak,
                                "Finals": d.finals, "Winning side (awards)": d.teams.map(lambda t: _teams_str(t, short))})
            st.dataframe(tbl, hide_index=True, width="stretch", height=560, column_config={
                "Awards": st.column_config.ProgressColumn("Awards", min_value=0, max_value=int(pt.awards.max()), format="%d")})
            st.caption(f"{len(d)} player(s) shown")

    with tab2:
        q = st.text_input("Filter the list", placeholder="type part of a name", key="pl_prof_q")
        opts = pt if not q else pt[pt.display_name.str.contains(q, case=False, regex=False)]
        if opts.empty:
            st.info("No player matches that search."); return
        pk = st.selectbox("Player", opts.player.tolist(), format_func=lambda p: f"{pt.set_index('player').loc[p,'display_name']}  ({pt.set_index('player').loc[p,'awards']} awards)", key="pl_sel")
        r = pt.set_index("player").loc[pk]
        pa = aw[aw.player == pk]
        topteam = r.teams[0][0]
        chips = "".join(f'<span class="chip" style="border-color:{ctx.color[k]};color:{ctx.color[k]}">{ctx.short[k]} · {n}</span>' for k, n in r.teams)
        st.markdown(f'<div class="profile"><div>{avatar(r.initials, 104)}</div><div><div class="nm">{r.display_name}</div>'
                    f'<div class="sub">Player of the Match · {r["first"]}–{r["last"]} · rank #{r["rank"]} of {len(pt)} by awards</div>'
                    f'<div class="chips">{chips}</div><div class="sub" style="margin-top:8px;font-size:.78rem">Chips: awards by winning side of the match (proxy for team).</div></div></div>',
                    unsafe_allow_html=True)
        kpi_row([("Awards", int(r.awards), f"{r.share*100:.1f}% of all awards in view", ORANGE), ("Seasons with award", int(r.seasons), f"{r['first']}-{r['last']}", BLUE),
                 ("Peak season", int(r.peak), "awards in one season", PURPLE), ("Finals awards", int(r.finals), "derived finals", YELLOW),
                 ("Franchises", int(r.n_teams), "winning sides", GREEN)])
        a, b = st.columns([1.5, 1])
        with a: show(C.awards_by_season(pa, ctx.seasons, ctx.color[topteam]), "pl_season")
        with b: show(C.awards_by_team(pa, ctx.teams), "pl_team")
        st.markdown("**Award history**")
        h = pa.sort_values("date", ascending=False)
        st.dataframe(pd.DataFrame({"Date": h.date, "Season": h.season, "Match": h.match_label, "Venue": h.venue,
                                   "Winning side": h.award_team_name_played, "Margin": h.margin_text, "Final": h.is_final.map({1: "★", 0: ""})}),
                     hide_index=True, width="stretch", column_config={
                         "Date": st.column_config.DateColumn(format="DD MMM YYYY"), "Season": st.column_config.NumberColumn(format="%d")})

    with tab3:
        names = pt.set_index("player").display_name
        ca, cb = st.columns(2)
        pa_k = ca.selectbox("Player A", pt.player.tolist(), index=0, format_func=names.get, key="pl_a")
        pb_k = cb.selectbox("Player B", pt.player.tolist(), index=min(1, len(pt) - 1), format_func=names.get, key="pl_b")
        ra, rb = pt.set_index("player").loc[pa_k], pt.set_index("player").loc[pb_k]
        if pa_k == pb_k:
            note("Choose two different players.", warn=True)
        else:
            x1, x2 = st.columns(2)
            for col, r, accent in [(x1, ra, ORANGE), (x2, rb, BLUE)]:
                with col:
                    st.markdown(f'<div class="profile" style="border-left:5px solid {accent}"><div>{avatar(r.initials, 72)}</div><div>'
                                f'<div class="nm" style="font-size:1.4rem">{r.display_name}</div><div class="sub">{int(r.awards)} awards · {r["first"]}–{r["last"]}</div></div></div>', unsafe_allow_html=True)
            rows = [("Awards", ra.awards, rb.awards, "{:.0f}"), ("Seasons with award", ra.seasons, rb.seasons, "{:.0f}"),
                    ("Peak season awards", ra.peak, rb.peak, "{:.0f}"), ("Finals awards", ra.finals, rb.finals, "{:.0f}"),
                    ("Share of all awards", ra.share, rb.share, "{:.1%}"), ("Franchises (winning side)", ra.n_teams, rb.n_teams, "{:.0f}")]
            df = pd.DataFrame([{"Metric": m, names[pa_k]: f.format(a), "Lead": "◀" if a > b else ("▶" if b > a else "="), names[pb_k]: f.format(b)} for m, a, b, f in rows])
            st.dataframe(df, hide_index=True, width="stretch")
            show(C.player_compare(aw, pa_k, pb_k, names[pa_k], names[pb_k], ctx.seasons), "pl_cmp")

    with tab4:
        a, b = st.columns([1.4, 1])
        with a: show(C.awards_heatmap(aw, pt, ctx.seasons, 15), "pl_heat")
        with b: show(C.awards_distribution(pt), "pl_dist")
    footer()
