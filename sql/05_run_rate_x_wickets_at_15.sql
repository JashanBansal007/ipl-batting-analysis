-- The two 15-over signals together: win rate by run-rate quartile and wickets lost.
WITH decided AS (
    SELECT match_id, winner
    FROM matches
    WHERE winner IS NOT NULL AND (method IS NULL OR method <> 'D/L')
),
first_innings AS (
    SELECT
        d.match_id,
        d.batting_team,
        sum(CASE WHEN d.over <= 15 THEN d.runs_total ELSE 0 END) AS runs_at_15,
        sum(CASE WHEN d.over <= 15 AND d.is_legal THEN 1 ELSE 0 END) AS balls_at_15,
        sum(CASE WHEN d.over <= 15 THEN d.wicket ELSE 0 END) AS wickets_at_15
    FROM deliveries d
    WHERE d.innings = 1 AND NOT d.super_over
    GROUP BY 1, 2
),
scored AS (
    SELECT
        f.*,
        ntile(4) OVER (ORDER BY f.runs_at_15 / (f.balls_at_15 / 6.0)) AS rr_quartile,
        CASE WHEN f.batting_team = dec.winner THEN 1 ELSE 0 END AS won
    FROM first_innings f
    JOIN decided dec USING (match_id)
    WHERE f.balls_at_15 >= 84
)
SELECT
    rr_quartile,
    CASE WHEN wickets_at_15 <= 2 THEN '0-2' ELSE '3 or more' END AS wickets_lost,
    count(*) AS matches,
    round(100.0 * avg(won), 1) AS win_pct
FROM scored
GROUP BY 1, 2
ORDER BY 1, 2;
