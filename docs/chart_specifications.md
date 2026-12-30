# Chart specifications (Python app ↔ Power BI visual)
Palette: background `#0B1120`, card `#172033`, border `#243049`, orange `#FF9F1C`, blue `#38BDF8`, purple `#A78BFA`, text `#F8FAFC`, muted `#94A3B8`. Team colours: `dim_Team_Branding.csv` (`UIColour`).

| # | Page | Chart | Type | Fields | Power BI equivalent |
|---|---|---|---|---|---|
| 1 | Overview | Matches per season | stacked column | Season × ResultType, count | Stacked column chart: Axis `dim_Season[Season]`, Legend `fact_Match[ResultType]`, Values `[Matches]` |
| 2 | Overview | Wins leaderboard | horizontal bar, bar colour = team | TeamName, Wins, Win % label | Bar chart; colour by field value `[Team Colour]` |
| 3 | Overview | Season champions | card strip | Season, ChampionName, badge | Table/matrix with `ChampionLogoImage` |
| 4 | Overview | Toss decision by season | 100% stacked column | Season, TossDecision | 100% stacked column |
| 5 | Overview | Toss winner wins… | column | TossDecision, toss-winner-won % | Column; `[Toss Win Conversion %]` by `fact_Match[TossDecision]` |
| 6 | Overview | How matches were decided | donut | MarginType | Donut |
| 7 | Overview | Bat-first vs chasing by season | line | Season, `[Bat-First Win %]`, `[Chase Win %]` | Line chart |
| 8 | Overview | Margins by season | column + line (2nd axis) | `[Avg Win Margin (Runs)]`, `[Avg Win Margin (Wkts)]` | Line and clustered column |
| 9 | Teams | Season-wise performance | column + line | Season, Wins, Win % (gold = title) | Combo chart; column colour rule on `[Titles]` |
| 10 | Teams | Win distribution | histogram + column | WinByRuns (bat first), WinByWickets (chase) | Column charts on `fact_Match[RunsMarginBand]`, `[WinByWickets]` |
| 11 | Teams | Toss × batting order | clustered column | toss result, order, win % | Clustered column |
| 12 | Teams | Head-to-head | KPI + clustered column | H2H wins by season | `[H2H A Wins]`, `[H2H B Wins]` with `sel_TeamA/B` |
| 13 | Teams | Team comparison | radar + bars | win %, toss win %, bat-first, chase, conversion | Radar custom visual or clustered bar with `cmp_TeamMetrics` |
| 14 | Teams | League matrix | heatmap | Team × Opponent, Win % | Matrix `dim_Team` × `dim_Opponent`, gradient on `[Win %]` |
| 15 | Players | Top-N leaderboard | horizontal bar | DisplayName, `[POM Awards]` | Bar + filter `[Player Rank] <= N` |
| 16 | Players | Awards by season | column | Season, awards | Column, show items with no data |
| 17 | Players | Awards by winning side | bar | AwardTeam, awards | Bar |
| 18 | Players | Award heatmap | heatmap | Player × Season | Matrix + gradient |
| 19 | Players | Concentration | column | awards won, #players | Column |
| 20 | Players | Player comparison | table + clustered column | `cmp_PlayerMetrics`, `[POM Awards (A/B)]` | as in 05_Visual_Specifications |
| 21 | Venues | Most-used venues / cities | bar | Venue, matches | Bar |
| 22 | Venues | Treemap | treemap | Country → City → Venue | Treemap |
| 23 | Venues | Map | scatter-geo | City, matches | Bubble map on `dim_Venue[GeoLabel]` |
| 24 | Venues | Season × venue | heatmap | Venue × Season | Matrix + gradient |
| 25 | Venues | Bat-first vs chase | clustered bar | venue, two win % | Clustered bar |
| 26 | Venues | Venue comparison | clustered column + table | up to 4 venues | Clustered column; table |
| 27 | Explorer | Match table + card | table | all match columns | Table with drill-through to a match page |

Exportable datasets for the key visuals: `exports/visual_datasets/viz_*.csv`.
