-- Win rate of the side batting first, by how many runs it scored in the powerplay.
-- Excludes matches without a winner and Duckworth-Lewis decisions (adjusted targets
-- make the first-innings score a poor benchmark) and innings with a shortened powerplay.
WITH decided AS (
    SELECT match_id, winner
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
)
SELECT
    CASE WHEN f.pp_runs < 45 THEN '1. under 45'
         WHEN f.pp_runs < 50 THEN '2. 45-49'
         WHEN f.pp_runs < 55 THEN '3. 50-54'
         WHEN f.pp_runs < 60 THEN '4. 55-59'
         ELSE '5. 60 or more' END AS powerplay_score,
    count(*) AS matches,
    round(100.0 * avg(CASE WHEN f.batting_team = dec.winner THEN 1 ELSE 0 END), 1) AS win_pct
FROM first_innings f
JOIN decided dec USING (match_id)
WHERE f.pp_overs >= 5.5
GROUP BY 1
ORDER BY 1;
