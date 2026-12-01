-- The typical list for each archetype over the last 90 days of data:
-- how often each card appears in that archetype and at how many copies.
CREATE OR REPLACE VIEW `${project}.${dataset}.v_archetype_cards` AS
WITH recent AS (
  SELECT d.deck_id, d.archetype
  FROM `${project}.${dataset}.decks` AS d
  WHERE d.event_date >= DATE_SUB((SELECT MAX(event_date) FROM `${project}.${dataset}.decks`), INTERVAL 90 DAY)
),
arch_size AS (SELECT archetype, COUNT(*) AS archetype_decks FROM recent GROUP BY archetype)
SELECT
  r.archetype,
  dc.board,
  dc.card_name,
  COUNT(*) AS decks_playing,
  ANY_VALUE(a.archetype_decks) AS archetype_decks,
  ROUND(COUNT(*) / ANY_VALUE(a.archetype_decks), 4) AS inclusion_rate,
  ROUND(AVG(dc.qty), 2) AS avg_copies
FROM recent AS r
JOIN `${project}.${dataset}.deck_cards` AS dc USING (deck_id)
JOIN arch_size AS a USING (archetype)
GROUP BY r.archetype, dc.board, dc.card_name;
