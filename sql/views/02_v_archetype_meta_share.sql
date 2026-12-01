-- Share of the meta by archetype, per month and event type.
-- Leagues only publish 5-0 decks, so filter to event_type = 'challenge' for a whole-field view.
CREATE OR REPLACE VIEW `${project}.${dataset}.v_archetype_meta_share` AS
WITH counts AS (
  SELECT DATE_TRUNC(event_date, MONTH) AS event_month, event_type, archetype, COUNT(*) AS decks
  FROM `${project}.${dataset}.decks`
  GROUP BY event_month, event_type, archetype
)
SELECT
  event_month,
  event_type,
  archetype,
  decks,
  ROUND(decks / SUM(decks) OVER (PARTITION BY event_month, event_type), 4) AS meta_share
FROM counts;
