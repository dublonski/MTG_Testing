-- How each archetype performs in Challenges.
-- Win rates use only events where every deck was published (complete_field); larger
-- Challenges publish just the top 32, which would inflate win rates. Top-8 counts use all Challenges.
CREATE OR REPLACE VIEW `${project}.${dataset}.v_archetype_performance` AS
SELECT
  DATE_TRUNC(d.event_date, MONTH) AS event_month,
  d.archetype,
  COUNT(*) AS decks,
  COUNTIF(e.complete_field) AS decks_in_complete_events,
  SUM(IF(e.complete_field, d.wins, 0)) AS match_wins,
  SUM(IF(e.complete_field, d.losses, 0)) AS match_losses,
  ROUND(SAFE_DIVIDE(SUM(IF(e.complete_field, d.wins, 0)),
                    SUM(IF(e.complete_field, d.wins + d.losses, 0))), 4) AS match_win_rate,
  COUNTIF(d.final_rank <= 8) AS top8s,
  COUNTIF(d.final_rank = 1) AS event_wins
FROM `${project}.${dataset}.decks` AS d
JOIN `${project}.${dataset}.events` AS e USING (event_id)
WHERE d.event_type = 'challenge'
GROUP BY event_month, d.archetype;
