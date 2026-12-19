"""Parse the raw Cricsheet JSON into two tidy tables in DuckDB.

The raw files are one nested JSON document per match. Everything downstream is
SQL, so this script does the flattening once: a `matches` table (one row per
match) and a `deliveries` table (one row per ball).
"""
import csv
import json
import pathlib

import duckdb

RAW = pathlib.Path("data/raw/ipl")
PROCESSED = pathlib.Path("data/processed")
DB = pathlib.Path("data/ipl.duckdb")

MATCH_COLS = [
    "match_id", "date", "season", "match_number", "stage", "venue", "city",
    "team1", "team2", "winner", "result", "method", "toss_winner",
    "toss_decision", "balls_per_over",
]
DELIVERY_COLS = [
    "match_id", "date", "season", "innings", "batting_team", "bowling_team",
    "over", "ball_in_over", "batter", "bowler", "runs_batter", "runs_extras",
    "runs_total", "is_legal", "is_wide", "is_noball", "wicket", "wicket_kind",
    "player_out", "super_over",
]


# Franchises that changed name keep one identity. Defunct sides (Deccan Chargers,
# Pune Warriors, Kochi Tuskers, Gujarat Lions, Rising Pune Supergiants) are left
# alone because they have no successor.
TEAM_ALIASES = {
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Kings XI Punjab": "Punjab Kings",
    "Delhi Daredevils": "Delhi Capitals",
    "Rising Pune Supergiant": "Rising Pune Supergiants",
}


def normalise_team(name):
    return TEAM_ALIASES.get(name, name)


def parse_match(path):
    doc = json.loads(path.read_text())
    info = doc["info"]
    event = info.get("event") or {}
    outcome = info.get("outcome") or {}
    toss = info.get("toss") or {}
    teams = info.get("teams") or []
    dates = info.get("dates") or []
    # Cricsheet's season field mixes formats: the 2008 season is stored as
    # "2007/08" and 2010 as "2009/10", so parsing the year out of it mislabels
    # both. Every IPL season sits inside one calendar year, so the match date is
    # the reliable source. Teams are mapped to their current franchise name.
    date = dates[0] if dates else None
    season = str(date)[:4] if date else str(info.get("season") or "")[:4]
    match_row = {
        "match_id": path.stem,
        "date": date,
        "season": season,
        "match_number": event.get("match_number"),
        "stage": event.get("stage"),
        "venue": info.get("venue"),
        "city": info.get("city"),
        "team1": normalise_team(teams[0]) if teams else None,
        "team2": normalise_team(teams[1]) if len(teams) > 1 else None,
        "winner": normalise_team(outcome.get("winner")),
        "result": outcome.get("result"),
        "method": outcome.get("method"),
        "toss_winner": toss.get("winner"),
        "toss_decision": toss.get("decision"),
        "balls_per_over": info.get("overs") or 20,
    }
    delivery_rows = []
    for innings_no, innings in enumerate(doc.get("innings", []), start=1):
        batting_team = normalise_team(innings.get("team"))
        opponents = [t for t in teams if t != batting_team]
        bowling_team = opponents[0] if opponents else None
        super_over = bool(innings.get("super_over"))
        for over in innings.get("overs", []):
            over_no = over["over"] + 1
            legal_balls = 0
            for ball in over.get("deliveries", []):
                extras = ball.get("extras") or {}
                is_wide = "wides" in extras
                is_noball = "noballs" in extras
                legal = not is_wide and not is_noball
                if legal:
                    legal_balls += 1
                wickets = ball.get("wickets") or []
                first_wicket = wickets[0] if wickets else {}
                runs = ball.get("runs") or {}
                delivery_rows.append({
                    "match_id": path.stem,
                    "date": match_row["date"],
                    "season": match_row["season"],
                    "innings": innings_no,
                    "batting_team": batting_team,
                    "bowling_team": bowling_team,
                    "over": over_no,
                    "ball_in_over": legal_balls if legal else legal_balls,
                    "batter": ball.get("batter"),
                    "bowler": ball.get("bowler"),
                    "runs_batter": runs.get("batter", 0),
                    "runs_extras": runs.get("extras", 0),
                    "runs_total": runs.get("total", 0),
                    "is_legal": legal,
                    "is_wide": is_wide,
                    "is_noball": is_noball,
                    "wicket": 1 if wickets else 0,
                    "wicket_kind": first_wicket.get("kind"),
                    "player_out": first_wicket.get("player_out"),
                    "super_over": super_over,
                })
    return match_row, delivery_rows


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    files = sorted(RAW.glob("*.json"))
    if not files:
        raise SystemExit("no raw data: run src/fetch.py first")
    matches, deliveries = [], []
    for path in files:
        match_row, delivery_rows = parse_match(path)
        matches.append(match_row)
        deliveries.extend(delivery_rows)

    match_csv = PROCESSED / "matches.csv"
    delivery_csv = PROCESSED / "deliveries.csv"
    for path, cols, rows in (
        (match_csv, MATCH_COLS, matches),
        (delivery_csv, DELIVERY_COLS, deliveries),
    ):
        with path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=cols)
            writer.writeheader()
            writer.writerows(rows)

    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    con.execute(f"""
        CREATE TABLE matches AS
        SELECT * FROM read_csv('{match_csv}', header=true, types={{
            'match_id': 'VARCHAR', 'date': 'DATE', 'season': 'VARCHAR',
            'match_number': 'BIGINT', 'stage': 'VARCHAR', 'venue': 'VARCHAR',
            'city': 'VARCHAR', 'team1': 'VARCHAR', 'team2': 'VARCHAR',
            'winner': 'VARCHAR', 'result': 'VARCHAR', 'method': 'VARCHAR',
            'toss_winner': 'VARCHAR', 'toss_decision': 'VARCHAR',
            'balls_per_over': 'BIGINT'}})
    """)
    con.execute(f"""
        CREATE TABLE deliveries AS
        SELECT * FROM read_csv('{delivery_csv}', header=true, types={{
            'match_id': 'VARCHAR', 'date': 'DATE', 'season': 'VARCHAR',
            'innings': 'BIGINT', 'batting_team': 'VARCHAR', 'bowling_team': 'VARCHAR',
            'over': 'BIGINT', 'ball_in_over': 'BIGINT', 'batter': 'VARCHAR',
            'bowler': 'VARCHAR', 'runs_batter': 'BIGINT', 'runs_extras': 'BIGINT',
            'runs_total': 'BIGINT', 'is_legal': 'BOOLEAN', 'is_wide': 'BOOLEAN',
            'is_noball': 'BOOLEAN', 'wicket': 'BIGINT', 'wicket_kind': 'VARCHAR',
            'player_out': 'VARCHAR', 'super_over': 'BOOLEAN'}})
    """)
    n_matches = con.execute("SELECT count(*) FROM matches").fetchone()[0]
    n_balls = con.execute("SELECT count(*) FROM deliveries").fetchone()[0]
    con.close()
    print(f"built {DB}: {n_matches} matches, {n_balls} deliveries")


if __name__ == "__main__":
    main()
