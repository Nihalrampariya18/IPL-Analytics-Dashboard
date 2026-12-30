from __future__ import annotations
import pandas as pd
import streamlit as st
from .. import metrics as M, charts as C
from ..ui import *
from ..config import *


def render(ctx):
    hero("Grounds & cities", "Venue Analytics", "Where the league was played, how venues behave, and which grounds favour chasing.",
         [(f"Seasons {ctx.lo}-{ctx.hi}", "o"), ("41 raw spellings → 34 venues", "p"), ("India · South Africa (2009) · UAE (2014)", "b")])
    if ctx.fm.empty:
        st.warning("No matches in the selected seasons."); return
    countries = sorted(ctx.fm.country.unique())
    c1, c2 = st.columns([1.2, 1])
    with c1:
        sel_c = st.multiselect("Country", countries, default=countries, key="v_country")
    fm = ctx.fm[ctx.fm.country.isin(sel_c)]
    tm = ctx.tm[ctx.tm.venue.isin(fm.venue.unique())]
    if fm.empty:
        st.info("Select at least one country."); return
    vt = M.venue_table(fm, tm)
    kpi_row([("Venues", len(vt), f"{fm.city.nunique()} cities", ORANGE), ("Matches", len(fm), f"{fm.country.nunique()} countries", BLUE),
             ("Busiest venue", int(vt.iloc[0].matches), f"{vt.iloc[0].venue_short} · {vt.iloc[0].city}", PURPLE),
             ("Abroad", int((fm.country != 'India').sum()), "matches in South Africa / UAE", GREEN),
             ("Avg matches / venue", f"{len(fm)/len(vt):.1f}", "", YELLOW)])
    tab1, tab2, tab3, tab4 = st.tabs(["Where matches were played", "Season trends", "Venue comparison", "Venue table"])
    with tab1:
        a, b = st.columns([1, 1])
        with a: show(C.venue_bar(vt, 15), "v_bar")
        with b: show(C.city_bar(fm, 15), "v_city")
        a, b = st.columns([1.1, 1])
        with a: show(C.venue_treemap(fm), "v_tree")
        with b: show(C.venue_map(fm, ctx.model.cities), "v_map")
        note("Map positions are <b>approximate city centres added as a supplementary reference file</b> (data/city_coordinates.csv) - "
             "your dataset has no coordinates. Venues in the same city share one bubble.")
    with tab2:
        show(C.venue_season_heat(fm, vt, 12), "v_heat")
        g = fm.groupby(["season", "region"]).size().rename("n").reset_index()
        import plotly.express as px
        fig = px.bar(g, x="season", y="n", color="region", color_discrete_map={"India": ORANGE, "Overseas": PURPLE})
        fig.update_xaxes(type="category", title=None); fig.update_yaxes(title=None)
        show(C.style(fig, 320, "Matches in India vs overseas by season", legend=True), "v_region")
        show(C.venue_chase_bar(vt, 10, 15), "v_chase")
    with tab3:
        options = vt.venue.tolist()
        lab = dict(zip(vt.venue, vt.venue_short + " · " + vt.city))
        sel = st.multiselect("Choose 2-4 venues", options, default=options[:3], max_selections=4, format_func=lab.get, key="v_cmp")
        if len(sel) < 2:
            note("Pick at least two venues.", warn=True)
        else:
            show(C.venue_compare(vt, sel), "v_cmp_chart")
            d = vt[vt.venue.isin(sel)]
            st.dataframe(pd.DataFrame({"Venue": d.venue_short + " · " + d.city, "Matches": d.matches, "Bat-first win %": d.bat_first_win_pct,
                                       "Chase win %": d.chase_win_pct, "Chose field %": d.chose_field_pct,
                                       "Avg win (runs)": d.avg_runs_margin, "Avg wkts in hand": d.avg_wkts_margin, "Super Overs": d.super_overs}),
                         hide_index=True, width="stretch",
                         column_config={c: st.column_config.NumberColumn(format="percent") for c in ["Bat-first win %", "Chase win %", "Chose field %"]}
                         | {"Avg win (runs)": st.column_config.NumberColumn(format="%.1f"), "Avg wkts in hand": st.column_config.NumberColumn(format="%.1f")})
            note("Venue win rates use normal-result matches only; with fewer than ~15 matches treat the percentages as indicative.")
    with tab4:
        st.dataframe(pd.DataFrame({"Venue": vt.venue, "City": vt.city, "Country": vt.country, "Matches": vt.matches,
                                   "Bat-first win %": vt.bat_first_win_pct, "Chase win %": vt.chase_win_pct,
                                   "Chase advantage (pp)": vt.chase_adv_pp, "Toss winners fielding": vt.chose_field_pct,
                                   "Avg win (runs)": vt.avg_runs_margin, "Avg wkts in hand": vt.avg_wkts_margin,
                                   "No result": vt.no_results, "Super Overs": vt.super_overs}),
                     hide_index=True, width="stretch", height=560,
                     column_config={c: st.column_config.NumberColumn(format="percent") for c in ["Bat-first win %", "Chase win %", "Toss winners fielding"]}
                     | {"Chase advantage (pp)": st.column_config.NumberColumn(format="%+.1f"),
                        "Avg win (runs)": st.column_config.NumberColumn(format="%.1f"), "Avg wkts in hand": st.column_config.NumberColumn(format="%.1f"),
                        "Matches": st.column_config.ProgressColumn("Matches", min_value=0, max_value=int(vt.matches.max()), format="%d")})
    footer()
