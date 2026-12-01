-- Meta share and Challenge win rate by archetype over the last 30 days of results.
-- Win rate only counts Challenges where every deck was published (complete_field).
SELECT
  archetype,
  COUNT(*) AS decks,
  ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 3) AS meta_share,
  ROUND(SAFE_DIVIDE(SUM(IF(event_type = 'challenge' AND complete_field, wins, 0)),
                    SUM(IF(event_type = 'challenge' AND complete_field, wins + losses, 0))), 3) AS challenge_win_rate,
  COUNTIF(made_top8) AS top8s
FROM `mtgtesting.pauper_meta.v_decks`
WHERE event_date >= DATE_SUB((SELECT MAX(event_date) FROM `mtgtesting.pauper_meta.v_decks`), INTERVAL 30 DAY)
GROUP BY archetype
ORDER BY decks DESC;
