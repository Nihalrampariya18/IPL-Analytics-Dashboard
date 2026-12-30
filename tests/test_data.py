"""Data-layer tests: validation CSVs + schema parity with the Power BI model."""
import os, sys, json
sys.path.insert(0, os.getcwd())
from ipl.data import build_model
from ipl.validate import run_validation, summary
from ipl.export import export_all

SCHEMA = {
 "fact_Match.csv": "MatchID Season MatchDate DateRaw DateWasRepaired MatchLabel Team1Key Team2Key Team1NameAsPlayed Team2NameAsPlayed TossWinnerKey TossWinnerNameAsPlayed TossDecision WinnerKey WinnerNameAsPlayed ResultType IsNoResult IsTie IsNormalResult DLApplied WinByRuns WinByWickets MarginType MarginValue MarginText RunsMarginBand BattingFirstKey ChasingKey BattingFirstWon TossWinnerWonMatch VenueKey CityOriginal IsFinal POMPlayerKey",
 "fact_TeamMatch.csv": "TeamMatchID MatchID Season MatchDate VenueKey Side TeamKey OpponentKey TeamNameAsPlayed OpponentNameAsPlayed IsFinal IsNoResult IsTie IsNormalResult DLApplied MarginType MarginValue MarginText TossDecision MatchLabel IsWinner IsLoser IsDecided TossWon BattedFirst NormalBatFirst NormalChase WonBattingFirst WonChasing TeamResult",
 "fact_PlayerAward.csv": "MatchID Season MatchDate PlayerKey AwardTeamKey AwardTeamNameAsPlayed OpponentKey VenueKey IsFinal ResultType MarginText MatchLabel",
 "dim_Team.csv": "TeamKey TeamName ShortCode FranchiseCity PrimaryColour UIColour SecondaryColour LogoFile LogoURL FirstSeason LastSeason SeasonsPlayed NameHistory StatusText BadgeImage LogoImage TeamSort",
 "dim_Opponent.csv": "OpponentKey OpponentName OpponentShort OpponentColour OpponentLogo",
 "dim_Season.csv": "Season SeasonStart SeasonEnd MatchesInData FranchisesInSeason HostCountries ChampionKey RunnerUpKey FinalVenue FinalPOM FinalMatchID FinalSummary ChampionName ChampionLogoImage SeasonLabel",
 "dim_Date.csv": "Date Year MonthNo MonthName MonthShort DayName DayNo IsMatchDay",
 "dim_Venue.csv": "VenueKey VenueShort City Country RawVariants Aliases VenueDisplay GeoLabel Region",
 "dim_Player.csv": "PlayerKey PhotoURL PhotoFile Role Country DisplayName Initials AvatarImage PhotoImage HasPhoto",
}
M = build_model()


def test_all_validation_checks_pass():
    v = run_validation(M); ok, n = summary(v)
    assert ok == n == 99, v[v.Status != "PASS"]


def test_core_counts():
    a = M.audit
    assert (a["rows"], a["dates_repaired"], a["franchises"], a["venues"], a["no_results"], a["ties"]) == (756, 235, 13, 34, 4, 9)
    assert len(M.team_match) == 1512 and len(M.awards) == 752 and M.players.shape[0] == 226


def test_powerbi_export_schema_matches_model():
    files = export_all(M, write=False)
    for name, cols in SCHEMA.items():
        assert list(files[name].columns) == cols.split(), name


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("PASS", n)
