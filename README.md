# Does attacking batting win IPL matches?

An analysis of every ball bowled in the Indian Premier League, 2008 to 2026: 1,243 matches and 295,732 deliveries. The question is whether scoring faster actually wins games, which phase of an innings carries the most signal, and how much of a team's fate is decided by the 15-over mark.

Short answer: yes, and the powerplay matters more than the death overs. Scoring 60 or more in the first six overs has won 63% of matches for the side batting first. Losing three or more wickets by the 15th over has won 27%.

![Runs per over by phase](figures/fig1_phase_run_rate_by_season.png)

## What the data says

1. **IPL scoring has moved forward by about a run and a half per over in the powerplay.** Powerplay scoring averaged 7.36 runs per over from 2008 to 2014, 8.07 from 2015 to 2019, and 8.79 from 2020 to 2026. The jump is recent and steep: 7.82 in 2022, 10.10 in 2026. Death-over scoring rose more slowly over the same period, 9.54 to 10.53, and actually fell in 2021 and 2025.

2. **Batting first is a losing position.** Across 1,195 decided matches, the side batting first won 45.6%. The chasing side won 54.4%.

3. **A big powerplay is worth a lot.** The side batting first that scored under 45 in the powerplay won 36.3% of its matches (n=493). At 60 or more it won 63.4% (n=191). The gradient is monotone across five bands.

4. **That is not just a modern-scoring artefact.** Measured against the season's own average powerplay score, a side 15 or more runs below its season average won 22.7% (n=119), and a side 15 or more above won 69.6% (n=112). Same story after the adjustment.

5. **Run rate and wickets are not substitutes.** At the 15-over mark, the slowest run-rate quartile won 24.5% and the fastest won 69.7%. Wickets lost matter just as much: 0 to 1 wickets down won 64.4%, five or more down won 26.6%. Put the two together and the effects stack: within every run-rate quartile, keeping wickets in hand adds between 6 and 16 percentage points. A slow 15 overs is not rescued by wickets in hand (24% with 3 or more wickets lost), and a fast one is not wasted by them (67% with 3 or more lost).

![Win rate by powerplay score](figures/fig2_win_rate_by_powerplay.png)

![Win rate at the 15-over mark](figures/fig3_win_rate_at_15_heatmap.png)

6. **Death-over hitting is concentrated in a handful of players.** Since 2018, with a 300-ball floor, Rishabh Pant (206.3), Andre Russell (202.3) and Sanju Samson (201.9) strike fastest in overs 16 to 20. The full table is in `results/07_batter_phase_strike_rate.csv`.

![Death-over specialists](figures/fig4_death_over_specialists.png)

7. **Team death-over scoring is tightly bunched.** From 2021 to 2026 the spread from best to worst is about one run per over: Punjab Kings 11.04 down to Sunrisers Hyderabad 10.08, against a league average of 10.58. Any claim that one franchise has a death-over edge is a claim about a difference of a few balls per season.

![Team death-over scoring](figures/fig5_team_death_overs.png)

## The data

- **Source:** [Cricsheet](https://cricsheet.org/downloads/), the `ipl_json` archive, one JSON file per match with ball-by-ball detail: batter, bowler, runs, extras, wickets and the match result. Licensed ODC-By 1.0, so attribution is required and reuse is allowed.
- **Size:** 1,243 matches, 295,732 deliveries, 19 seasons (2008 to 2026).
- **Structure after loading:** two tables. `matches` has one row per match (date, season, teams, venue, winner, result, toss). `deliveries` has one row per ball (match, innings, over, batter, bowler, runs, legality, wicket).
- **Cleaning that the raw files needed:**
  - Cricsheet's `season` field mixes formats. The 2008 season is stored as `2007/08` and 2010 as `2009/10`, so reading the year out of that field mislabels both seasons. The season is derived from the match date instead.
  - Franchise names change over time. Royal Challengers Bangalore, Kings XI Punjab and Delhi Daredevils are mapped to their current names so each franchise is one identity. Defunct sides (Deccan Chargers, Pune Warriors, Kochi Tuskers, Gujarat Lions, Rising Pune Supergiants) are left as they were.
  - Super overs are excluded from every scoring query, since a one-over innings is not comparable to a 20-over one.
  - Only the first wicket on a delivery is recorded. Two-wicket balls are rare enough not to move any number here, but it is a simplification.
- **What the data cannot tell us:** it has no ball-tracking, no field placements and no pitch conditions. It also cannot separate a batter's skill from the situation he bats in.

## Method

The analysis is SQL over DuckDB. Python does two things only: it flattens the JSON into the two tables, and it draws the figures from the query results. Every number in this README comes from a query in `sql/`.

Phase convention: powerplay is overs 1 to 6, middle is 7 to 15, death is 16 to 20. This is the standard split and it matches how teams plan.

For the win-rate tables:

- The unit is the side batting first, so the score being measured is known before the result. A chase's run rate is a response to a target, which makes it circular as a predictor.
- Matches without a winner (25 of them) and Duckworth-Lewis decided matches (23) are excluded from win-rate queries, because an adjusted target makes the first-innings score a poor benchmark.
- Innings with a shortened powerplay or fewer than 14 overs at the 15-over mark are dropped from the relevant query, so partial innings do not skew the buckets.
- These are descriptive win rates, not causal estimates. A team that scores fast in the powerplay is usually also a better team. The era-adjusted table in `sql/02b_powerplay_win_rate_era_adjusted.sql` is there to show the effect survives one obvious confounder, not to prove causation.

## The queries

| File | What it answers |
| --- | --- |
| `sql/01_phase_run_rate_by_season.sql` | Runs per over in each phase, by season |
| `sql/02_powerplay_win_rate.sql` | Win rate batting first, by powerplay score band |
| `sql/02b_powerplay_win_rate_era_adjusted.sql` | The same, measured against the season average |
| `sql/03_run_rate_at_15.sql` | Win rate by run-rate quartile at 15 overs |
| `sql/04_wickets_at_15.sql` | Win rate by wickets lost at 15 overs |
| `sql/05_run_rate_x_wickets_at_15.sql` | The two signals together |
| `sql/06_death_overs_wickets_in_hand.sql` | Death-over scoring rate by wickets in hand at 15 |
| `sql/07_batter_phase_strike_rate.sql` | Batter strike rate by phase since 2018 |
| `sql/08_team_death_overs.sql` | Team death-over rates, 2021 to 2026 |
| `sql/09_era_phase_summary.sql` | Phase scoring rates by era |
| `sql/10_batting_first_baseline.sql` | How often batting first wins |

Each query writes its result to `results/` as a CSV, and `results/findings.md` collects the headline numbers from the run.

## What I would do next

- Replace the win-rate tables with a logistic model: first-innings score, wickets at 15, venue and season as predictors, with the run rate and wickets effects estimated jointly rather than one at a time.
- Add a venue dimension. Chinnaswamy and Wankhede are not the same game as Chepauk, and the powerplay gradient probably differs by ground.
- Test the 2023 rule changes (the impact player, and the two-bouncer allowance) against the powerplay jump, since the timing lines up.
- Add a bowler side: which bowlers hold up best in the death overs once sample size is accounted for.

## How to run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 run_all.py
```

`run_all.py` downloads the archive from Cricsheet (about 5 MB), builds `data/ipl.duckdb`, runs every query, writes the CSVs to `results/` and the figures to `figures/`. It needs internet access for the download only, and the whole run takes under a minute on a laptop. The raw and processed data are gitignored, so a fresh clone rebuilds them.

## Layout

```
data/            raw archive and the DuckDB file (gitignored)
sql/             one file per question, plain SQL
src/fetch.py     download the Cricsheet archive
src/build_db.py  flatten the JSON into matches and deliveries
src/report.py    run every query, save results, draw the figures
results/         query output as CSV, plus findings.md
figures/         the charts used in this README
run_all.py       the whole pipeline in order
```

## Attribution

Ball-by-ball data from [Cricsheet](https://cricsheet.org/), used under the ODC Attribution licence. Team and player names belong to their owners. The code in this repository is MIT licensed.
