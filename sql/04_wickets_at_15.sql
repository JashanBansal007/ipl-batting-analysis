-- Win rate of the side batting first, by wickets lost after 15 overs.
WITH decided AS (
    SELECT match_id, winner
    FROM matches
    WHERE winner IS NOT NULL AND (method IS NULL OR method <> 'D/L')
),
first_innings AS (
    SELECT
        d.match_id,
        d.batting_team,
        sum(CASE WHEN d.over <= 15 THEN d.wicket ELSE 0 END) AS wickets_at_15,
        sum(CASE WHEN d.over <= 15 AND d.is_legal THEN 1 ELSE 0 END) AS balls_at_15
    FROM deliveries d
    WHERE d.innings = 1 AND NOT d.super_over
    GROUP BY 1, 2
)
SELECT
    CASE WHEN f.wickets_at_15 <= 1 THEN '1. 0-1 wickets'
         WHEN f.wickets_at_15 = 2 THEN '2. 2 wickets'
         WHEN f.wickets_at_15 = 3 THEN '3. 3 wickets'
         WHEN f.wickets_at_15 = 4 THEN '4. 4 wickets'
         ELSE '5. 5 or more' END AS wickets_lost,
    count(*) AS matches,
    round(100.0 * avg(CASE WHEN f.batting_team = dec.winner THEN 1 ELSE 0 END), 1) AS win_pct
FROM first_innings f
JOIN decided dec USING (match_id)
WHERE f.balls_at_15 >= 84
GROUP BY 1
ORDER BY 1;
