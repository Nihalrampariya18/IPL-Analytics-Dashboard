# Recreating the dashboard in Power BI
A Python dashboard cannot become a `.pbix`, but everything needed is in this project. Two routes:

## Route A - re-use the Power Query & DAX (recommended, full fidelity)
1. Folder `powerbi/` holds the original files: `02_Power_Query_M.pq`, `03_DAX_Measures.dax`, `03b_Load_Measures_TabularEditor.cs`, `03c_DAX_Calculated_Tables.dax`, `03d_Measure_Dictionary.md`, `04_IPL_Premium_Theme.json`.
2. Copy this project's `data/` folder to `C:\IPL_Dashboard\data\` (it contains every CSV the queries read, including `matches_clean.csv`).
3. In Power BI Desktop create the `pFolder` parameter (`C:\IPL_Dashboard\data\`) and paste each query from `02_Power_Query_M.pq`; disable load on the `src_/map_/lkp_/fn/stg_` queries; Close & Apply.
4. Create the relationships in `docs/data_model.md`; create the calculated tables from `03c`; load measures with Tabular Editor (`03b`) or paste `03`.
5. Import the theme `04_IPL_Premium_Theme.json` and build visuals from `docs/chart_specifications.md`.
6. Open the hidden validation table (`val_Tests`): all tests must read PASS - the same checks the Python app passes.
> Note: the Power BI files were written to match this model but could not be executed in Power BI Desktop in the environment where they were authored - run the validation table first.

## Route B - import the cleaned CSVs directly (no Power Query needed)
1. *Get data → Text/CSV* for each file in `exports/powerbi_model/` (`fact_Match`, `fact_TeamMatch`, `fact_PlayerAward`, `dim_Team`, `dim_Opponent`, `dim_Season`, `dim_Venue`, `dim_Player`, `dim_Date`).
2. Set data types: `*Date`, `MatchDate`, `SeasonStart/End`, `Date` → Date; ids/flags/counts → Whole number; text stays text. Set *Data category = Image URL* on `LogoImage`, `BadgeImage`, `OpponentLogo`, `ChampionLogoImage`, `PhotoImage`, `AvatarImage`; `City`, `Country`, `GeoLabel` → geography.
3. Build the relationships in `docs/data_model.md`, then add the calculated tables (`03c`) and measures (`03`/`03b`) - column names are identical.
4. For quick one-off visuals use the ready aggregates in `exports/visual_datasets/`.

## Image fallbacks
`LogoImage`/`PhotoImage` are base64 SVG badges/avatars until you add `LogoURL` (in `dim_Team_Branding.csv`) or `PhotoURL`/`PhotoFile` (in `dim_Player_Master.csv`). See `powerbi/06_Image_Strategy_and_Custom_Visuals.md`; official logos/photos must be sourced and licensed by you.

## Design tokens
Same palette as `docs/chart_specifications.md`; theme file: `powerbi/04_IPL_Premium_Theme.json`.
