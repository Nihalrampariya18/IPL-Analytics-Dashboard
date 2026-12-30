"""Filtered analysis context shared by every page."""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd
from .data import Model


@dataclass
class Ctx:
    model: Model
    lo: int
    hi: int
    fm: pd.DataFrame
    tm: pd.DataFrame
    aw: pd.DataFrame
    color: dict
    name: dict
    short: dict

    @property
    def teams(self): return self.model.teams
    @property
    def seasons(self): return list(range(self.lo, self.hi + 1))


def make_ctx(model: Model, lo: int, hi: int) -> Ctx:
    f = lambda d: d[(d.season >= lo) & (d.season <= hi)]
    t = model.teams
    return Ctx(model, lo, hi, f(model.matches), f(model.team_match), f(model.awards),
               dict(zip(t.team_key, t.color)), dict(zip(t.team_key, t.team_name)), dict(zip(t.team_key, t.short)))
