-- Team death-over scoring rate, 2021-2025, against the league average.
WITH team AS (
    SELECT
        batting_team,
        sum(runs_total) AS runs,
        sum(CASE WHEN is_legal THEN 1 ELSE 0 END) / 6.0 AS overs
    FROM deliveries
    WHERE NOT super_over AND over >= 16 AND season >= '2021'
    GROUP BY 1
)
SELECT
    batting_team,
    round(runs / overs, 2) AS death_rpo,
    round(overs) AS death_overs_bowled
FROM team
WHERE overs >= 100
ORDER BY death_rpo DESC;
