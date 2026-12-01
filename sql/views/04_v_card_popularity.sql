-- How widely each card is played, per month and board (main / side).
CREATE OR REPLACE VIEW `${project}.${dataset}.v_card_popularity` AS
WITH monthly_decks AS (
  SELECT DATE_TRUNC(event_date, MONTH) AS event_month, COUNT(*) AS total_decks
  FROM `${project}.${dataset}.decks`
  GROUP BY event_month
)
SELECT
  DATE_TRUNC(dc.event_date, MONTH) AS event_month,
  dc.board,
  dc.card_name,
  c.type_line,
  c.mana_cost,
  COUNT(DISTINCT dc.deck_id) AS decks_playing,
  ROUND(COUNT(DISTINCT dc.deck_id) / ANY_VALUE(m.total_decks), 4) AS pct_of_decks,
  ROUND(AVG(dc.qty), 2) AS avg_copies,
  SUM(dc.qty) AS total_copies
FROM `${project}.${dataset}.deck_cards` AS dc
JOIN monthly_decks AS m ON m.event_month = DATE_TRUNC(dc.event_date, MONTH)
LEFT JOIN `${project}.${dataset}.cards` AS c USING (card_name)
GROUP BY event_month, dc.board, dc.card_name, c.type_line, c.mana_cost;
