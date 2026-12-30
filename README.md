# IPL Analytics Dashboard  🏏
A premium, interactive, dark-themed analytics dashboard for the **IPL 2008 - 2019** match dataset, built with **Python + Streamlit + Plotly**.
It runs on your laptop in your browser - no Power BI needed - and its cleaned data and metric definitions can be reused in Power BI (see `docs/`).

![Overview preview](previews/1_overview.png)
*(Previews in `previews/` are static images rendered from the dashboard's chart code - the live app adds the sidebar, filters and hover interactions.)*

## What you get
| Page | What it shows |
|---|---|
| **IPL Overview** | matches, seasons, franchises, venues; matches per season; wins leaderboard; season champions; toss decision analysis; how matches were decided; batting-first vs chasing and margin trends |
| **Team Analytics** | pick any franchise: record, form, season-wise performance, win distribution by runs/wickets, toss outcomes, **head-to-head**, **team comparison** (radar + bars), league win-% matrix |
| **Player Analytics** | Player-of-the-Match leaderboard with expanded display names where confidently mapped, search, player profile, award history by season, **player comparison**, award heatmap |
| **Venue Analytics** | most-used venues, city distribution, country → city → venue treemap, map, season-wise venue usage, bat-first vs chase by venue, venue comparison |
| **Match Explorer** | filter 756 matches by season, team, venue, city, winner, result, toss, free text; match card; CSV download |
| **Data Notes & Validation** | cleaning steps, limitations, **99 automatic checks** against the validation CSVs, grouped Power BI exports and one-click ZIP download |

A **season range slider** in the sidebar filters every page.

## Run it on Windows (beginner steps)
1. **Install Python** (once): go to <https://www.python.org/downloads/> and install **Python 3.11, 3.12 or 3.13**.
   On the first installer screen **tick "Add python.exe to PATH"**, then click *Install Now*.
2. **Unzip** this project (right-click → *Extract All*) to somewhere simple, e.g. `C:\IPL_Dashboard`. Do not run it from inside the zip.
3. **Double-click `setup_windows.bat`** (one time, needs internet, ~2-5 minutes). It makes a private environment and installs the libraries. Wait for *"Setup finished"*.
4. **Double-click `run_dashboard.bat`.** Your browser opens at <http://localhost:8501>. Keep the black window open while you use the dashboard; close it to stop.

If Windows SmartScreen warns about the `.bat` files choose *More info → Run anyway* (they are plain text - open them in Notepad to check).

### Troubleshooting
| Problem | Fix |
|---|---|
| "Python was not found" | Re-install Python and tick **Add python.exe to PATH**; run `setup_windows.bat` again |
| Browser doesn't open | Open <http://localhost:8501> yourself |
| "Port 8501 is already in use" | Close the other dashboard window, or run `.venv\Scripts\python -m streamlit run app.py --server.port 8600` |
| Install fails with *"requires a different Python"* | Your Python is too old - install 3.11 or newer |
| Map is blank / fonts look plain | The map base layer and Google fonts need internet; everything else works offline |
| Data error on start | Keep the `data` folder next to `app.py` and do not rename the CSV files |

## Data & honesty notes (also shown inside the app)
* **Coverage:** seasons **2008-2019** only (756 matches). Nothing after 2019.
* **No batting / bowling data exists.** There are no runs, wickets, strike rates, player roles, photographs or squads. The player pages use **Player of the Match** awards only; a player's "team" is the *winning side* of the awarded match (a proxy).
* **Generated visuals:** team badges and player avatars are generated (initials / short codes). **No official logos or photographs are bundled.** Team colours are approximate and editable in `data/dim_Team_Branding.csv`.
* **Cleaning:** 235 swapped day/month dates repaired; 15 team names → 13 franchises (Delhi Daredevils→Capitals and Rising Pune merged; Deccan Chargers and Sunrisers kept separate); 41 venue spellings → 34 venues.
* **Finals** are derived (last-dated match of each season) because the file has no stage column.
* **Map** uses approximate city-centre coordinates from `data/city_coordinates.csv` (supplementary, not from your dataset).
* Season row counts were not verified against an external official record.

## Project layout
```
app.py                      Streamlit entry point (navigation + global season filter)
ipl/data.py                 loads CSVs, repairs dates, maps franchises/venues, builds the model
ipl/metrics.py              reusable metric functions (definitions in docs/metric_definitions.md)
ipl/validate.py             recomputes metrics and compares to validation/*.csv
ipl/charts.py, ui.py        Plotly figures, CSS theme, KPI cards, badges
ipl/export.py               Power BI-ready tables + visual datasets
ipl/pages/                  the six pages
data/                       the supplied CSVs (+ city_coordinates.csv)
validation/                 reference values used for the 99 checks
exports/                    cleaned CSVs for Power BI (powerbi_model/, visual_datasets/)
docs/                       metric definitions, data model, chart specs, Power BI recreation guide
powerbi/                    the original Power Query / DAX / theme files for the Power BI build
previews/                   static page previews rendered from the dashboard's own chart code
tests/                      headless page tests + data tests;  run_tests.bat
tools/make_previews.py      regenerates previews (dev only)
```
## For developers
`python tests/test_pages.py` renders every page headlessly under many filter combinations; `python tests/test_data.py` runs the validation. Regenerate exports from the *Data Notes* page or `python -c "from ipl.data import build_model; from ipl.export import export_all; export_all(build_model())"`.
