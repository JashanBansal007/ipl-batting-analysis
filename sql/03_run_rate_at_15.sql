-- Win rate of the side batting first, by its run rate after 15 overs (quartiles).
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
        sum(CASE WHEN d.over <= 15 AND d.is_legal THEN 1 ELSE 0 END) AS balls_at_15
    FROM deliveries d
    WHERE d.innings = 1 AND NOT d.super_over
    GROUP BY 1, 2
),
scored AS (
    SELECT
        f.*,
        f.runs_at_15 / (f.balls_at_15 / 6.0) AS rr_15,
        ntile(4) OVER (ORDER BY f.runs_at_15 / (f.balls_at_15 / 6.0)) AS rr_quartile,
        CASE WHEN f.batting_team = dec.winner THEN 1 ELSE 0 END AS won
    FROM first_innings f
    JOIN decided dec USING (match_id)
    WHERE f.balls_at_15 >= 84
)
SELECT
    rr_quartile,
    count(*) AS matches,
    round(min(rr_15), 2) AS min_rr,
    round(max(rr_15), 2) AS max_rr,
    round(100.0 * avg(won), 1) AS win_pct
FROM scored
GROUP BY 1
ORDER BY 1;
