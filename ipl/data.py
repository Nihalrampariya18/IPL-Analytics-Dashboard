"""Data layer: loads the supplied CSVs and builds the analytical model.

Mirrors the Power Query model (02_Power_Query_M.pq) so numbers agree with the Power BI project:
  matches   -> one row per match           (756)
  team_match-> one row per team per match  (1,512)
  awards    -> one row per Player-of-the-Match award (752)
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
from .config import DATA_DIR

REQUIRED = ["matches_clean.csv", "map_TeamName.csv", "map_Venue.csv", "dim_Team_Branding.csv",
            "dim_Player_Master.csv", "city_coordinates.csv"]


class DataError(RuntimeError):
    """Raised with a beginner-friendly message when input data is missing or inconsistent."""


@dataclass
class Model:
    matches: pd.DataFrame
    team_match: pd.DataFrame
    awards: pd.DataFrame
    teams: pd.DataFrame
    venues: pd.DataFrame
    players: pd.DataFrame
    seasons: pd.DataFrame
    cities: pd.DataFrame
    audit: dict


def _read(data_dir: Path, name: str) -> pd.DataFrame:
    p = data_dir / name
    if not p.exists():
        raise DataError(f"Missing data file: {p}. Keep the 'data' folder next to app.py.")
    return pd.read_csv(p, dtype=str, keep_default_na=False) if name != "matches_clean.csv" else pd.read_csv(p)


def repair_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Seasons 2008-2017 contain 235 rows stored as YYYY-DD-MM instead of YYYY-MM-DD.

    Rule (validated in the project audit): season <= 2017 and the 3rd part <= 12 -> day/month swapped.
    """
    parts = df["date"].str.split("-", expand=True).astype(int)
    swapped = (df["season"] <= 2017) & (parts[2] <= 12)
    month = np.where(swapped, parts[2], parts[1])
    day = np.where(swapped, parts[1], parts[2])
    out = df.copy()
    out["date_raw"] = df["date"]
    out["date_repaired"] = swapped
    out["date"] = pd.to_datetime(dict(year=parts[0], month=month, day=day))
    return out


def initials(name: str) -> str:
    toks = [t for t in str(name).split() if t]
    if not toks:
        return "?"
    return (toks[0][0] + (toks[-1][0] if len(toks) > 1 else "")).upper()


def build_model(data_dir: Path | str = DATA_DIR) -> Model:
    data_dir = Path(data_dir)
    for f in REQUIRED:
        if not (data_dir / f).exists():
            raise DataError(f"Missing data file: {data_dir / f}")
    raw = _read(data_dir, "matches_clean.csv")
    name_map = _read(data_dir, "map_TeamName.csv")
    venue_map = _read(data_dir, "map_Venue.csv")
    brand = _read(data_dir, "dim_Team_Branding.csv")
    pmaster = _read(data_dir, "dim_Player_Master.csv")
    coords = _read(data_dir, "city_coordinates.csv")
    coords[["Latitude", "Longitude"]] = coords[["Latitude", "Longitude"]].astype(float)

    m = repair_dates(raw)
    for c in ["winner", "player_of_match"]:
        m[c] = m[c].replace("", np.nan)

    # ---- franchise keys (historical names preserved in *_name columns)
    nmap = dict(zip(name_map.HistoricalName, name_map.TeamKey))
    for col in ["team1", "team2", "toss_winner", "winner"]:
        m[f"{col}_key"] = m[col].map(nmap)
    unmapped = set(raw.team1) | set(raw.team2)
    unmapped = [n for n in unmapped if n not in nmap]
    if unmapped:
        raise DataError(f"Unmapped team names: {unmapped}. Update data/map_TeamName.csv")
    # ---- venues
    vm = venue_map.rename(columns={"VenueRaw": "venue", "VenueName": "venue_name", "VenueShort": "venue_short",
                                   "City": "city", "Country": "country"})
    m = m.merge(vm, on="venue", how="left", suffixes=("_raw", ""))
    if m["venue_name"].isna().any():
        raise DataError("Unmapped venue found. Update data/map_Venue.csv")
    m = m.rename(columns={"city_raw": "city_original", "venue": "venue_raw"})
    m["venue"] = m["venue_name"]
    m["region"] = np.where(m["country"] == "India", "India", "Overseas")

    # ---- result / toss / batting-order logic
    m["result_type"] = m["result"].str.title()
    m["is_no_result"] = (m["result"] == "no result").astype(int)
    m["is_tie"] = (m["result"] == "tie").astype(int)
    m["is_normal"] = (m["result"] == "normal").astype(int)
    m["toss_decision"] = m["toss_decision"].str.title()
    m["bat_first_key"] = np.where(m["toss_decision"] == "Bat", m["toss_winner_key"],
                                  np.where(m["toss_winner_key"] == m["team1_key"], m["team2_key"], m["team1_key"]))
    m["chase_key"] = np.where(m["bat_first_key"] == m["team1_key"], m["team2_key"], m["team1_key"])
    normal = m["is_normal"] == 1
    m["bat_first_won"] = np.where(normal, (m["winner_key"] == m["bat_first_key"]).astype(float), np.nan)
    m["toss_winner_won"] = np.where(normal, (m["winner_key"] == m["toss_winner_key"]).astype(float), np.nan)

    def margin_text(r):
        if r.is_no_result:
            return "No result"
        if r.is_tie:
            return "Super Over"
        dl = " (D/L)" if r.dl_applied == 1 else ""
        if r.win_by_runs > 0:
            return f"{r.win_by_runs} run{'s' if r.win_by_runs != 1 else ''}{dl}"
        return f"{r.win_by_wickets} wicket{'s' if r.win_by_wickets != 1 else ''}{dl}"

    m["margin_text"] = m.apply(margin_text, axis=1)
    m["margin_type"] = np.select(
        [m.is_no_result == 1, m.is_tie == 1, m.win_by_runs > 0, m.win_by_wickets > 0],
        ["No Result", "Super Over", "Runs", "Wickets"], default="Other")
    # final of each season = last-dated match (one per season; verified)
    m["is_final"] = (m["date"] == m.groupby("season")["date"].transform("max")).astype(int)

    # ---- display names
    br = brand.set_index("TeamKey")
    short = br["ShortCode"].to_dict()
    full = br["TeamName"].to_dict()
    m["team1_short"] = m["team1_key"].map(short)
    m["team2_short"] = m["team2_key"].map(short)
    m["match_label"] = m["team1_short"] + " vs " + m["team2_short"]
    m["winner_franchise"] = m["winner_key"].map(full)
    m["pom"] = m["player_of_match"]
    m = m.rename(columns={"id": "match_id", "team1": "team1_name", "team2": "team2_name",
                          "toss_winner": "toss_winner_name", "winner": "winner_name"})
    m = m.sort_values(["date", "match_id"]).reset_index(drop=True)

    # ---- team_match (long)
    base = ["match_id", "season", "date", "venue", "city", "country", "is_final", "is_no_result", "is_tie", "is_normal",
            "dl_applied", "margin_text", "margin_type", "win_by_runs", "win_by_wickets", "toss_decision",
            "match_label", "winner_key", "toss_winner_key", "bat_first_key"]
    sides = []
    for side in (1, 2):
        o = 2 if side == 1 else 1
        t = m[base].copy()
        t["side"] = side
        t["team_key"] = m[f"team{side}_key"]
        t["opp_key"] = m[f"team{o}_key"]
        t["team_name_played"] = m[f"team{side}_name"]
        t["opp_name_played"] = m[f"team{o}_name"]
        sides.append(t)
    tm = pd.concat(sides, ignore_index=True)
    tm["is_winner"] = (tm.winner_key == tm.team_key).astype(int)
    tm["is_decided"] = 1 - tm.is_no_result
    tm["is_loser"] = ((tm.is_decided == 1) & (tm.is_winner == 0)).astype(int)
    tm["toss_won"] = (tm.toss_winner_key == tm.team_key).astype(int)
    tm["batted_first"] = (tm.bat_first_key == tm.team_key).astype(int)
    tm["normal_bat_first"] = ((tm.batted_first == 1) & (tm.is_normal == 1)).astype(int)
    tm["normal_chase"] = ((tm.batted_first == 0) & (tm.is_normal == 1)).astype(int)
    tm["won_bat_first"] = ((tm.normal_bat_first == 1) & (tm.is_winner == 1)).astype(int)
    tm["won_chasing"] = ((tm.normal_chase == 1) & (tm.is_winner == 1)).astype(int)
    tm["result"] = np.select(
        [tm.is_no_result == 1, (tm.is_winner == 1) & (tm.is_tie == 1), tm.is_winner == 1, tm.is_tie == 1],
        ["No Result", "Won (Super Over)", "Won", "Lost (Super Over)"], default="Lost")
    tm = tm.sort_values(["date", "match_id", "side"]).reset_index(drop=True)

    # ---- awards (winning side = proxy for the player's team)
    aw = m[m.pom.notna()].copy()
    aw["award_team_key"] = aw["winner_key"]
    aw["award_team_name_played"] = aw["winner_name"]
    aw["opp_key"] = np.where(aw.winner_key == aw.team1_key, aw.team2_key, aw.team1_key)
    aw = aw.rename(columns={"pom": "player"})[["match_id", "season", "date", "player", "award_team_key",
                                              "award_team_name_played", "opp_key", "venue", "city", "is_final",
                                              "margin_text", "match_label", "result_type"]].reset_index(drop=True)

    # ---- dimensions
    span = tm.groupby("team_key").agg(first_season=("season", "min"), last_season=("season", "max"),
                                      seasons_played=("season", "nunique")).reset_index()
    hist = (tm.groupby(["team_key", "team_name_played"]).season.min().reset_index()
              .sort_values(["team_key", "season"]).groupby("team_key").team_name_played
              .apply(lambda s: " → ".join(s)).rename("name_history").reset_index())
    teams = (brand.rename(columns={"TeamKey": "team_key", "TeamName": "team_name", "ShortCode": "short",
                                   "FranchiseCity": "franchise_city", "PrimaryColour": "primary",
                                   "UIColour": "color", "SecondaryColour": "secondary"})
             [["team_key", "team_name", "short", "franchise_city", "primary", "color", "secondary"]]
             .merge(span, on="team_key").merge(hist, on="team_key").sort_values("team_name").reset_index(drop=True))

    venues = (m.groupby(["venue", "venue_short", "city", "country", "region"]).size().rename("matches")
              .reset_index().merge(coords.rename(columns={"City": "city", "Country": "country"}),
                                   on=["city", "country"], how="left"))
    venues["display"] = venues["venue_short"] + " · " + venues["city"]

    pm = pmaster.rename(columns={"PlayerKey": "player", "DisplayName": "display_name", "Role": "role",
                                 "Country": "country", "PhotoURL": "photo_url", "PhotoFile": "photo_file"})
    players = pd.DataFrame({"player": sorted(aw.player.unique())}).merge(pm, on="player", how="left").fillna("")
    players["display_name"] = np.where(players.display_name.str.strip() == "", players.player, players.display_name)
    players["initials"] = players.display_name.map(initials)

    fin = m[m.is_final == 1].copy()
    fin["runner_up_key"] = np.where(fin.winner_key == fin.team1_key, fin.team2_key, fin.team1_key)
    seasons = (m.groupby("season").agg(start=("date", "min"), end=("date", "max"), matches=("match_id", "count"),
                                      host=("country", lambda s: " · ".join(sorted(set(s)))))
               .reset_index().merge(fin[["season", "winner_key", "runner_up_key", "match_id", "venue", "pom",
                                         "margin_text"]]
                                    .rename(columns={"winner_key": "champion_key", "match_id": "final_match_id",
                                                     "venue": "final_venue", "pom": "final_pom",
                                                     "margin_text": "final_margin"}), on="season"))

    audit = {"rows": len(m), "dates_repaired": int(m.date_repaired.sum()), "raw_team_names": len(nmap),
             "franchises": int(m.team1_key.nunique()), "raw_venues": int(raw.venue.nunique()),
             "venues": int(m.venue.nunique()), "no_results": int(m.is_no_result.sum()),
             "ties": int(m.is_tie.sum()), "dl_matches": int(m.dl_applied.sum())}
    cities = venues[["city", "country", "Latitude", "Longitude"]].drop_duplicates()
    return Model(m, tm, aw, teams, venues, players, seasons, cities, audit)
