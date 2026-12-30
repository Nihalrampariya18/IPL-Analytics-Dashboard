"""Exports: Power BI-ready model tables (same names/columns as 02_Power_Query_M.pq) + datasets behind key visuals."""
from __future__ import annotations
import base64
from pathlib import Path
import numpy as np
import pandas as pd
from .config import EXPORT_DIR
from . import metrics as M

METRICS_DOC = """
**Metric definitions** (full list: `docs/metric_definitions.md`)

| Metric | Definition |
|---|---|
| Matches | distinct matches in the selection |
| Wins | matches won; a Super Over winner counts as the winner |
| Win % | wins ÷ decided appearances (no-results excluded) |
| Titles / Finals | derived: last-dated match of each season |
| Toss win conversion | toss winners that won, over normal-result matches |
| Bat-first / Chase win % | wins when batting first / chasing over normal-result matches (order derived from toss) |
| Chose field % | share of toss winners electing to field |
| POM awards | Player-of-the-Match awards (one per decided match) |
| Avg win margin | mean runs (batting-first wins) / wickets (chasing wins), D/L matches excluded |
"""


def _b64svg(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()


def badge_svg(code, ui, prim):
    fs, yy = (70, 124) if len(code) <= 3 else (54, 120)
    return _b64svg(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
                   f"<stop offset='0' stop-color='{ui}'/><stop offset='1' stop-color='{prim}'/></linearGradient></defs>"
                   f"<circle cx='100' cy='100' r='94' fill='#0B1120' stroke='url(#g)' stroke-width='10'/>"
                   f"<text x='100' y='{yy}' font-family='Segoe UI,Arial,sans-serif' font-size='{fs}' font-weight='800' fill='#F8FAFC' text-anchor='middle'>{code}</text></svg>")


def avatar_svg(initials):
    return _b64svg("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
                   "<stop offset='0' stop-color='#FF9F1C'/><stop offset='1' stop-color='#38BDF8'/></linearGradient></defs>"
                   "<rect width='200' height='200' rx='28' fill='url(#g)'/><text x='100' y='128' font-family='Segoe UI,Arial,sans-serif' "
                   f"font-size='84' font-weight='800' fill='#0B1120' text-anchor='middle'>{initials}</text></svg>")


def _band(r):
    if r.win_by_runs == 0 or r.dl_applied == 1: return None
    return "1-10" if r.win_by_runs <= 10 else "11-25" if r.win_by_runs <= 25 else "26-50" if r.win_by_runs <= 50 else "51-75" if r.win_by_runs <= 75 else "76+"


def _margin_type_pbi(r):
    if r.is_no_result: return "No Result"
    if r.is_tie: return "Super Over"
    dl = r.dl_applied == 1
    if r.win_by_runs > 0: return "Runs (D/L)" if dl else "Runs"
    return "Wickets (D/L)" if dl else "Wickets"


def powerbi_tables(model) -> dict[str, pd.DataFrame]:
    m, tm, aw = model.matches, model.team_match, model.awards
    brand = pd.read_csv(Path(model_dir()) / "dim_Team_Branding.csv", dtype=str, keep_default_na=False)
    mt = m.apply(_margin_type_pbi, axis=1)
    mv = np.where((m.is_no_result == 1) | (m.is_tie == 1), np.nan, np.where(m.win_by_runs > 0, m.win_by_runs, m.win_by_wickets))
    fm = pd.DataFrame({
        "MatchID": m.match_id, "Season": m.season, "MatchDate": m.date.dt.strftime("%Y-%m-%d"), "DateRaw": m.date_raw,
        "DateWasRepaired": m.date_repaired, "MatchLabel": m.match_label + "  ·  " + m.date.dt.strftime("%d %b %Y"),
        "Team1Key": m.team1_key, "Team2Key": m.team2_key, "Team1NameAsPlayed": m.team1_name, "Team2NameAsPlayed": m.team2_name,
        "TossWinnerKey": m.toss_winner_key, "TossWinnerNameAsPlayed": m.toss_winner_name, "TossDecision": m.toss_decision,
        "WinnerKey": m.winner_key, "WinnerNameAsPlayed": m.winner_name, "ResultType": m.result_type, "IsNoResult": m.is_no_result,
        "IsTie": m.is_tie, "IsNormalResult": m.is_normal, "DLApplied": m.dl_applied, "WinByRuns": m.win_by_runs,
        "WinByWickets": m.win_by_wickets, "MarginType": mt, "MarginValue": pd.Series(mv).astype("Int64"), "MarginText": m.margin_text,
        "RunsMarginBand": m.apply(_band, axis=1), "BattingFirstKey": m.bat_first_key, "ChasingKey": m.chase_key,
        "BattingFirstWon": m.bat_first_won.astype("Int64"), "TossWinnerWonMatch": m.toss_winner_won.astype("Int64"),
        "VenueKey": m.venue, "CityOriginal": m.city_original, "IsFinal": m.is_final, "POMPlayerKey": m.pom})
    t = pd.DataFrame({
        "TeamMatchID": tm.match_id * 10 + tm.side, "MatchID": tm.match_id, "Season": tm.season, "MatchDate": tm.date.dt.strftime("%Y-%m-%d"),
        "VenueKey": tm.venue, "Side": tm.side, "TeamKey": tm.team_key, "OpponentKey": tm.opp_key, "TeamNameAsPlayed": tm.team_name_played,
        "OpponentNameAsPlayed": tm.opp_name_played, "IsFinal": tm.is_final, "IsNoResult": tm.is_no_result, "IsTie": tm.is_tie,
        "IsNormalResult": tm.is_normal, "DLApplied": tm.dl_applied,
        "MarginType": tm.apply(lambda r: "No Result" if r.is_no_result else "Super Over" if r.is_tie else
                               (("Runs (D/L)" if r.dl_applied else "Runs") if r.win_by_runs > 0 else ("Wickets (D/L)" if r.dl_applied else "Wickets")), axis=1),
        "MarginValue": pd.Series(np.where((tm.is_no_result == 1) | (tm.is_tie == 1), np.nan, np.where(tm.win_by_runs > 0, tm.win_by_runs, tm.win_by_wickets))).astype("Int64"),
        "MarginText": tm.margin_text, "TossDecision": tm.toss_decision,
        "MatchLabel": tm.match_label + "  ·  " + tm.date.dt.strftime("%d %b %Y"),
        "IsWinner": tm.is_winner, "IsLoser": tm.is_loser, "IsDecided": tm.is_decided, "TossWon": tm.toss_won, "BattedFirst": tm.batted_first,
        "NormalBatFirst": tm.normal_bat_first, "NormalChase": tm.normal_chase, "WonBattingFirst": tm.won_bat_first,
        "WonChasing": tm.won_chasing, "TeamResult": tm.result})
    pa = pd.DataFrame({"MatchID": aw.match_id, "Season": aw.season, "MatchDate": aw.date.dt.strftime("%Y-%m-%d"), "PlayerKey": aw.player,
                       "AwardTeamKey": aw.award_team_key, "AwardTeamNameAsPlayed": aw.award_team_name_played, "OpponentKey": aw.opp_key,
                       "VenueKey": aw.venue, "IsFinal": aw.is_final, "ResultType": aw.result_type, "MarginText": aw.margin_text,
                       "MatchLabel": aw.match_label + "  ·  " + aw.date.dt.strftime("%d %b %Y")})
    tt = model.teams.set_index("team_key")
    b = brand.set_index("TeamKey")
    dt = pd.DataFrame({"TeamKey": b.index, "TeamName": b.TeamName.values, "ShortCode": b.ShortCode.values, "FranchiseCity": b.FranchiseCity.values,
                       "PrimaryColour": b.PrimaryColour.values, "UIColour": b.UIColour.values, "SecondaryColour": b.SecondaryColour.values,
                       "LogoFile": b.LogoFile.values, "LogoURL": b.LogoURL.values})
    dt["FirstSeason"] = dt.TeamKey.map(tt.first_season); dt["LastSeason"] = dt.TeamKey.map(tt.last_season)
    dt["SeasonsPlayed"] = dt.TeamKey.map(tt.seasons_played); dt["NameHistory"] = dt.TeamKey.map(tt.name_history)
    last = model.matches.season.max()
    dt["StatusText"] = np.where(dt.LastSeason == last, f"In every season to {last}", "Last season in data: " + dt.LastSeason.astype(str))
    dt["BadgeImage"] = [badge_svg(r.ShortCode, r.UIColour, r.PrimaryColour) for r in dt.itertuples()]
    dt["LogoImage"] = np.where(dt.LogoURL.str.strip() != "", dt.LogoURL.str.strip(), dt.BadgeImage)
    dt = dt.sort_values(["FirstSeason", "TeamName"]).reset_index(drop=True); dt["TeamSort"] = range(1, len(dt) + 1)
    do = dt[["TeamKey", "TeamName", "ShortCode", "UIColour", "LogoImage"]].rename(columns={
        "TeamKey": "OpponentKey", "TeamName": "OpponentName", "ShortCode": "OpponentShort", "UIColour": "OpponentColour", "LogoImage": "OpponentLogo"})
    s = model.seasons.copy()
    s = s.merge(dt[["TeamKey", "TeamName", "LogoImage"]], left_on="champion_key", right_on="TeamKey")
    loser = np.where(model.matches.set_index("match_id").loc[s.final_match_id, "team1_key"].values == s.champion_key,
                     model.matches.set_index("match_id").loc[s.final_match_id, "team2_name"].values,
                     model.matches.set_index("match_id").loc[s.final_match_id, "team1_name"].values)
    wname = model.matches.set_index("match_id").loc[s.final_match_id, "winner_name"].values
    vshort = model.matches.set_index("match_id").loc[s.final_match_id, "venue_short"].values
    fsum = [f"{w} beat {l} by {mg}  ·  {v}  ·  Player of the Match: {p}" for w, l, mg, v, p in zip(wname, loser, s.final_margin, vshort, s.final_pom)]
    ds = pd.DataFrame({"Season": s.season, "SeasonStart": s.start.dt.strftime("%Y-%m-%d"), "SeasonEnd": s.end.dt.strftime("%Y-%m-%d"),
                       "MatchesInData": s.matches, "FranchisesInSeason": s.season.map(model.team_match.groupby("season").team_key.nunique()),
                       "HostCountries": s.host, "ChampionKey": s.champion_key, "RunnerUpKey": s.runner_up_key, "FinalVenue": s.final_venue,
                       "FinalPOM": s.final_pom, "FinalMatchID": s.final_match_id, "FinalSummary": fsum, "ChampionName": s.TeamName,
                       "ChampionLogoImage": s.LogoImage, "SeasonLabel": "IPL " + s.season.astype(str)})
    v = model.venues
    vm = pd.read_csv(Path(model_dir()) / "map_Venue.csv", dtype=str)
    al = vm.groupby("VenueName").agg(RawVariants=("VenueRaw", "size"), Aliases=("VenueRaw", lambda x: " | ".join(x))).reset_index()
    dv = pd.DataFrame({"VenueKey": v.venue, "VenueShort": v.venue_short, "City": v.city, "Country": v.country}).merge(
        al.rename(columns={"VenueName": "VenueKey"}), on="VenueKey")
    dv["VenueDisplay"] = dv.VenueShort + " · " + dv.City; dv["GeoLabel"] = dv.City + ", " + dv.Country
    dv["Region"] = np.where(dv.Country == "India", "India", "Overseas (" + dv.Country + ")")
    dv = dv.sort_values("VenueDisplay").reset_index(drop=True)
    p = model.players
    dp = pd.DataFrame({"PlayerKey": p.player, "PhotoURL": p.photo_url, "PhotoFile": p.photo_file, "Role": p.role, "Country": p.country,
                       "DisplayName": p.display_name, "Initials": p.initials})
    dp["AvatarImage"] = dp.Initials.map(avatar_svg)
    dp["PhotoImage"] = np.where(dp.PhotoURL.str.strip() != "", dp.PhotoURL.str.strip(), dp.AvatarImage)
    dp["HasPhoto"] = (dp.PhotoImage != dp.AvatarImage).astype(int)
    dp = dp.sort_values("DisplayName").reset_index(drop=True)
    dd = pd.DataFrame({"Date": pd.date_range(m.date.min(), m.date.max(), freq="D")})
    dd["Year"] = dd.Date.dt.year; dd["MonthNo"] = dd.Date.dt.month; dd["MonthName"] = dd.Date.dt.month_name()
    dd["MonthShort"] = dd.MonthName.str[:3]; dd["DayName"] = dd.Date.dt.day_name(); dd["DayNo"] = dd.Date.dt.dayofweek + 1
    dd["IsMatchDay"] = dd.Date.isin(m.date); dd["Date"] = dd.Date.dt.strftime("%Y-%m-%d")
    return {"fact_Match.csv": fm, "fact_TeamMatch.csv": t, "fact_PlayerAward.csv": pa, "dim_Team.csv": dt, "dim_Opponent.csv": do,
            "dim_Season.csv": ds, "dim_Date.csv": dd, "dim_Venue.csv": dv, "dim_Player.csv": dp}


def visual_datasets(model) -> dict[str, pd.DataFrame]:
    m, tm, aw = model.matches, model.team_match, model.awards
    tt = M.team_table(tm, model.teams)
    out = {}
    out["viz_wins_leaderboard.csv"] = tt[["team_key", "team_name", "matches", "wins", "losses", "no_results", "win_pct", "titles", "finals"]]
    g = m.groupby(["season", "result_type"]).size().unstack(fill_value=0).reset_index()
    out["viz_matches_by_season.csv"] = g
    out["viz_toss_by_season.csv"] = m.groupby("season").agg(
        matches=("match_id", "count"), chose_field=("toss_decision", lambda s: (s == "Field").mean()),
        bat_first_win_pct=("bat_first_won", "mean"), toss_winner_won=("toss_winner_won", "mean")).reset_index()
    rows = []
    for k in model.teams.team_key:
        ts = M.team_season_table(tm, k); ts.insert(0, "team_key", k); rows.append(ts)
    out["viz_team_season_performance.csv"] = pd.concat(rows, ignore_index=True)
    h = tm.groupby(["team_key", "opp_key"]).agg(matches=("match_id", "nunique"), wins=("is_winner", "sum"), losses=("is_loser", "sum"),
                                                decided=("is_decided", "sum")).reset_index()
    h["win_pct"] = h.wins / h.decided.replace(0, np.nan)
    out["viz_head_to_head.csv"] = h
    pt = M.player_table(aw, model.players)
    pt["teams"] = pt.teams.map(lambda t: "; ".join(f"{k}:{n}" for k, n in t))
    out["viz_player_leaderboard.csv"] = pt[["rank", "player", "display_name", "awards", "seasons", "first", "last", "peak", "finals", "teams"]]
    out["viz_player_awards_by_season.csv"] = aw.groupby(["player", "season"]).size().rename("awards").reset_index()
    out["viz_venue_table.csv"] = M.venue_table(m, tm)
    out["viz_venue_season_matches.csv"] = m.groupby(["venue", "city", "season"]).size().rename("matches").reset_index()
    out["viz_season_champions.csv"] = model.seasons[["season", "champion_key", "runner_up_key", "final_venue", "final_pom", "final_margin"]]
    return out


def model_dir():
    from .config import DATA_DIR
    return DATA_DIR


def export_all(model, write: bool = True) -> dict[str, pd.DataFrame]:
    files = {**powerbi_tables(model), **visual_datasets(model)}
    if write:
        d = EXPORT_DIR
        (d / "powerbi_model").mkdir(parents=True, exist_ok=True)
        (d / "visual_datasets").mkdir(parents=True, exist_ok=True)
        for n, df in files.items():
            df.to_csv((d / ("visual_datasets" if n.startswith("viz_") else "powerbi_model") / n), index=False)
    return files
