from __future__ import annotations
import pandas as pd
import streamlit as st
from .. import validate as V
from ..ui import *
from ..config import *
from ..export import export_all, METRICS_DOC


@st.cache_data(show_spinner="Running validation…")
def _validation(_model, key):
    return V.run_validation(_model)


def render(ctx):
    model = ctx.model
    hero("Trust the numbers", "Data Notes & Validation", "What the data is, how it was cleaned, what it cannot do - and proof the metrics reproduce the reference values.",
         [("Seasons 2008-2019", "o"), ("Validated against supplied CSVs", "b")])
    a = model.audit
    kpi_row([("Rows", a["rows"], "matches_clean.csv", ORANGE), ("Dates repaired", a["dates_repaired"], "day/month swapped", RED),
             ("Team names → franchises", f"{a['raw_team_names']} → {a['franchises']}", "map_TeamName.csv", PURPLE),
             ("Venue spellings → venues", f"{a['raw_venues']} → {a['venues']}", "map_Venue.csv", BLUE),
             ("No result / Super Over", f"{a['no_results']} / {a['ties']}", f"{a['dl_matches']} D/L matches", GREEN)])
    t1, t2, t3, t4 = st.tabs(["Validation", "Cleaning & definitions", "Limitations", "Exports for Power BI"])
    with t1:
        df = _validation(model, "v1")
        ok, n = V.summary(df)
        (st.success if ok == n else st.error)(f"{ok} of {n} checks pass - every metric below is recomputed by this app's code and compared with the independent reference values in /validation.")
        f = st.radio("Show", ["All", "Failures only"], horizontal=True, key="val_f")
        st.dataframe(df if f == "All" else df[df.Status != "PASS"], hide_index=True, width="stretch", height=480,
                     column_config={"Status": st.column_config.TextColumn("Status", width="small")})
    with t2:
        st.markdown(f"""
**Cleaning applied (identical to the Power Query in the Power BI project)**
- **Dates:** {a['dates_repaired']} rows in 2008-2017 stored day and month swapped (e.g. match 1 `2017-05-04` = 5 April 2017). Repaired; raw value kept.
- **Franchises:** 15 team-name strings → 13 franchises. *Delhi Daredevils → Delhi Capitals* and *Rising Pune Supergiant(s)* are one franchise each; *Deccan Chargers* and *Sunrisers Hyderabad* stay separate. Historical names are preserved per match.
- **Venues:** 41 spellings → 34 venues; Bangalore/Bengaluru and Chandigarh/Mohali unified.
- **Batting order:** derived from toss winner + toss decision (the runs/wickets margin is not a safe proxy - 6 D/L matches contradict it).
- **Season final:** the last-dated match of each season (the file has no stage column); winners match the 12 known champions.
- **Missing values:** `winner` and `player_of_match` are empty only for the 4 no-result matches - kept as blanks, never imputed.
""")
        st.markdown(METRICS_DOC)
    with t3:
        note("<b>Not in the dataset - and therefore not shown:</b> batting runs, wickets, strike rates, economy, player roles, nationality, photographs, "
             "squads/rosters, playoff stage labels, seasons after 2019. Any chart that looks like it needs these has been replaced by an honest alternative "
             "(e.g. Player of the Match awards).", warn=True)
        st.markdown("""
- **Player 'team'** = the winning side of the match in which the award was given. A POM can occasionally come from the losing side; rosters would be needed to know.
- **Selectable players:** only the 226 Player-of-the-Match winners.
- **Team colours** in `dim_Team_Branding.csv` are approximate and editable; **badges** and **avatars** are generated - no official logos or photographs are bundled.
- **City coordinates** (for the map) are approximate supplementary reference data, not from your dataset.
- Some seasons contain fewer rows than a full fixture list may imply; completeness vs. the official record was **not** verified here.
""")
    with t4:
        st.markdown("### Power BI export centre")
        st.caption("Download the complete model in one ZIP, or open a category to download individual tables.")
        files = export_all(model)
        fact_files = {n: d for n, d in files.items() if n.startswith("fact_")}
        dim_files = {n: d for n, d in files.items() if n.startswith("dim_")}
        viz_files = {n: d for n, d in files.items() if n.startswith("viz_")}
        all_zip = __import__("io").BytesIO()
        with __import__("zipfile").ZipFile(all_zip, "w", __import__("zipfile").ZIP_DEFLATED) as zf:
            for name, frame in files.items():
                zf.writestr(name, frame.to_csv(index=False))
        st.download_button("⬇  Download all Power BI exports (.ZIP)", all_zip.getvalue(),
                           "IPL_PowerBI_Exports.zip", "application/zip",
                           key="dl_all_powerbi", type="primary", use_container_width=True)
        st.markdown("")
        groups = [
            ("Fact tables", fact_files, "Match-level and team/player event records."),
            ("Dimension tables", dim_files, "Lookup tables for teams, players, seasons, dates and venues."),
            ("Visual datasets", viz_files, "Pre-aggregated datasets used by the dashboard charts.")
        ]
        for title, group, description in groups:
            with st.expander(f"{title}  ·  {len(group)} files", expanded=(title == "Fact tables")):
                st.caption(description)
                for name, frame in group.items():
                    left, right = st.columns([4, 1])
                    left.markdown(f"**{name}**")
                    left.caption(f"{len(frame):,} rows  ·  {frame.shape[1]} columns")
                    right.download_button("Download", frame.to_csv(index=False).encode("utf-8"),
                                          name, "text/csv", key=f"dl_{name}", use_container_width=True)
    footer()
