"""Validation: recompute metrics with the dashboard's own code and compare to the supplied validation CSVs."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd
from .config import VALIDATION_DIR
from . import metrics as M
from .data import Model

TOL = 1e-5


def _ctx(ctx: str) -> dict:
    d = {}
    m = re.search(r"Venue=(.+)$", ctx)
    if m:
        d["venue"] = m.group(1).strip(); ctx = ctx[:m.start()]
    m = re.search(r"Player=(.+)$", ctx)
    if m:
        d["player"] = m.group(1).strip()
    m = re.search(r"Team=(\w+)", ctx)
    if m:
        d["team"] = m.group(1)
    m = re.search(r"Season=(\d{4})", ctx)
    if m:
        d["season"] = int(m.group(1))
    m = re.match(r"^(\w+) v (\w+)$", ctx.strip())
    if m:
        d["a"], d["b"] = m.groups()
    return d


def _slice(model: Model, c: dict):
    fm, tm, aw = model.matches, model.team_match, model.awards
    if "season" in c:
        fm, tm, aw = fm[fm.season == c["season"]], tm[tm.season == c["season"]], aw[aw.season == c["season"]]
    if "venue" in c:
        fm, tm, aw = fm[fm.venue == c["venue"]], tm[tm.venue == c["venue"]], aw[aw.venue == c["venue"]]
    if "team" in c:
        tm = tm[tm.team_key == c["team"]]
    if "a" in c:
        tm = tm[(tm.team_key == c["a"]) & (tm.opp_key == c["b"])]
    return fm, tm, aw


def evaluate(model: Model, measure: str, ctx: str) -> float:
    c = _ctx(ctx)
    fm, tm, aw = _slice(model, c)
    all_aw = model.awards
    toss = M.toss_stats(tm)
    pl = aw[aw.player == c["player"]] if "player" in c else aw
    if "player" in c:
        full = all_aw[all_aw.player == c["player"]]
    simple = {
        "Matches": lambda: tm.match_id.nunique(),
        "No Results": lambda: tm[tm.is_no_result == 1].match_id.nunique(),
        "Decided Matches": lambda: tm.match_id.nunique() - tm[tm.is_no_result == 1].match_id.nunique(),
        "Super Over Matches": lambda: tm[tm.is_tie == 1].match_id.nunique(),
        "DL Matches": lambda: tm[tm.dl_applied == 1].match_id.nunique(),
        "Normal-Result Matches": lambda: tm[tm.is_normal == 1].match_id.nunique(),
        "Team Appearances": lambda: len(tm),
        "Wins": lambda: tm.is_winner.sum(), "Wins (A)": lambda: tm.is_winner.sum(),
        "Losses (A) = B wins": lambda: tm.is_loser.sum(),
        "Win %": lambda: M.pct(tm.is_winner.sum(), tm.is_decided.sum()),
        "Titles": lambda: tm[tm.is_final == 1].is_winner.sum(),
        "Finals Played": lambda: tm[tm.is_final == 1].match_id.nunique(),
        "Super Over Wins": lambda: tm[(tm.is_tie == 1)].is_winner.sum(),
        "Toss Win Conversion %": lambda: toss["toss_win_conversion"],
        "Bat-First Win %": lambda: toss["bat_first_win_pct"],
        "Chase Win %": lambda: toss["chase_win_pct"],
        "Chose Field %": lambda: toss["chose_field_pct"],
        "Chose Bat %": lambda: toss["chose_bat_pct"],
        "Toss Wins": lambda: toss["toss_wins"], "Toss Win %": lambda: toss["toss_win_pct"],
        "Chase Advantage (pp)": lambda: (toss["chase_win_pct"] - toss["bat_first_win_pct"]) * 100,
        "Max Win Margin (Runs)": lambda: M.max_margin_runs(fm),
        "Avg Win Margin (Runs)": lambda: M.avg_margin_runs(fm),
        "Avg Win Margin (Wkts)": lambda: M.avg_margin_wkts(fm),
        "Venues Used": lambda: tm.venue.nunique(), "Franchises": lambda: tm.team_key.nunique(),
        "Seasons": lambda: tm.season.nunique(), "Cities": lambda: fm.city.nunique(),
        "Dates repaired": lambda: int(model.matches.date_repaired.sum()),
        "POM Awards": lambda: len(pl), "Players Awarded": lambda: aw.player.nunique(),
        "Seasons With Award": lambda: pl.season.nunique(),
        "Peak Season Awards": lambda: pl.groupby("season").size().max(),
        "Teams Represented": lambda: pl.award_team_key.nunique(),
        "Finals Awards": lambda: pl.is_final.sum(),
        "First Award Season": lambda: pl.season.min(), "Last Award Season": lambda: pl.season.max(),
        "Award Share %": lambda: len(pl) / len(aw) if len(aw) else np.nan,
        "Player Rank (dense)": lambda: M.player_table(all_aw, model.players).set_index("player").loc[c["player"], "rank"],
        "Top POM Player Awards": lambda: aw.groupby("player").size().max(),
        "Venue Matches Share": lambda: len(fm) / len(model.matches),
    }
    if measure in ("Win % Prior Season", "Win % Change (pp)"):
        t = model.team_match[model.team_match.team_key == c["team"]]
        wp = lambda s: M.pct(t[t.season == s].is_winner.sum(), t[t.season == s].is_decided.sum())
        cur, prev = wp(c["season"]), wp(c["season"] - 1)
        return prev if measure == "Win % Prior Season" else (cur - prev) * 100
    if measure in ("Titles",) and not c:
        return len(model.seasons)
    return float(simple[measure]())


def run_validation(model: Model) -> pd.DataFrame:
    """Return a DataFrame of every check with Expected / Actual / Status."""
    rows = []
    exp = pd.read_csv(VALIDATION_DIR / "validation_expected_values.csv")
    for r in exp.itertuples():
        try:
            act = evaluate(model, r.Measure, r.FilterContext)
        except Exception as e:  # report, never crash the app
            act = np.nan
            rows.append(("Metric test", f"{r.TestID} {r.Measure} [{r.FilterContext}]", r.Expected, act, f"ERROR {e}"))
            continue
        ok = abs(float(act) - float(r.Expected)) < TOL
        rows.append(("Metric test", f"{r.TestID} {r.Measure} [{r.FilterContext}]", r.Expected, float(act),
                     "PASS" if ok else "FAIL"))
    # --- table checks
    tt = M.team_table(model.team_match, model.teams).set_index("team_key")
    lb = pd.read_csv(VALIDATION_DIR / "validation_team_leaderboard.csv").set_index("TeamKey")
    ok = all(tt.loc[k, "matches"] == lb.loc[k, "Matches"] and tt.loc[k, "wins"] == lb.loc[k, "Wins"] and
             tt.loc[k, "decided"] == lb.loc[k, "Decided"] and tt.loc[k, "titles"] == lb.loc[k, "Titles"] and
             abs(tt.loc[k, "win_pct"] - lb.loc[k, "WinPct"]) < TOL for k in lb.index)
    rows.append(("Table check", f"Team leaderboard ({len(lb)} franchises: matches, wins, decided, titles, win %)",
                 len(lb), len(lb) if ok else -1, "PASS" if ok else "FAIL"))
    ws = pd.read_csv(VALIDATION_DIR / "validation_team_wins_by_season.csv").set_index("TeamKey")
    tw = model.team_match[model.team_match.is_winner == 1].pivot_table(index="team_key", columns="season",
                                                                       values="match_id", aggfunc="count", fill_value=0)
    ok = all(int(tw.loc[k].get(int(s), 0) if k in tw.index else 0) == int(ws.loc[k, s])
             for k in ws.index for s in ws.columns if s.isdigit())
    rows.append(("Table check", "Wins by franchise x season matrix", ws.shape[0] * (ws.shape[1] - 1),
                 ws.shape[0] * (ws.shape[1] - 1) if ok else -1, "PASS" if ok else "FAIL"))
    vm = pd.read_csv(VALIDATION_DIR / "validation_venue_matches.csv").set_index("VenueName")
    vc = model.matches.groupby("venue").size()
    ok = all(vc.get(k, 0) == vm.loc[k, "Matches"] for k in vm.index) and len(vc) == len(vm)
    rows.append(("Table check", f"Matches per venue ({len(vm)} canonical venues)", len(vm), len(vc), "PASS" if ok else "FAIL"))
    fin = pd.read_csv(VALIDATION_DIR / "validation_season_finals.csv").set_index("season")
    s = model.seasons.set_index("season")
    ok = all(s.loc[k, "champion_key"] == fin.loc[k, "winnerKey"] and s.loc[k, "final_pom"] == fin.loc[k, "player_of_match"]
             for k in fin.index)
    rows.append(("Table check", "Season champions & final POM (12 finals)", len(fin), len(fin) if ok else -1,
                 "PASS" if ok else "FAIL"))
    pa = pd.read_csv(VALIDATION_DIR / "validation_player_awards_all.csv").set_index("PlayerKey")
    pc = model.awards.groupby("player").size()
    ok = len(pa) == len(pc) and all(pc.get(k, 0) == pa.loc[k, "POM Awards"] for k in pa.index)
    rows.append(("Table check", f"POM awards for all {len(pa)} players", len(pa), len(pc), "PASS" if ok else "FAIL"))
    out = pd.DataFrame(rows, columns=["Type", "Check", "Expected", "Actual", "Status"])
    return out


def summary(df: pd.DataFrame) -> tuple[int, int]:
    return int((df.Status == "PASS").sum()), len(df)
