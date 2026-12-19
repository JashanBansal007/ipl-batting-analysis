-- Batter strike rate by phase since 2018, with a 300-ball floor per phase.
WITH balls AS (
    SELECT
        batter,
        CASE WHEN over <= 6 THEN 'powerplay'
             WHEN over <= 15 THEN 'middle'
             ELSE 'death' END AS phase,
        sum(runs_batter) AS runs,
        sum(CASE WHEN is_legal THEN 1 ELSE 0 END) AS balls_faced,
        count(DISTINCT match_id) AS matches
    FROM deliveries
    WHERE NOT super_over AND season >= '2018'
    GROUP BY 1, 2
)
SELECT
    phase,
    batter,
    matches,
    balls_faced,
    runs,
    round(100.0 * runs / NULLIF(balls_faced, 0), 1) AS strike_rate
FROM balls
WHERE balls_faced >= 300
ORDER BY phase, strike_rate DESC;
