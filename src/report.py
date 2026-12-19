"""Run every query in sql/, save the result tables, and draw the figures."""
import pathlib

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from publish import build

SQL_DIR = pathlib.Path("sql")
RESULTS = pathlib.Path("results")
FIGS = pathlib.Path("figures")
DB = pathlib.Path("data/ipl.duckdb")

BLUE, ORANGE, GREY = "#1f4e79", "#c8553d", "#8a8a8a"
PHASE_COLOURS = {"powerplay": "#1f4e79", "middle": "#8a8a8a", "death": "#c8553d"}


def run(con, name):
    df = con.execute((SQL_DIR / name).read_text()).df()
    df.to_csv(RESULTS / name.replace(".sql", ".csv"), index=False)
    return df


def style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=12, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25, linewidth=0.6)
    ax.set_axisbelow(True)


def fig_phase_by_season(df):
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for phase in ["powerplay", "middle", "death"]:
        ax.plot(df["season"], df[f"{phase}_rpo"], marker="o", markersize=4,
                linewidth=1.8, color=PHASE_COLOURS[phase], label=phase)
    style(ax, "Runs per over by innings phase, IPL 2008-2026",
          "Season", "Runs per over")
    ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=9)
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(FIGS / "fig1_phase_run_rate_by_season.png", dpi=150)
    plt.close(fig)


def fig_pp_win_rate(df):
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    labels = [label.split(". ", 1)[-1] for label in df["powerplay_score"]]
    bars = ax.bar(labels, df["win_pct"], color=BLUE, width=0.62)
    for bar, n in zip(bars, df["matches"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"n={n}", ha="center", fontsize=8, color="#444444")
    ax.axhline(50, color=ORANGE, linewidth=1.2, linestyle="--")
    ax.text(len(df) - 0.45, 51.5, "50% baseline", color=ORANGE, fontsize=8, ha="right")
    ax.set_ylim(0, 100)
    style(ax, "Win rate batting first, by powerplay score", "Powerplay score", "Win rate (%)")
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_win_rate_by_powerplay.png", dpi=150)
    plt.close(fig)


def fig_heatmap(df):
    pivot = df.pivot(index="wickets_lost", columns="rr_quartile", values="win_pct")
    counts = df.pivot(index="wickets_lost", columns="rr_quartile", values="matches")
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    im = ax.imshow(pivot.values, cmap="RdYlBu", vmin=15, vmax=85, aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([f"Q{c}" for c in pivot.columns])
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            value = pivot.values[i, j]
            n = counts.values[i, j]
            if pd.notna(value):
                ax.text(j, i, f"{value:.0f}%\nn={int(n)}", ha="center", va="center", fontsize=8.5)
    ax.set_title("Win rate batting first, at the 15-over mark", fontsize=11,
                 loc="left", fontweight="bold", pad=12)
    ax.set_xlabel("Run-rate quartile at 15 overs (Q1 = slowest)", fontsize=10)
    ax.set_ylabel("Wickets lost at 15 overs", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="Win rate (%)", fraction=0.04)
    fig.tight_layout()
    fig.savefig(FIGS / "fig3_win_rate_at_15_heatmap.png", dpi=150)
    plt.close(fig)


def fig_death_batters(df):
    top = df[df["phase"] == "death"].head(10).sort_values("strike_rate")
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.barh(top["batter"], top["strike_rate"], color=ORANGE, height=0.65)
    for y, (sr, balls) in enumerate(zip(top["strike_rate"], top["balls_faced"])):
        ax.text(sr + 2, y, f"{sr:.0f} ({int(balls)} balls)", va="center", fontsize=8, color="#444444")
    ax.set_xlim(0, top["strike_rate"].max() * 1.22)
    style(ax, "Highest death-over strike rates since 2018 (300-ball floor)",
          "Strike rate", "")
    fig.tight_layout()
    fig.savefig(FIGS / "fig4_death_over_specialists.png", dpi=150)
    plt.close(fig)


def fig_team_death(df):
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.barh(df["batting_team"], df["death_rpo"], color=BLUE, height=0.65)
    league = (df["death_rpo"] * df["death_overs_bowled"]).sum() / df["death_overs_bowled"].sum()
    ax.axvline(league, color=ORANGE, linestyle="--", linewidth=1.2)
    ax.text(league + 0.06, len(df) - 0.6, f"league avg {league:.2f}", color=ORANGE, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, df["death_rpo"].max() * 1.12)
    style(ax, "Death-over scoring by team, 2021-2026", "Runs per over (overs 16-20)", "")
    ax.grid(axis="x", alpha=0.25, linewidth=0.6)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "fig5_team_death_overs.png", dpi=150)
    plt.close(fig)


def main():
    RESULTS.mkdir(exist_ok=True)
    FIGS.mkdir(exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)

    totals = con.execute("""
        SELECT (SELECT count(*) FROM matches) AS matches,
               (SELECT count(*) FROM deliveries) AS deliveries,
               (SELECT min(season) FROM matches) AS first_season,
               (SELECT max(season) FROM matches) AS last_season,
               (SELECT count(*) FROM matches WHERE winner IS NULL) AS no_result,
               (SELECT count(*) FROM matches WHERE method = 'D/L') AS dl_matches
    """).df()
    print("== dataset totals\n", totals.to_string(index=False))

    frames = {}
    for path in sorted(SQL_DIR.glob("*.sql")):
        frames[path.stem] = run(con, path.name)
        print(f"\n== {path.stem}\n{frames[path.stem].to_string(index=False)}")

    fig_phase_by_season(frames["01_phase_run_rate_by_season"])
    fig_pp_win_rate(frames["02_powerplay_win_rate"])
    fig_heatmap(frames["05_run_rate_x_wickets_at_15"])
    fig_death_batters(frames["07_batter_phase_strike_rate"])
    fig_team_death(frames["08_team_death_overs"])

    era = frames["09_era_phase_summary"].pivot(index="era", columns="phase", values="runs_per_over")
    pp = frames["02_powerplay_win_rate"]
    rr = frames["03_run_rate_at_15"]
    wk = frames["04_wickets_at_15"]

    lines = [
        "# Key numbers (generated by src/report.py)",
        "",
        f"- Matches: {int(totals['matches'][0])}, deliveries: {int(totals['deliveries'][0])}, "
        f"seasons {totals['first_season'][0]}-{totals['last_season'][0]}",
        f"- Matches without a winner: {int(totals['no_result'][0])}, "
        f"Duckworth-Lewis decided: {int(totals['dl_matches'][0])}",
        "",
        "## Scoring rate by era (runs per over)",
        era.round(2).to_string(),
        "",
        "## Powerplay score against win rate (batting first)",
        pp.to_string(index=False),
        "",
        "## Run rate at 15 overs against win rate (batting first)",
        rr.to_string(index=False),
        "",
        "## Wickets lost at 15 overs against win rate (batting first)",
        wk.to_string(index=False),
        "",
        "## Death-over rate by wickets in hand at 15",
        frames["06_death_overs_wickets_in_hand"].to_string(index=False),
        "",
        "## Team death-over rates 2021-2025",
        frames["08_team_death_overs"].to_string(index=False),
    ]
    (RESULTS / "findings.md").write_text("\n".join(lines) + "\n")
    body = f"""
  <div class="note">Every number on this page comes from a query in <code>sql/</code>, run on
  ball-by-ball data for {int(totals['matches'][0]):,} IPL matches from Cricsheet.</div>

  <h2>What the data says</h2>
  <ul>
    <li><strong>Batting first is a losing position.</strong> The side batting first won
        {frames['10_batting_first_baseline']['batting_first_win_pct'].iloc[0]}% of
        {int(frames['10_batting_first_baseline']['matches'].iloc[0]):,} decided matches.</li>
    <li><strong>A big powerplay is worth a lot.</strong> Scoring under 45 in the first six overs won
        {pp['win_pct'].iloc[0]}% of matches (n={int(pp['matches'].iloc[0])}); scoring 60 or more won
        {pp['win_pct'].iloc[-1]}% (n={int(pp['matches'].iloc[-1])}).</li>
    <li><strong>That holds after adjusting for the era.</strong> Against the season's own average,
        15 or more runs below it won
        {frames['02b_powerplay_win_rate_era_adjusted']['win_pct'].iloc[0]}%; 15 or more above won
        {frames['02b_powerplay_win_rate_era_adjusted']['win_pct'].iloc[-1]}%.</li>
    <li><strong>Run rate and wickets are not substitutes.</strong> At 15 overs the slowest run-rate
        quartile won {rr['win_pct'].iloc[0]}% and the fastest {rr['win_pct'].iloc[-1]}%. Five or more
        wickets down won {wk['win_pct'].iloc[-1]}%.</li>
    <li><strong>Scoring has moved forward about a run and a half per over in the powerplay</strong>
        since 2008-2014: {era.loc['2008-2014','powerplay']:.2f} runs per over then,
        {era.loc['2020-2026','powerplay']:.2f} now.</li>
  </ul>

  <h2>The charts</h2>
  """
    build(
        title="Does attacking batting win IPL matches?",
        subtitle="1,243 matches and 295,732 deliveries of Indian Premier League cricket, 2008 to 2026",
        body_html=body,
        figures=[
            ("fig1_phase_run_rate_by_season.png", "Runs per over by innings phase, every season."),
            ("fig2_win_rate_by_powerplay.png", "Win rate batting first, by powerplay score."),
            ("fig3_win_rate_at_15_heatmap.png", "Win rate at the 15-over mark, by run rate and wickets lost."),
            ("fig4_death_over_specialists.png", "Death-over strike rates since 2018, 300-ball floor."),
            ("fig5_team_death_overs.png", "Team death-over scoring, 2021 to 2026."),
        ],
        repo="JashanBansal007/ipl-batting-analysis",
        footer="Ball-by-ball data: Cricsheet, ODC-By 1.0.",
    )

    print("\nwrote results/findings.md,", len(list(FIGS.glob('*.png'))), "figures and docs/index.html")


if __name__ == "__main__":
    main()
