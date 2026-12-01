-- Chart 3: Challenge top-8 appearances by archetype (which decks are converting to top 8s)
-- Uses every Challenge, since top 8s are always published.
-- Window: the 90 days up to the most recent event loaded. Chart type: Bar.
SELECT
  archetype,
  COUNTIF(final_rank <= 8) AS top8s,
  COUNTIF(final_rank = 1) AS event_wins,
  COUNT(*) AS challenge_decks
FROM `mtgtesting.pauper_meta.decks`
WHERE event_type = 'challenge'
  AND event_date > DATE_SUB((SELECT MAX(event_date) FROM `mtgtesting.pauper_meta.decks`), INTERVAL 90 DAY)
GROUP BY archetype
HAVING top8s > 0
ORDER BY top8s DESC
LIMIT 15;
