-- Baseline: how often does the side batting first win a decided IPL match?
WITH decided AS (
    SELECT match_id, winner
    FROM matches
    WHERE winner IS NOT NULL AND (method IS NULL OR method <> 'D/L')
),
first_innings AS (
    SELECT DISTINCT match_id, batting_team
    FROM deliveries
    WHERE innings = 1 AND NOT super_over
)
SELECT
    count(*) AS matches,
    round(100.0 * avg(CASE WHEN f.batting_team = d.winner THEN 1 ELSE 0 END), 1) AS batting_first_win_pct
FROM first_innings f
JOIN decided d USING (match_id);
