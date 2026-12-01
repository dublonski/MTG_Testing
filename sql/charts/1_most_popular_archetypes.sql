-- Chart 1: Most popular archetypes (meta share, % of all published decks)
-- Window: the 90 days up to the most recent event loaded. Chart type: Bar.
WITH recent AS (
  SELECT archetype
  FROM `mtgtesting.pauper_meta.decks`
  WHERE event_date > DATE_SUB((SELECT MAX(event_date) FROM `mtgtesting.pauper_meta.decks`), INTERVAL 90 DAY)
)
SELECT
  archetype,
  COUNT(*) AS decks,
  ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS meta_share_pct
FROM recent
GROUP BY archetype
ORDER BY decks DESC
LIMIT 15;
