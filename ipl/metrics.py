"""Reusable metric functions. Definitions match 03d_Measure_Dictionary.md (DAX) exactly.

Conventions
-----------
* Win %           = wins / decided appearances (no-result matches excluded)
* A Super Over (tie) winner counts as the winner of that match
* Toss / batting-order statistics use NORMAL results only (ties and no-results excluded)
* Batting order is derived from toss winner + toss decision
"""
from __future__ import annotations
import numpy as np
import pandas as pd


def pct(a, b):
    return float(a) / float(b) if b else np.nan


# ------------------------------------------------------------------ league
def league_kpis(fm: pd.DataFrame, tm: pd.DataFrame, aw: pd.DataFrame) -> dict:
    return {
        "matches": int(len(fm)),
        "seasons": int(fm.season.nunique()),
        "franchises": int(tm.team_key.nunique()),
        "venues": int(fm.venue.nunique()),
        "cities": int(fm.city.nunique()),
        "players_awarded": int(aw.player.nunique()),
        "decided": int((fm.is_no_result == 0).sum()),
        "no_results": int(fm.is_no_result.sum()),
        "super_overs": int(fm.is_tie.sum()),
        "dl_matches": int((fm.dl_applied == 1).sum()),
    }


def toss_stats(tm: pd.DataFrame) -> dict:
    """Toss / batting-order statistics for any slice of team_match (league, team, venue ...)."""
    won = tm[tm.toss_won == 1]
    normal_won = won[won.is_normal == 1]
    return {
        "toss_win_conversion": pct(normal_won.is_winner.sum(), len(normal_won)),
        "bat_first_win_pct": pct(tm.won_bat_first.sum(), tm.normal_bat_first.sum()),
        "chase_win_pct": pct(tm.won_chasing.sum(), tm.normal_chase.sum()),
        "chose_field_pct": pct((won.toss_decision == "Field").sum(), len(won)),
        "chose_bat_pct": pct((won.toss_decision == "Bat").sum(), len(won)),
        "toss_wins": int(tm.toss_won.sum()),
        "toss_win_pct": pct(tm.toss_won.sum(), len(tm)),
    }


# ------------------------------------------------------------------ teams
def team_table(tm: pd.DataFrame, teams: pd.DataFrame) -> pd.DataFrame:
    """Franchise leaderboard."""
    g = tm.groupby("team_key").agg(matches=("match_id", "nunique"), wins=("is_winner", "sum"),
                                    losses=("is_loser", "sum"), decided=("is_decided", "sum")).reset_index()
    g["no_results"] = g.matches - g.decided
    g["win_pct"] = g.wins / g.decided
    fin = tm[tm.is_final == 1]
    g["titles"] = g.team_key.map(fin[fin.is_winner == 1].groupby("team_key").size()).fillna(0).astype(int)
    g["finals"] = g.team_key.map(fin.groupby("team_key").size()).fillna(0).astype(int)
    out = g.merge(teams[["team_key", "team_name", "short", "color"]], on="team_key")
    return out.sort_values(["wins", "win_pct"], ascending=False).reset_index(drop=True)


def team_season_table(tm: pd.DataFrame, key: str) -> pd.DataFrame:
    t = tm[tm.team_key == key]
    g = t.groupby("season").agg(matches=("match_id", "nunique"), wins=("is_winner", "sum"),
                                losses=("is_loser", "sum"), decided=("is_decided", "sum"),
                                titles=("is_final", lambda s: 0)).reset_index()
    fin = t[(t.is_final == 1) & (t.is_winner == 1)].season.tolist()
    g["titles"] = g.season.isin(fin).astype(int)
    g["win_pct"] = g.wins / g.decided
    return g


def head_to_head(tm: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    return tm[(tm.team_key == a) & (tm.opp_key == b)]


def h2h_summary(tm: pd.DataFrame, a: str, b: str) -> dict:
    h = head_to_head(tm, a, b)
    return {"matches": int(h.match_id.nunique()), "a_wins": int(h.is_winner.sum()),
            "b_wins": int(h.is_loser.sum()), "no_results": int(h.is_no_result.sum())}


def h2h_matrix(tm: pd.DataFrame) -> pd.DataFrame:
    g = tm.groupby(["team_key", "opp_key"]).agg(w=("is_winner", "sum"), d=("is_decided", "sum")).reset_index()
    g["win_pct"] = g.w / g.d.replace(0, np.nan)
    return g.pivot(index="team_key", columns="opp_key", values="win_pct")


def team_compare(tm: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    rows = []
    for k in keys:
        t = tm[tm.team_key == k]
        s = toss_stats(t)
        fin = t[t.is_final == 1]
        rows.append({"team_key": k, "Matches": t.match_id.nunique(), "Wins": int(t.is_winner.sum()),
                     "Win %": pct(t.is_winner.sum(), t.is_decided.sum()),
                     "Titles": int(fin.is_winner.sum()), "Finals": int(len(fin)),
                     "Toss Win %": s["toss_win_pct"], "Bat-First Win %": s["bat_first_win_pct"],
                     "Chase Win %": s["chase_win_pct"], "Toss Win Conversion %": s["toss_win_conversion"]})
    return pd.DataFrame(rows)


def form_guide(tm: pd.DataFrame, key: str, n: int = 5) -> list[str]:
    t = tm[tm.team_key == key].sort_values(["date", "match_id"], ascending=False).head(n)
    return ["N" if r.is_no_result else ("W" if r.is_winner else "L") for r in t.itertuples()]


# ------------------------------------------------------------------ margins
def avg_margin_runs(fm: pd.DataFrame) -> float:
    x = fm[(fm.win_by_runs > 0) & (fm.dl_applied == 0)].win_by_runs
    return float(x.mean()) if len(x) else np.nan


def avg_margin_wkts(fm: pd.DataFrame) -> float:
    x = fm[(fm.win_by_wickets > 0) & (fm.dl_applied == 0)].win_by_wickets
    return float(x.mean()) if len(x) else np.nan


def max_margin_runs(fm: pd.DataFrame) -> float:
    x = fm[fm.dl_applied == 0].win_by_runs
    return float(x.max()) if len(x) else np.nan


# ------------------------------------------------------------------ players
def player_table(aw: pd.DataFrame, players: pd.DataFrame) -> pd.DataFrame:
    g = aw.groupby("player").agg(awards=("match_id", "count"), seasons=("season", "nunique"),
                                 first=("season", "min"), last=("season", "max"),
                                 finals=("is_final", "sum")).reset_index()
    peak = aw.groupby(["player", "season"]).size().groupby("player").max().rename("peak").reset_index()
    g = g.merge(peak, on="player")
    g["share"] = g.awards / max(len(aw), 1)
    g["rank"] = g.awards.rank(ascending=False, method="dense").astype(int)
    teams = (aw.groupby(["player", "award_team_key"]).size().rename("n").reset_index()
               .sort_values(["player", "n"], ascending=[True, False]))
    g["teams"] = g.player.map(teams.groupby("player").apply(lambda d: list(zip(d.award_team_key, d.n)),
                                                              include_groups=False))
    g["n_teams"] = g.teams.map(len)
    g = g.merge(players[["player", "display_name", "initials"]], on="player")
    return g.sort_values(["awards", "display_name"], ascending=[False, True]).reset_index(drop=True)


# ------------------------------------------------------------------ venues
def venue_table(fm: pd.DataFrame, tm: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (v, vs, city, country), f in fm.groupby(["venue", "venue_short", "city", "country"]):
        t = tm[tm.venue == v]
        s = toss_stats(t)
        rows.append({"venue": v, "venue_short": vs, "city": city, "country": country, "matches": len(f),
                     "bat_first_win_pct": s["bat_first_win_pct"], "chase_win_pct": s["chase_win_pct"],
                     "chose_field_pct": s["chose_field_pct"], "toss_conv": s["toss_win_conversion"],
                     "avg_runs_margin": avg_margin_runs(f), "avg_wkts_margin": avg_margin_wkts(f),
                     "no_results": int(f.is_no_result.sum()), "super_overs": int(f.is_tie.sum())})
    out = pd.DataFrame(rows)
    out["chase_adv_pp"] = (out.chase_win_pct - out.bat_first_win_pct) * 100
    return out.sort_values("matches", ascending=False).reset_index(drop=True)
