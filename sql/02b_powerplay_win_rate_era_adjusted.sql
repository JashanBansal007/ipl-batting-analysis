-- Same question as 02, but measured against the season average powerplay score
-- instead of an absolute number, so the 2010 and the 2026 powerplay are compared
-- on equal terms.
WITH decided AS (
    SELECT match_id, season, winner
    FROM matches
    WHERE winner IS NOT NULL AND (method IS NULL OR method <> 'D/L')
),
first_innings AS (
    SELECT
        d.match_id,
        d.batting_team,
        sum(d.runs_total) AS pp_runs,
        sum(CASE WHEN d.is_legal THEN 1 ELSE 0 END) / 6.0 AS pp_overs
    FROM deliveries d
    WHERE d.innings = 1 AND NOT d.super_over AND d.over <= 6
    GROUP BY 1, 2
),
season_avg AS (
    SELECT dec.season, avg(f.pp_runs) AS season_pp_avg
    FROM first_innings f
    JOIN decided dec USING (match_id)
    WHERE f.pp_overs >= 5.5
    GROUP BY 1
),
scored AS (
    SELECT
        f.pp_runs - s.season_pp_avg AS pp_vs_season,
        CASE WHEN f.batting_team = dec.winner THEN 1 ELSE 0 END AS won
    FROM first_innings f
    JOIN decided dec USING (match_id)
    JOIN season_avg s ON s.season = dec.season
    WHERE f.pp_overs >= 5.5
)
SELECT
    CASE WHEN pp_vs_season < -15 THEN '1. 15+ below season avg'
         WHEN pp_vs_season < -5 THEN '2. 5-15 below'
         WHEN pp_vs_season < 5 THEN '3. within 5 of avg'
         WHEN pp_vs_season < 15 THEN '4. 5-15 above'
         ELSE '5. 15+ above' END AS powerplay_vs_season,
    count(*) AS matches,
    round(100.0 * avg(won), 1) AS win_pct
FROM scored
GROUP BY 1
ORDER BY 1;
