"""Headless functional tests: every page renders without exceptions under many filter combinations.
Run from the project root:   python -m pytest tests -q     (or: python tests/test_pages.py)"""
import os, sys, itertools
sys.path.insert(0, os.getcwd())
from streamlit.testing.v1 import AppTest

PAGES = ["overview", "teams", "players", "venues", "explorer", "about"]


def _script(page, lo, hi):
    import os, sys
    sys.path.insert(0, os.getcwd())
    import importlib
    import streamlit as st
    from ipl.data import build_model
    from ipl.context import make_ctx
    from ipl.ui import inject_css

    @st.cache_resource
    def load(): return build_model()
    inject_css()
    importlib.import_module(f"ipl.pages.{page}").render(make_ctx(load(), lo, hi))


def run(page, lo=2008, hi=2019):
    at = AppTest.from_function(_script, args=(page, lo, hi), default_timeout=90)
    return at.run()


def check(at, label):
    assert not at.exception, f"{label}: {[e.value for e in at.exception]}"


def test_all_pages_default():
    for p in PAGES:
        check(run(p), p)


def test_season_ranges():
    for p, (lo, hi) in itertools.product(PAGES, [(2008, 2008), (2011, 2011), (2019, 2019), (2013, 2015), (2016, 2017)]):
        check(run(p, lo, hi), f"{p} {lo}-{hi}")


def test_teams_every_franchise_and_opponent():
    at = run("teams"); check(at, "teams")
    n = len(at.selectbox(key="team_sel").options)
    for i in range(n):
        at.selectbox(key="team_sel").select_index(i).run(); check(at, f"team #{i}")
        for j in range(min(6, len(at.selectbox(key="h2h_opp").options))):
            at.selectbox(key="h2h_opp").select_index(j).run(); check(at, f"h2h team #{i} v #{j}")


def test_players_profiles_and_compare():
    at = run("players"); check(at, "players")
    n = len(at.selectbox(key="pl_sel").options)
    for i in range(0, n, max(1, n // 40)):
        at.selectbox(key="pl_sel").select_index(i).run(); check(at, f"player #{i}")
    at.text_input(key="pl_q").input("gayle").run(); check(at, "search")
    at.text_input(key="pl_q").input("zzzz").run(); check(at, "search none")
    at.text_input(key="pl_q").input("").run()
    at.selectbox(key="pl_a").select_index(3).run(); check(at, "cmp A")
    at.selectbox(key="pl_b").select_index(0).run(); check(at, "cmp B")
    at.selectbox(key="pl_b").select_index(3).run(); check(at, "cmp same player")


def test_venues_filters():
    at = run("venues"); check(at, "venues")
    at.multiselect(key="v_country").set_value(["UAE"]).run(); check(at, "UAE only")
    at.multiselect(key="v_country").set_value([]).run(); check(at, "none")
    at.multiselect(key="v_country").set_value(["India", "South Africa"]).run(); check(at, "IN+SA")


def test_explorer_filters():
    at = run("explorer"); check(at, "explorer")
    at.multiselect(key="ex_season").set_value([2013]).run(); check(at, "season")
    at.multiselect(key="ex_team").set_value(["MI", "CSK"]).run(); check(at, "team")
    at.multiselect(key="ex_res").set_value(["Tie"]).run(); check(at, "tie")
    at.multiselect(key="ex_res").set_value(["No Result"]).run(); check(at, "nr")
    at.text_input(key="ex_q").input("kohli").run(); check(at, "text")
    at.text_input(key="ex_q").input("qqqq").run(); check(at, "empty")


def test_full_app_boots():
    at = AppTest.from_file(os.path.join(os.getcwd(), "app.py"), default_timeout=90).run(); check(at, "app")
    at.slider(key="season_range").set_value((2010, 2014)).run(); check(at, "slider")


if __name__ == "__main__":
    import traceback
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS", n)
            except Exception: fails += 1; print("FAIL", n); traceback.print_exc()
    sys.exit(1 if fails else 0)
