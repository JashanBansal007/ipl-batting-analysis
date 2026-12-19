-- Phase scoring rates by era, pooled across seasons.
WITH balls AS (
    SELECT
        CASE WHEN season < '2015' THEN '2008-2014'
             WHEN season < '2020' THEN '2015-2019'
             ELSE '2020-2026' END AS era,
        CASE WHEN over <= 6 THEN 'powerplay'
             WHEN over <= 15 THEN 'middle'
             ELSE 'death' END AS phase,
        runs_total,
        is_legal
    FROM deliveries
    WHERE NOT super_over
)
SELECT
    era,
    phase,
    count(*) AS balls,
    round(sum(runs_total) / (sum(CASE WHEN is_legal THEN 1 ELSE 0 END) / 6.0), 2) AS runs_per_over
FROM balls
GROUP BY 1, 2
ORDER BY 1, 2;
