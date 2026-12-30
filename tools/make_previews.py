"""Developer tool: renders static PNG previews of each page from the dashboard's own chart functions.
Needs:  pip install kaleido==0.2.1 pillow      (not required to run the dashboard)"""
import io, os, sys
sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
from ipl.data import build_model
from ipl import metrics as M, charts as C
from ipl.config import *

OUT = "previews"; os.makedirs(OUT, exist_ok=True)
W = 1700
def font(sz, bold=False):
    for p in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
rgb = lambda h: tuple(int(h.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))

def fig_img(fig, w, h):
    fig.update_layout(width=w, height=h)
    return Image.open(io.BytesIO(fig.to_image(format="png", width=w, height=h, scale=1))).convert("RGBA")

def canvas(h):
    im = Image.new("RGB", (W, h), rgb(BG)); return im, ImageDraw.Draw(im)

def hero(d, title, eyebrow, sub):
    d.rounded_rectangle((30, 24, W - 30, 150), 22, fill=rgb(CARD), outline=rgb(BORDER))
    d.text((60, 42), eyebrow.upper(), fill=rgb(ORANGE), font=font(13, True))
    d.text((60, 66), title.upper(), fill=rgb(TEXT), font=font(36, True))
    d.text((60, 116), sub, fill=rgb(MUTED), font=font(14))

def kpis(d, items, y=170):
    n = len(items); gap = 16; w = (W - 60 - gap * (n - 1)) // n
    for i, (l, v, s, ac) in enumerate(items):
        x = 30 + i * (w + gap)
        d.rounded_rectangle((x, y, x + w, y + 104), 16, fill=rgb(CARD), outline=rgb(BORDER))
        d.rounded_rectangle((x, y, x + w, y + 4), 2, fill=rgb(ac))
        d.text((x + 18, y + 16), l.upper(), fill=rgb(MUTED), font=font(11, True))
        d.text((x + 18, y + 38), str(v), fill=rgb(TEXT), font=font(30, True))
        d.text((x + 18, y + 80), s[:32], fill=rgb(MUTED), font=font(11))

def paste_fig(im, fig, x, y, w, h):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, y, x + w, y + h), 16, fill=rgb(CARD), outline=rgb(BORDER))
    f = fig_img(fig, w - 16, h - 12); im.paste(f, (x + 8, y + 6), f)

def table(im, df, x, y, w, rows=9, hdr_h=34, row_h=32):
    d = ImageDraw.Draw(im); cols = list(df.columns); cw = w / len(cols)
    d.rounded_rectangle((x, y, x + w, y + hdr_h + rows * row_h + 8), 14, fill=rgb(CARD), outline=rgb(BORDER))
    for i, c in enumerate(cols): d.text((x + 14 + i * cw, y + 10), str(c).upper()[:int(cw / 8)], fill=rgb(MUTED), font=font(11, True))
    for r, (_, row) in enumerate(df.head(rows).iterrows()):
        yy = y + hdr_h + r * row_h
        if r % 2: d.rectangle((x + 2, yy, x + w - 2, yy + row_h), fill=rgb("#1B263D"))
        for i, c in enumerate(cols): d.text((x + 14 + i * cw, yy + 8), str(row[c])[:int(cw / 7.2)], fill=rgb(TEXT), font=font(12))

model = build_model()
fm, tm, aw = model.matches, model.team_match, model.awards
tt = M.team_table(tm, model.teams); k = M.league_kpis(fm, tm, aw); ts = M.toss_stats(tm)
color = dict(zip(model.teams.team_key, model.teams.color)); name = dict(zip(model.teams.team_key, model.teams.team_name))
seasons = list(range(2008, 2020))

# ---- 1 overview
im, d = canvas(1530); hero(d, "IPL Overview", "Season 2008 - 2019 · 756 matches", "The league at a glance: volume, power rankings, toss strategy and how matches were won.")
kpis(d, [("Matches", "756", "752 decided · 4 no result", ORANGE), ("Seasons", "12", "2008 - 2019", BLUE), ("Franchises", "13", "merged from team names", PURPLE),
         ("Venues", "34", "in 31 cities", GREEN), ("POM winners", "226", "752 awards", ORANGE), ("Chasing wins", f"{ts['chase_win_pct']*100:.1f}%", f"batting first: {ts['bat_first_win_pct']*100:.1f}%", BLUE)])
paste_fig(im, C.matches_by_season(fm), 30, 300, 820, 360); paste_fig(im, C.wins_leaderboard(tt), 870, 300, 800, 480)
paste_fig(im, C.toss_decision_trend(fm), 30, 800, 540, 340); paste_fig(im, C.toss_decision_outcome(fm), 585, 800, 540, 340); paste_fig(im, C.result_distribution(fm), 1140, 800, 530, 340)
paste_fig(im, C.batting_order_trend(fm), 30, 1160, 820, 340); paste_fig(im, C.margin_by_season(fm), 870, 1160, 800, 340)
im.save(f"{OUT}/1_overview.png")

# ---- 2 teams (MI)
key = "MI"; t = tm[tm.team_key == key]; rec = M.team_table(t, model.teams).iloc[0]; tso = M.toss_stats(t)
im, d = canvas(1560); hero(d, "Team Analytics · Mumbai Indians", "Franchise explorer", "Delhi & Rising Pune merged · Deccan ≠ Sunrisers")
kpis(d, [("Matches", int(rec.matches), "0 no result", color[key]), ("Wins", int(rec.wins), f"{int(rec.losses)} losses", ORANGE), ("Win %", f"{rec.win_pct*100:.1f}%", "of decided", BLUE),
         ("Titles", int(rec.titles), f"{int(rec.finals)} finals", YELLOW), ("Toss win %", f"{tso['toss_win_pct']*100:.1f}%", f"{tso['toss_wins']} tosses won", PURPLE),
         ("Chase / bat-first", f"{tso['chase_win_pct']*100:.0f}% / {tso['bat_first_win_pct']*100:.0f}%", "win %", GREEN)])
paste_fig(im, C.team_season_chart(M.team_season_table(t, key), color[key]), 30, 300, 1640, 380)
paste_fig(im, C.margin_distribution(t, color[key]), 30, 700, 1060, 350); paste_fig(im, C.toss_outcome_chart(t, color[key]), 1110, 700, 560, 350)
cmp = M.team_compare(tm, ["MI", "CSK", "KKR"]); paste_fig(im, C.team_radar(cmp, name, color), 30, 1070, 800, 450)
paste_fig(im, C.h2h_heatmap(M.h2h_matrix(tm), model.teams), 850, 1070, 820, 480) if False else None
im.save(f"{OUT}/2_teams.png")
im2, d2 = canvas(620); paste_fig(im2, C.h2h_heatmap(M.h2h_matrix(tm), model.teams), 30, 20, 1000, 580); im2.save(f"{OUT}/2b_team_heatmap.png")

# ---- 3 players
pt = M.player_table(aw, model.players)
im, d = canvas(1500); hero(d, "Player Analytics", "Player of the Match", "Award counts and history - built only from what the data records (no batting / bowling data).")
kpis(d, [("Awards", len(aw), "decided matches with a POM", ORANGE), ("Players", len(pt), "distinct winners", BLUE), ("Most awards", int(pt.iloc[0].awards), pt.iloc[0].display_name, PURPLE),
         ("One-time winners", int((pt.awards == 1).sum()), f"{(pt.awards == 1).mean()*100:.0f}% of players", GREEN), ("Finals awards", int(aw.is_final.sum()), "derived finals", YELLOW)])
paste_fig(im, C.player_leaderboard(pt, 15), 30, 300, 800, 470); paste_fig(im, C.awards_distribution(pt), 850, 300, 820, 340)
paste_fig(im, C.awards_heatmap(aw, pt, seasons, 12), 30, 790, 1000, 480)
g = aw[aw.player == "CH Gayle"]; paste_fig(im, C.awards_by_season(g, seasons, color["RCB"], "CH Gayle - awards by season"), 1050, 790, 620, 300)
paste_fig(im, C.player_compare(aw, "CH Gayle", "AB de Villiers", "CH Gayle", "AB de Villiers", seasons), 1050, 1100, 620, 300)
im.save(f"{OUT}/3_players.png")

# ---- 4 venues
vt = M.venue_table(fm, tm)
im, d = canvas(1620); hero(d, "Venue Analytics", "Grounds & cities", "41 raw spellings → 34 venues · India, South Africa (2009), UAE (2014)")
kpis(d, [("Venues", 34, "31 cities", ORANGE), ("Matches", 756, "3 countries", BLUE), ("Busiest venue", int(vt.iloc[0].matches), f"{vt.iloc[0].venue_short} · {vt.iloc[0].city}", PURPLE),
         ("Abroad", int((fm.country != 'India').sum()), "SA / UAE matches", GREEN), ("Avg / venue", f"{756/34:.1f}", "matches", YELLOW)])
paste_fig(im, C.venue_bar(vt, 15), 30, 300, 820, 470); paste_fig(im, C.venue_treemap(fm), 870, 300, 800, 470)
paste_fig(im, C.city_bar(fm, 15), 30, 790, 820, 440); paste_fig(im, C.venue_season_heat(fm, vt, 12), 870, 790, 800, 470)
paste_fig(im, C.venue_chase_bar(vt, 10, 12), 30, 1250, 1640, 340) if False else None
im.save(f"{OUT}/4_venues.png")

# ---- 5 explorer
f2 = fm.sort_values(["date", "match_id"], ascending=False).copy()
tb = pd.DataFrame({"Date": f2.date.dt.strftime("%d %b %Y"), "Match": f2.team1_name + " vs " + f2.team2_name, "Venue": f2.venue_short + " · " + f2.city,
                   "Winner": f2.winner_name.fillna("-"), "Margin": f2.margin_text, "Player of the Match": f2.pom.fillna("-")})
im, d = canvas(900); hero(d, "Match Explorer", "Search every match", "Filter by season, team, venue, city, winner, result, toss and free text.")
kpis(d, [("Matches found", 756, "of 756 in range", ORANGE), ("Decided", 752, "", BLUE), ("Super Overs", 9, "", PURPLE), ("No result", 4, "", RED), ("D/L matches", 19, "", GREEN)])
table(im, tb, 30, 300, 1640, rows=10)
r = f2.iloc[0]; d = ImageDraw.Draw(im)
d.rounded_rectangle((30, 690, W - 30, 880), 20, fill=rgb(CARD), outline=rgb(BORDER))
d.text((W // 2 - 180, 710), f"{r.team1_short}   VS   {r.team2_short}", fill=rgb(TEXT), font=font(34, True))
d.text((W // 2 - 260, 770), f"{r.winner_name} won by {r.margin_text}", fill=rgb(ORANGE), font=font(22, True))
d.text((W // 2 - 260, 810), f"{r.date:%A, %d %B %Y} · {r.venue}, {r.city}", fill=rgb(MUTED), font=font(14))
d.text((W // 2 - 260, 836), f"Player of the Match: {r.pom}", fill=rgb(MUTED), font=font(14))
im.save(f"{OUT}/5_match_explorer.png")
print("previews:", sorted(os.listdir(OUT)))
