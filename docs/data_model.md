# Data model
Star schema, identical in the Python app and in Power BI. Column names below are those in `exports/powerbi_model/*.csv` and in `powerbi/02_Power_Query_M.pq`.

| Table | Grain | Rows | Key |
|---|---|---|---|
| `fact_Match` | one row per match | 756 | `MatchID` |
| `fact_TeamMatch` | one row per team per match | 1,512 | `TeamMatchID` (= MatchID×10+Side) |
| `fact_PlayerAward` | one Player-of-the-Match award | 752 | `MatchID` |
| `dim_Team` | franchise | 13 | `TeamKey` |
| `dim_Opponent` | role-playing copy of `dim_Team` | 13 | `OpponentKey` |
| `dim_Season` | season (with derived champion/final) | 12 | `Season` |
| `dim_Venue` | canonical venue | 34 | `VenueKey` |
| `dim_Player` | Player-of-the-Match winner | 226 | `PlayerKey` |
| `dim_Date` | calendar | 4,042 | `Date` |

## Relationships (one → many, single direction)
`dim_Season[Season]→fact_Match`, `→fact_PlayerAward` · `dim_Date[Date]→fact_Match[MatchDate]` · `dim_Venue[VenueKey]→fact_Match`, `→fact_PlayerAward` ·
`fact_Match[MatchID]→fact_TeamMatch` · `dim_Team[TeamKey]→fact_TeamMatch[TeamKey]`, `→fact_PlayerAward[AwardTeamKey]` · `dim_Opponent[OpponentKey]→fact_TeamMatch[OpponentKey]` · `dim_Player[PlayerKey]→fact_PlayerAward`.
No relationship between `dim_Team` and `fact_Match`, nor `fact_Match` and `fact_PlayerAward` (would create ambiguous paths).

## Mappings & cleaning
* `data/map_TeamName.csv` - 15 historical names → 13 `TeamKey`s (historical names kept per row as `*NameAsPlayed`).
* `data/map_Venue.csv` - 41 raw venue spellings → 34 venues (+ city, country).
* Dates: 235 rows with swapped day/month repaired (`DateRaw` and `DateWasRepaired` kept).
* Derived: `BattingFirstKey` (toss), `IsFinal` (last-dated match per season), margin fields.
