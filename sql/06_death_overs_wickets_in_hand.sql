-- Death-over scoring rate by wickets lost at the 15-over mark (first innings only).
WITH first_innings AS (
    SELECT
        d.match_id,
        sum(CASE WHEN d.over <= 15 THEN d.wicket ELSE 0 END) AS wickets_at_15,
        sum(CASE WHEN d.over > 15 THEN d.runs_total ELSE 0 END) AS death_runs,
        sum(CASE WHEN d.over > 15 AND d.is_legal THEN 1 ELSE 0 END) / 6.0 AS death_overs
    FROM deliveries d
    WHERE d.innings = 1 AND NOT d.super_over
    GROUP BY 1
)
SELECT
    CASE WHEN wickets_at_15 <= 1 THEN '1. 0-1 wickets'
         WHEN wickets_at_15 = 2 THEN '2. 2 wickets'
         WHEN wickets_at_15 = 3 THEN '3. 3 wickets'
         WHEN wickets_at_15 = 4 THEN '4. 4 wickets'
         ELSE '5. 5 or more' END AS wickets_lost,
    count(*) AS matches,
    round(avg(death_runs / death_overs), 2) AS death_rpo
FROM first_innings
WHERE death_overs >= 4
GROUP BY 1
ORDER BY 1;
