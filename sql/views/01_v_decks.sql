-- One row per deck, with event details attached. The easiest starting point for ad-hoc queries.
CREATE OR REPLACE VIEW `${project}.${dataset}.v_decks` AS
SELECT
  d.*,
  DATE_TRUNC(d.event_date, MONTH) AS event_month,
  e.event_name,
  e.player_count,
  e.complete_field,
  e.url AS event_url,
  d.final_rank <= 8 AS made_top8,
  SAFE_DIVIDE(d.wins, d.wins + d.losses) AS match_win_rate
FROM `${project}.${dataset}.decks` AS d
JOIN `${project}.${dataset}.events` AS e USING (event_id);
