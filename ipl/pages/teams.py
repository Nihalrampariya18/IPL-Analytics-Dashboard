from __future__ import annotations
import pandas as pd
import streamlit as st
from .. import metrics as M, charts as C
from ..ui import *
from ..config import *


def _name_hist(ctx, k):
    return ctx.model.teams.set_index("team_key").loc[k, "name_history"]


def render(ctx):
    hero("Franchise explorer", "Team Analytics", "Pick a franchise to see its record, toss behaviour, head-to-heads and how it compares.",
         [(f"Seasons {ctx.lo}-{ctx.hi}", "o"), ("Delhi & Rising Pune merged · Deccan ≠ Sunrisers", "p")])
    t = ctx.teams
    active = sorted(ctx.tm.team_key.unique(), key=lambda k: ctx.name[k])
    if not active:
        st.warning("No matches in the selected seasons."); return
    default = "MI" if "MI" in active else active[0]
    c1, c2 = st.columns([1.3, 2])
    with c1:
        key = st.selectbox("Franchise", active, index=active.index(default), format_func=lambda k: ctx.name[k], key="team_sel")
    tab1, tab2, tab3, tab4 = st.tabs(["Team profile", "Head-to-head", "Team comparison", "League matrix"])

    # ------------------------------------------------ profile
    with tab1:
        tmk = ctx.tm[ctx.tm.team_key == key]
        col = ctx.color[key]
        rec = M.team_table(tmk, t).iloc[0]
        ts = M.toss_stats(tmk)
        form = M.form_guide(tmk, key)
        row = t.set_index("team_key").loc[key]
        st.markdown(f'<div class="profile" style="border-left:5px solid {col}"><div>{team_badge(row.short, col, 96)}</div><div>'
                    f'<div class="nm">{row.team_name}</div><div class="sub">{row.name_history} · {row.franchise_city} · '
                    f'in the data {row.first_season}-{row.last_season} ({row.seasons_played} seasons)</div>'
                    f'<div class="sub" style="margin-top:8px">Last 5 in view (latest first):</div>{form_chips(form)}</div></div>',
                    unsafe_allow_html=True)
        kpi_row([("Matches", int(rec.matches), f"{int(rec.no_results)} no result", col),
                 ("Wins", int(rec.wins), f"{int(rec.losses)} losses", ORANGE),
                 ("Win %", pct_s(rec.win_pct), "of decided matches", BLUE),
                 ("Titles", int(rec.titles), f"{int(rec.finals)} finals", YELLOW),
                 ("Toss win %", pct_s(ts["toss_win_pct"]), f"{ts['toss_wins']} tosses won", PURPLE),
                 ("Chase vs bat-first", f"{pct_s(ts['chase_win_pct'],0)} / {pct_s(ts['bat_first_win_pct'],0)}", "win % chasing / batting first", GREEN)])
        section("Season-wise performance", "gold bars mark title seasons")
        show(C.team_season_chart(M.team_season_table(tmk, key), col), "t_season")
        section("Win distribution", "how this franchise wins: by runs when batting first, by wickets when chasing")
        show(C.margin_distribution(tmk, col), "t_margin")
        a, b = st.columns(2)
        with a:
            show(C.toss_outcome_chart(tmk, col), "t_toss")
        with b:
            s = M.team_season_table(tmk, key)
            st.markdown("**Season table**")
            st.dataframe(s[["season", "matches", "wins", "losses", "win_pct", "titles"]].rename(columns={
                "season": "Season", "matches": "Matches", "wins": "Wins", "losses": "Losses", "win_pct": "Win %", "titles": "Title"}),
                hide_index=True, width="stretch", height=300,
                column_config={"Win %": st.column_config.NumberColumn(format="percent"), "Season": st.column_config.NumberColumn(format="%d")})
        note(f"<b>Toss outcomes</b> use decided matches. Win rates by toss/batting order for a single franchise can rest on small samples - check <b>n</b> in the hover.")

    # ------------------------------------------------ h2h
    with tab2:
        opps = [k for k in active if k != key]
        with c2:
            opp = st.selectbox("Opponent", opps, index=0, format_func=lambda k: ctx.name[k], key="h2h_opp")
        h = M.head_to_head(ctx.tm, key, opp)
        s = M.h2h_summary(ctx.tm, key, opp)
        ca, cb = ctx.color[key], ctx.color[opp]
        if ca == cb: cb = BLUE
        st.markdown(f'<div class="mcard"><div class="vs">{team_badge(ctx.short[key], ca, 84)}'
                    f'<div style="text-align:center"><div style="font-family:Oswald;font-size:2.6rem;font-weight:700">'
                    f'<span style="color:{ca}">{s["a_wins"]}</span> <span style="color:{MUTED};font-size:1.4rem">-</span> '
                    f'<span style="color:{cb}">{s["b_wins"]}</span></div><div class="meta">{s["matches"]} matches'
                    f'{" · "+str(s["no_results"])+" no result" if s["no_results"] else ""}</div></div>{team_badge(ctx.short[opp], cb, 84)}</div></div>',
                    unsafe_allow_html=True)
        if s["matches"] == 0:
            note("These franchises did not meet in the selected seasons.", warn=True)
        else:
            a, b = st.columns([1.4, 1])
            with a: show(C.h2h_chart(h, ctx.name[key], ctx.name[opp], ca, cb), "h2h_chart")
            with b:
                st.markdown("**Who wins when?**")
                st.dataframe(pd.DataFrame({
                    "": [ctx.name[key], ctx.name[opp]],
                    "Win %": [s["a_wins"] / max(s["a_wins"] + s["b_wins"], 1), s["b_wins"] / max(s["a_wins"] + s["b_wins"], 1)],
                    "Wins": [s["a_wins"], s["b_wins"]]}), hide_index=True, width="stretch",
                    column_config={"Win %": st.column_config.NumberColumn(format="percent")})
            m = h.merge(ctx.fm[["match_id", "winner_name", "pom", "toss_winner_name", "team1_name", "team2_name"]], on="match_id")
            m["Match"] = m.team1_name + " vs " + m.team2_name
            m["Result"] = m.winner_name.fillna("No result") + " - " + m.margin_text
            st.markdown("**All meetings**")
            st.dataframe(m.sort_values("date", ascending=False)[["date", "season", "Match", "venue", "Result", "pom"]].rename(columns={
                "date": "Date", "season": "Season", "venue": "Venue", "pom": "Player of the Match"}), hide_index=True, width="stretch",
                column_config={"Date": st.column_config.DateColumn(format="DD MMM YYYY"), "Season": st.column_config.NumberColumn(format="%d")})

    # ------------------------------------------------ compare
    with tab3:
        sel = st.multiselect("Compare up to 4 franchises", active, default=[k for k in ["MI", "CSK"] if k in active][:2] or active[:2],
                             format_func=lambda k: ctx.name[k], max_selections=4, key="cmp_sel")
        if len(sel) < 2:
            note("Pick at least two franchises.", warn=True)
        else:
            cmp = M.team_compare(ctx.tm, sel)
            colors = dict(ctx.color)
            # avoid near-identical colours
            used = []
            for k in sel:
                if colors[k] in used: colors[k] = SEQ[len(used) % len(SEQ)]
                used.append(colors[k])
            a, b = st.columns([1, 1])
            with a: show(C.team_radar(cmp, ctx.name, colors), "cmp_radar")
            with b: show(C.compare_bars(cmp, ctx.name, colors, ["Win %", "Toss Win %", "Bat-First Win %", "Chase Win %"], "Rates", True), "cmp_rates")
            show(C.compare_bars(cmp, ctx.name, colors, ["Matches", "Wins", "Titles", "Finals"], "Volumes"), "cmp_vol")
            d = cmp.copy(); d.insert(1, "Franchise", d.team_key.map(ctx.name)); d = d.drop(columns="team_key")
            fmt = {c: st.column_config.NumberColumn(format="percent") for c in ["Win %", "Toss Win %", "Bat-First Win %", "Chase Win %", "Toss Win Conversion %"]}
            st.dataframe(d, hide_index=True, width="stretch", column_config=fmt)

    # ------------------------------------------------ matrix
    with tab4:
        show(C.h2h_heatmap(M.h2h_matrix(ctx.tm), t), "h2h_heat")
        note("Read across a row: the row franchise's win % against each column franchise (decided matches only, selected seasons). "
             "Blank = never met. Small samples (e.g. Kochi: one season) swing wildly.")
    footer()
