"""Match-card positions in Home/Away mode match the Standings tab's tables.

The fixture list's per-club stats carry `pos` (overall table), plus
`home_pos` and `away_pos` (home-only and away-only tables). These must be the
same numbers the Standings tab shows, so both are built from the same rows here
and compared.
"""

from datetime import date

from app import standings
from app.fixturelist import _team_stats


def _row(day, home, away, home_goals, away_goals):
    return {"played_on": date(2026, 9, day), "home": home, "away": away,
            "home_goals": home_goals, "away_goals": away_goals}


# Chosen so each club sits in a different place in each table:
#   overall  B 1st, A 2nd, C 3rd
#   home     A 1st, B 2nd, C 3rd
#   away     B 1st, A 2nd, C 3rd
ROWS = [
    _row(1, "A", "B", 3, 0),
    _row(2, "A", "C", 3, 0),
    _row(3, "B", "C", 1, 0),
    _row(4, "C", "B", 0, 2),
    _row(5, "B", "A", 2, 0),
    _row(6, "C", "A", 1, 0),
]


def test_home_and_away_positions_are_the_split_tables():
    stats = _team_stats(ROWS)
    got = {team: (s["pos"], s["home_pos"], s["away_pos"]) for team, s in stats.items()}
    assert got == {"A": (2, 1, 2), "B": (1, 2, 1), "C": (3, 3, 3)}


def test_positions_match_the_standings_tab(monkeypatch):
    monkeypatch.setattr(standings, "fetch_results", lambda season, div: ROWS)
    league = standings._build_league(standings.SEASONS["current"], "E0")
    stats = _team_stats(ROWS)
    for table, field in (("overall", "pos"), ("home", "home_pos"), ("away", "away_pos")):
        for row in league[table]:
            assert stats[row["team"]][field] == row["pos"], (table, row["team"])


def test_no_results_yet_gives_no_positions():
    assert _team_stats([]) == {}
