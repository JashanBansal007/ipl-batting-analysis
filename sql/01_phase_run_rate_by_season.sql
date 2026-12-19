-- Scoring rate by innings phase, per season. One row per season.
-- Phase convention: powerplay = overs 1-6, middle = 7-15, death = 16-20.
WITH balls AS (
    SELECT
        season,
        match_id,
        CASE WHEN over <= 6 THEN 'powerplay'
             WHEN over <= 15 THEN 'middle'
             ELSE 'death' END AS phase,
        runs_total,
        is_legal
    FROM deliveries
    WHERE NOT super_over
)
SELECT
    season,
    count(DISTINCT match_id) AS matches,
    round(sum(CASE WHEN phase = 'powerplay' THEN runs_total END)
          / (sum(CASE WHEN phase = 'powerplay' AND is_legal THEN 1 ELSE 0 END) / 6.0), 2) AS powerplay_rpo,
    round(sum(CASE WHEN phase = 'middle' THEN runs_total END)
          / (sum(CASE WHEN phase = 'middle' AND is_legal THEN 1 ELSE 0 END) / 6.0), 2) AS middle_rpo,
    round(sum(CASE WHEN phase = 'death' THEN runs_total END)
          / (sum(CASE WHEN phase = 'death' AND is_legal THEN 1 ELSE 0 END) / 6.0), 2) AS death_rpo
FROM balls
GROUP BY season
ORDER BY season;
