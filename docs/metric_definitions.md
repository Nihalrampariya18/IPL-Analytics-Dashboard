# Metric definitions
Identical in the Python app (`ipl/metrics.py`) and the Power BI DAX (`powerbi/03d_Measure_Dictionary.md`). All reproduce the supplied validation CSVs.

| Metric | Definition | Notes |
|---|---|---|
| Matches | distinct matches in the selection | 756 overall |
| Decided matches | matches − no-results | 752 |
| Wins | matches won | a **Super Over** (tie) winner counts as the winner - all 9 ties have a recorded winner |
| Losses | decided appearances not won | |
| No result | `result = "no result"` | 4; no winner, no Player of the Match |
| Win % | Wins ÷ decided appearances | no-results excluded from the denominator |
| Titles / Finals | wins / appearances in each season's **last-dated match** | derived; matches the 12 known champions |
| Toss win % | tosses won ÷ team appearances | |
| Toss-win conversion | of **normal-result** matches where the team won the toss, share it also won | ties & no-results excluded |
| Bat-first win % | wins ÷ appearances when batting first, normal results | batting order derived from toss winner + decision |
| Chase win % | wins ÷ appearances when chasing, normal results | |
| Chase advantage (pp) | (chase win % − bat-first win %) × 100 | |
| Chose field % / bat % | of tosses won, share choosing to field / bat | |
| Avg win margin (runs) | mean `win_by_runs` where > 0 and D/L not applied | D/L run margins are not real run margins |
| Avg win margin (wickets) | mean `win_by_wickets` where > 0, D/L not applied | wickets in hand |
| Max win margin (runs) | largest non-D/L runs margin | 146 |
| POM awards | one per decided match | 752 |
| Player rank | **dense** rank by awards | ties share a rank |
| Peak season awards | most awards in one season | |
| Award share % | player awards ÷ all awards in view | |
| Teams represented | franchises on the **winning side** of the player's awarded matches | proxy - no rosters in the data |
| Head-to-head | matches where franchise A met B; A wins, B wins (= A losses), no-results | franchise level (name changes merged) |
| Venue bat-first / chase % | as above, restricted to the venue | small samples at rarely-used venues |
