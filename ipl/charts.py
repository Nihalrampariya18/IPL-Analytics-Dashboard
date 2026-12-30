"""Plotly figure builders with a consistent premium dark style."""
from __future__ import annotations
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from .config import *

FONT = "Inter, Segoe UI, system-ui, sans-serif"
HEAT = [[0, CARD], [0.001, "#1E3A5F"], [0.72, BLUE], [0.73, ORANGE], [1, ORANGE]]  # crisp: top ~quarter highlighted in orange


def rgba(h: str, a: float) -> str:
    h = h.lstrip("#")
    return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})"


def style(fig: go.Figure, height: int = 360, title: str | None = None, legend: bool = False, hover="closest"):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height, hovermode=hover,
        font=dict(family=FONT, color=MUTED, size=12), margin=dict(l=10, r=14, t=44 if title else 14, b=10),
        title=dict(text=title, x=0.01, xanchor="left", font=dict(size=14, color=TEXT, family=FONT)) if title else None,
        showlegend=legend, legend=dict(orientation="h", y=1.03, yanchor="bottom", x=1, xanchor="right", bgcolor="rgba(0,0,0,0)",
                                       font=dict(color=MUTED, size=11)),
        hoverlabel=dict(bgcolor=CARD_HI, bordercolor=BORDER, font=dict(color=TEXT, family=FONT, size=12)),
        bargap=0.28, transition=dict(duration=350, easing="cubic-in-out"))
    fig.update_xaxes(gridcolor=rgba(BORDER, .0), zeroline=False, linecolor=BORDER, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    fig.update_yaxes(gridcolor=rgba(BORDER, .9), zeroline=False, linecolor=rgba(BORDER, 0), tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    return fig


def empty(msg="No data for the current selection", height=300):
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False, font=dict(color=MUTED, size=14))
    fig.update_xaxes(visible=False); fig.update_yaxes(visible=False)
    return style(fig, height)


# ------------------------------------------------------------ overview
def matches_by_season(fm):
    if fm.empty: return empty()
    g = fm.groupby(["season", "result_type"]).size().unstack(fill_value=0)
    fig = go.Figure()
    for col, color in [("Normal", BLUE), ("Tie", ORANGE), ("No Result", RED)]:
        if col in g:
            fig.add_bar(x=g.index, y=g[col], name={"Tie": "Super Over", "Normal": "Decided in regulation"}.get(col, col),
                        marker=dict(color=color, line=dict(width=0)), hovertemplate="%{x}: %{y}<extra>" + col + "</extra>")
    tot = g.sum(axis=1)
    fig.add_trace(go.Scatter(x=tot.index, y=tot, mode="text", text=tot, textposition="top center", showlegend=False,
                             textfont=dict(color=TEXT, size=11), hoverinfo="skip"))
    fig.update_layout(barmode="stack")
    fig.update_xaxes(type="category", title=None)
    return style(fig, 340, "Matches per season", legend=True)


def wins_leaderboard(tt: pd.DataFrame, top: int = 13):
    if tt.empty: return empty()
    d = tt.sort_values("wins").tail(top)
    fig = go.Figure(go.Bar(
        x=d.wins, y=d.team_name, orientation="h", marker=dict(color=d.color, line=dict(width=0)),
        text=[f"{w}  ·  {p*100:.1f}%" for w, p in zip(d.wins, d.win_pct)], textposition="outside", cliponaxis=False,
        textfont=dict(color=TEXT, size=11), customdata=np.stack([d.matches, d.titles], axis=1),
        hovertemplate="<b>%{y}</b><br>Wins: %{x}<br>Matches: %{customdata[0]}<br>Titles: %{customdata[1]}<extra></extra>"))
    fig.update_xaxes(range=[0, d.wins.max() * 1.25], title=None)
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
    return style(fig, 460, "Wins leaderboard  (wins · win %)")


def toss_decision_trend(fm):
    if fm.empty: return empty()
    g = fm.groupby(["season", "toss_decision"]).size().unstack(fill_value=0)
    share = g.div(g.sum(axis=1), axis=0)
    fig = go.Figure()
    fig.add_bar(x=g.index, y=share.get("Field", 0), name="Chose to field", marker_color=BLUE)
    fig.add_bar(x=g.index, y=share.get("Bat", 0), name="Chose to bat", marker_color=ORANGE)
    fig.update_layout(barmode="stack")
    fig.update_yaxes(tickformat=".0%", range=[0, 1])
    fig.update_xaxes(type="category")
    return style(fig, 340, "Toss decision by season", legend=True)


def toss_decision_outcome(fm):
    n = fm[fm.is_normal == 1]
    if n.empty: return empty()
    g = n.groupby("toss_decision").agg(win=("toss_winner_won", "mean"), n=("toss_winner_won", "size")).reset_index()
    fig = go.Figure(go.Bar(x=g.toss_decision.map({"Bat": "Chose to bat", "Field": "Chose to field"}), y=g.win,
                           marker_color=[ORANGE if d == "Bat" else BLUE for d in g.toss_decision],
                           text=[f"{v*100:.1f}%<br>n={k}" for v, k in zip(g.win, g.n)], textposition="outside",
                           textfont=dict(color=TEXT)))
    fig.add_hline(y=.5, line_dash="dot", line_color=MUTED, annotation_text="50%", annotation_font_color=MUTED)
    fig.update_yaxes(range=[0, 0.8], tickformat=".0%")
    return style(fig, 340, "Toss winner wins the match… when choosing")


def result_distribution(fm):
    if fm.empty: return empty()
    lab = fm.margin_type.map({"Runs": "Won batting first", "Wickets": "Won chasing", "Super Over": "Super Over", "No Result": "No result"})
    g = lab.value_counts()
    cmap = {"Won batting first": ORANGE, "Won chasing": BLUE, "Super Over": PURPLE, "No result": RED}
    fig = go.Figure(go.Pie(labels=g.index, values=g.values, hole=.64, sort=False, textinfo="none",
                           marker=dict(colors=[cmap[l] for l in g.index], line=dict(color=BG, width=3)),
                           hovertemplate="%{label}<br>%{value} matches (%{percent})<extra></extra>"))
    fig.add_annotation(text=f"<b>{len(fm)}</b><br><span style='font-size:11px'>matches</span>", showarrow=False,
                       font=dict(size=24, color=TEXT), x=0.5, y=0.5)
    fig = style(fig, 340, "How matches were decided", legend=True)
    fig.update_layout(legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.02, yanchor="top"), margin=dict(b=40))
    return fig


def batting_order_trend(fm):
    n = fm[fm.is_normal == 1]
    if n.empty: return empty()
    g = n.groupby("season").bat_first_won.mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=g.index, y=g.values, mode="lines+markers", name="Batting first wins",
                             line=dict(color=ORANGE, width=3), marker=dict(size=8),
                             fill="tozeroy", fillcolor=rgba(ORANGE, .08)))
    fig.add_trace(go.Scatter(x=g.index, y=1 - g.values, mode="lines+markers", name="Chasing wins",
                             line=dict(color=BLUE, width=3), marker=dict(size=8)))
    fig.add_hline(y=.5, line_dash="dot", line_color=DIM)
    fig.update_yaxes(tickformat=".0%", range=[.2, .8]); fig.update_xaxes(type="category")
    return style(fig, 340, "Batting first vs chasing: win rate by season", legend=True, hover="x unified")


def margin_by_season(fm):
    d = fm[(fm.dl_applied == 0)]
    if d.empty: return empty()
    r = d[d.win_by_runs > 0].groupby("season").win_by_runs.mean()
    w = d[d.win_by_wickets > 0].groupby("season").win_by_wickets.mean()
    fig = go.Figure()
    fig.add_bar(x=r.index, y=r.values, name="Avg win by runs", marker_color=rgba(ORANGE, .85))
    fig.add_trace(go.Scatter(x=w.index, y=w.values, name="Avg wickets in hand (chases)", yaxis="y2", mode="lines+markers",
                             line=dict(color=BLUE, width=3), marker=dict(size=8)))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, color=BLUE, range=[0, 10]))
    fig.update_xaxes(type="category")
    return style(fig, 340, "Winning margins by season (excl. D/L)", legend=True)


# ------------------------------------------------------------ teams
def team_season_chart(ts: pd.DataFrame, color: str):
    if ts.empty: return empty()
    fig = go.Figure()
    fig.add_bar(x=ts.season, y=ts.wins, name="Wins", marker=dict(color=[YELLOW if t else rgba(color, .85) for t in ts.titles]),
                text=ts.wins, textposition="outside", textfont=dict(color=TEXT), customdata=np.stack([ts.matches, ts.titles], axis=1),
                hovertemplate="%{x}: %{y} wins from %{customdata[0]} matches<extra></extra>")
    fig.add_trace(go.Scatter(x=ts.season, y=ts.win_pct, name="Win %", yaxis="y2", mode="lines+markers",
                             line=dict(color=BLUE, width=3), marker=dict(size=8)))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", tickformat=".0%", range=[0, 1], showgrid=False, color=BLUE))
    fig.update_xaxes(type="category")
    fig = style(fig, 360, "Season-wise performance  (gold bar = title season)", legend=True)
    return fig


def margin_distribution(t: pd.DataFrame, color: str):
    """Distribution of the team's winning margins: runs (batting first) and wickets (chasing)."""
    w = t[(t.is_winner == 1) & (t.is_normal == 1)]
    runs = w[(w.batted_first == 1) & (w.dl_applied == 0)].win_by_runs
    wk = w[(w.batted_first == 0) & (w.dl_applied == 0)].win_by_wickets
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Wins batting first - margin in runs", "Wins chasing - wickets in hand"))
    if len(runs):
        fig.add_trace(go.Histogram(x=runs, xbins=dict(start=0, end=150, size=10), marker=dict(color=color, line=dict(color=BG, width=1)),
                                   hovertemplate="%{x} runs: %{y} wins<extra></extra>"), 1, 1)
    if len(wk):
        c = wk.value_counts().reindex(range(1, 11), fill_value=0)
        fig.add_trace(go.Bar(x=c.index, y=c.values, marker=dict(color=BLUE), hovertemplate="%{x} wkts: %{y} wins<extra></extra>"), 1, 2)
    fig.update_annotations(font=dict(size=12, color=TEXT))
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    fig = style(fig, 330)
    fig.update_xaxes(dtick=1, row=1, col=2)
    fig.update_layout(bargap=0.08)
    return fig


def toss_outcome_chart(t: pd.DataFrame, color: str):
    d = t[t.is_decided == 1].copy()
    if d.empty: return empty()
    d["toss"] = np.where(d.toss_won == 1, "Won toss", "Lost toss")
    d["order"] = np.where(d.batted_first == 1, "Batted first", "Chased")
    g = d.groupby(["toss", "order"]).agg(win=("is_winner", "mean"), n=("is_winner", "size")).reset_index()
    fig = px.bar(g, x="toss", y="win", color="order", barmode="group", text=g.win.map(lambda v: f"{v*100:.0f}%"),
                 color_discrete_map={"Batted first": ORANGE, "Chased": BLUE}, custom_data=["n"])
    fig.update_traces(textposition="outside", textfont_color=TEXT, hovertemplate="%{x} · %{fullData.name}<br>Win rate %{y:.1%} (n=%{customdata[0]})<extra></extra>")
    fig.update_yaxes(range=[0, 1.05], tickformat=".0%", title=None); fig.update_xaxes(title=None)
    fig.update_layout(legend_title_text="")
    return style(fig, 330, "Win rate by toss result and batting order", legend=True)


def h2h_chart(h: pd.DataFrame, a_name, b_name, a_col, b_col):
    if h.empty: return empty("These franchises never met in the selected seasons")
    g = h.groupby("season").agg(a=("is_winner", "sum"), b=("is_loser", "sum")).reset_index()
    fig = go.Figure()
    fig.add_bar(x=g.season, y=g.a, name=a_name, marker_color=a_col)
    fig.add_bar(x=g.season, y=g.b, name=b_name, marker_color=b_col)
    fig.update_layout(barmode="group"); fig.update_xaxes(type="category"); fig.update_yaxes(dtick=1)
    return style(fig, 320, "Head-to-head wins by season", legend=True)


def h2h_heatmap(mat: pd.DataFrame, teams: pd.DataFrame, highlight=None):
    order = [k for k in teams.sort_values("first_season").team_key if k in mat.index]
    short = dict(zip(teams.team_key, teams.short))
    z = mat.reindex(index=order, columns=order)
    text = z.map(lambda v: "" if v != v else f"{v*100:.0f}")
    fig = go.Figure(go.Heatmap(z=z.values, x=[short[k] for k in order], y=[short[k] for k in order], text=text.values,
                               texttemplate="%{text}", textfont=dict(size=10, color=TEXT), xgap=2, ygap=2,
                               colorscale=[[0, "#1E3A5F"], [.5, "#2B5C8A"], [.75, BLUE], [1, ORANGE]], zmin=0, zmax=1,
                               hovertemplate="%{y} vs %{x}: %{z:.0%} win rate<extra></extra>",
                               colorbar=dict(tickformat=".0%", thickness=10, len=.8, outlinewidth=0, tickfont=dict(color=MUTED))))
    fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)"); fig.update_xaxes(side="top", gridcolor="rgba(0,0,0,0)")
    return style(fig, 520, "Head-to-head win % matrix  (row team beats column team)")


def team_radar(cmp: pd.DataFrame, names: dict, colors: dict):
    axes = ["Win %", "Toss Win %", "Bat-First Win %", "Chase Win %", "Toss Win Conversion %"]
    fig = go.Figure()
    for r in cmp.itertuples(index=False):
        r = r._asdict() if hasattr(r, "_asdict") else r
    for _, r in cmp.iterrows():
        vals = [0 if pd.isna(r[a]) else r[a] for a in axes]
        c = colors[r.team_key]
        fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=axes + axes[:1], name=names[r.team_key], fill="toself",
                                      line=dict(color=c, width=3), fillcolor=rgba(c, .16),
                                      hovertemplate="%{theta}: %{r:.1%}<extra>" + names[r.team_key] + "</extra>"))
    fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[0, 1], tickformat=".0%", gridcolor=BORDER,
                                                                         linecolor=BORDER, tickfont=dict(color=DIM, size=9)),
                                 angularaxis=dict(gridcolor=BORDER, linecolor=BORDER, tickfont=dict(color=TEXT, size=11))))
    return style(fig, 420, "Team profile comparison", legend=True)


def compare_bars(cmp: pd.DataFrame, names: dict, colors: dict, metrics: list[str], title: str, pct_fmt=False):
    fig = go.Figure()
    for _, r in cmp.iterrows():
        fig.add_bar(x=metrics, y=[r[m] for m in metrics], name=names[r.team_key], marker_color=colors[r.team_key],
                    text=[f"{r[m]*100:.0f}%" if pct_fmt else f"{r[m]:.0f}" for m in metrics], textposition="outside", textfont=dict(color=TEXT))
    fig.update_layout(barmode="group")
    if pct_fmt: fig.update_yaxes(tickformat=".0%", range=[0, 1.05])
    return style(fig, 340, title, legend=True)


# ------------------------------------------------------------ players
def player_leaderboard(pt: pd.DataFrame, top: int = 15, highlight: str | None = None):
    if pt.empty: return empty()
    d = pt.head(top).iloc[::-1]
    cols = [ORANGE if p == highlight else BLUE for p in d.player]
    fig = go.Figure(go.Bar(x=d.awards, y=d.display_name, orientation="h", marker=dict(color=cols),
                           text=d.awards, textposition="outside", textfont=dict(color=TEXT), cliponaxis=False,
                           customdata=np.stack([d.seasons, d["first"], d["last"]], axis=1),
                           hovertemplate="<b>%{y}</b><br>%{x} awards in %{customdata[0]} seasons (%{customdata[1]}-%{customdata[2]})<extra></extra>"))
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)"); fig.update_xaxes(range=[0, d.awards.max() * 1.2])
    return style(fig, max(360, 26 * len(d) + 70), f"Top {len(d)} Player of the Match winners")


def awards_by_season(aw: pd.DataFrame, seasons: list[int], color=ORANGE, title="Awards by season"):
    c = aw.groupby("season").size().reindex(seasons, fill_value=0)
    fig = go.Figure(go.Bar(x=c.index, y=c.values, marker_color=color, text=[v if v else "" for v in c.values],
                           textposition="outside", textfont=dict(color=TEXT)))
    fig.update_xaxes(type="category"); fig.update_yaxes(dtick=1, range=[0, max(3, c.max() + 1)])
    return style(fig, 320, title)


def awards_by_team(aw: pd.DataFrame, teams: pd.DataFrame):
    if aw.empty: return empty()
    c = aw.groupby("award_team_key").size().rename("n").reset_index().merge(teams[["team_key", "team_name", "color"]],
                                                                          left_on="award_team_key", right_on="team_key").sort_values("n")
    fig = go.Figure(go.Bar(x=c.n, y=c.team_name, orientation="h", marker_color=c.color, text=c.n, textposition="outside",
                           textfont=dict(color=TEXT)))
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
    return style(fig, 320, "Awards by winning side (proxy for team)")


def awards_heatmap(aw: pd.DataFrame, pt: pd.DataFrame, seasons: list[int], top=15):
    names = pt.head(top)
    if names.empty: return empty()
    z = (aw[aw.player.isin(names.player)].pivot_table(index="player", columns="season", values="match_id", aggfunc="count", fill_value=0)
         .reindex(index=names.player, columns=seasons, fill_value=0))
    lab = dict(zip(names.player, names.display_name))
    fig = go.Figure(go.Heatmap(z=z.values, x=[str(s) for s in seasons], y=[lab[p] for p in z.index], xgap=3, ygap=3,
                               colorscale=HEAT,
                               text=z.replace(0, "").values, texttemplate="%{text}", textfont=dict(color=BG, size=11),
                               hovertemplate="%{y} · %{x}: %{z} awards<extra></extra>", showscale=False))
    fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
    return style(fig, max(380, 28 * top + 60), f"Award heatmap: top {top} players × season")


def awards_distribution(pt: pd.DataFrame):
    c = pt.groupby("awards").size()
    fig = go.Figure(go.Bar(x=c.index, y=c.values, marker=dict(color=BLUE),
                           text=c.values, textposition="outside", textfont=dict(color=TEXT),
                           hovertemplate="%{y} players won exactly %{x} award(s)<extra></extra>"))
    fig.update_xaxes(title="Awards won", dtick=1)
    fig.update_yaxes(title="Number of players", range=[0, c.max() * 1.18])
    return style(fig, 320, "How concentrated are the awards?")


def player_compare(aw: pd.DataFrame, a: str, b: str, na: str, nb: str, seasons: list[int]):
    ca = aw[aw.player == a].groupby("season").size().reindex(seasons, fill_value=0)
    cb = aw[aw.player == b].groupby("season").size().reindex(seasons, fill_value=0)
    fig = go.Figure()
    fig.add_bar(x=seasons, y=ca.values, name=na, marker_color=ORANGE)
    fig.add_bar(x=seasons, y=cb.values, name=nb, marker_color=BLUE)
    fig.update_layout(barmode="group"); fig.update_xaxes(type="category"); fig.update_yaxes(dtick=1)
    return style(fig, 320, "Awards by season: head-to-head", legend=True)


# ------------------------------------------------------------ venues
def venue_bar(vt: pd.DataFrame, top: int = 15):
    if vt.empty: return empty()
    d = vt.head(top).iloc[::-1]
    fig = go.Figure(go.Bar(x=d.matches, y=d.venue_short + " · " + d.city, orientation="h",
                           marker=dict(color=[ORANGE if i == len(d) - 1 else BLUE for i in range(len(d))]),
                           text=d.matches, textposition="outside", textfont=dict(color=TEXT), cliponaxis=False))
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)"); fig.update_xaxes(range=[0, d.matches.max() * 1.15])
    return style(fig, max(380, 26 * len(d) + 70), f"Most-used venues (top {len(d)})")


def venue_treemap(fm: pd.DataFrame):
    if fm.empty: return empty()
    g = fm.groupby(["country", "city", "venue_short"]).size().rename("matches").reset_index()
    fig = px.treemap(g, path=[px.Constant("IPL"), "country", "city", "venue_short"], values="matches",
                     color="matches", color_continuous_scale=[[0, "#1E3A5F"], [1, BLUE]])
    fig.update_traces(marker=dict(line=dict(color=BG, width=2)), textfont=dict(color=TEXT, family=FONT),
                      hovertemplate="<b>%{label}</b><br>%{value} matches<extra></extra>", root_color="rgba(0,0,0,0)")
    fig.update_coloraxes(showscale=False)
    return style(fig, 420, "Where the matches were played: country → city → venue")


def city_bar(fm: pd.DataFrame, top=15):
    if fm.empty: return empty()
    c = fm.groupby("city").size().sort_values().tail(top)
    fig = go.Figure(go.Bar(x=c.values, y=c.index, orientation="h", marker_color=BLUE, text=c.values, textposition="outside",
                           textfont=dict(color=TEXT), cliponaxis=False))
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)"); fig.update_xaxes(range=[0, c.max() * 1.15])
    return style(fig, 420, f"Matches by city (top {len(c)})")


def venue_map(fm: pd.DataFrame, cities: pd.DataFrame):
    g = fm.groupby("city").size().rename("matches").reset_index().merge(cities, on="city")
    if g.empty: return empty()
    fig = go.Figure(go.Scattergeo(lon=g.Longitude, lat=g.Latitude, text=g.city, mode="markers",
                                  marker=dict(size=np.sqrt(g.matches) * 4.2, color=g.matches, opacity=.82,
                                              colorscale=[[0, BLUE], [1, ORANGE]], line=dict(color=TEXT, width=.6)),
                                  customdata=np.stack([g.matches, g.country], axis=1),
                                  hovertemplate="<b>%{text}</b> (%{customdata[1]})<br>%{customdata[0]} matches<extra></extra>"))
    fig.update_geos(projection_type="natural earth", showland=True, landcolor="#16213a", showocean=True, oceancolor=BG,
                    showcountries=True, countrycolor=BORDER, coastlinecolor=BORDER, showframe=False, bgcolor="rgba(0,0,0,0)",
                    lonaxis_range=[8, 100], lataxis_range=[-38, 36])
    return style(fig, 420, "Match map (approximate city coordinates)")


def venue_season_heat(fm: pd.DataFrame, vt: pd.DataFrame, top=12):
    if fm.empty: return empty()
    names = vt.head(top).venue.tolist()
    z = fm[fm.venue.isin(names)].pivot_table(index="venue", columns="season", values="match_id", aggfunc="count", fill_value=0)
    z = z.reindex(index=names).fillna(0)
    lab = dict(zip(vt.venue, vt.venue_short + " · " + vt.city))
    fig = go.Figure(go.Heatmap(z=z.values, x=[str(c) for c in z.columns], y=[lab[v] for v in z.index], xgap=3, ygap=3,
                               colorscale=HEAT,
                               text=z.replace(0, "").values, texttemplate="%{text}", textfont=dict(color=BG, size=11), showscale=False,
                               hovertemplate="%{y} · %{x}: %{z} matches<extra></extra>"))
    fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
    return style(fig, 440, f"Season-wise venue usage (top {len(names)} venues)")


def venue_chase_bar(vt: pd.DataFrame, min_matches=10, top=15):
    d = vt[vt.matches >= min_matches].head(top).iloc[::-1]
    if d.empty: return empty()
    lab = d.venue_short + " · " + d.city
    fig = go.Figure()
    fig.add_bar(y=lab, x=d.bat_first_win_pct, orientation="h", name="Batting first wins", marker_color=ORANGE)
    fig.add_bar(y=lab, x=d.chase_win_pct, orientation="h", name="Chasing wins", marker_color=BLUE)
    fig.update_layout(barmode="group"); fig.update_xaxes(tickformat=".0%", range=[0, 1])
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
    return style(fig, max(420, 40 * len(d) + 80), f"Does batting first or chasing win? (venues with ≥{min_matches} matches)", legend=True)


def venue_compare(vt: pd.DataFrame, venues: list[str]):
    d = vt[vt.venue.isin(venues)]
    fig = go.Figure()
    metrics = [("bat_first_win_pct", "Bat-first win %"), ("chase_win_pct", "Chase win %"), ("chose_field_pct", "Toss winners choosing to field")]
    for i, (_, r) in enumerate(d.iterrows()):
        fig.add_bar(x=[m[1] for m in metrics], y=[r[m[0]] for m in metrics], name=f"{r.venue_short} · {r.city}", marker_color=SEQ[i % len(SEQ)],
                    text=[f"{r[m[0]]*100:.0f}%" for m in metrics], textposition="outside", textfont=dict(color=TEXT))
    fig.update_layout(barmode="group"); fig.update_yaxes(tickformat=".0%", range=[0, 1.05])
    return style(fig, 360, "Venue comparison", legend=True)
