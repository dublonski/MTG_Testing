-- Chart 2: Archetype match win rate in Challenges
-- Only Challenges where every deck was published (complete_field), so the bottom of the
-- field is included and wins/losses balance. Archetypes need 40+ matches to appear.
-- Window: the 90 days up to the most recent event loaded. Chart type: Bar.
SELECT
  d.archetype,
  SUM(d.wins) AS match_wins,
  SUM(d.losses) AS match_losses,
  ROUND(100 * SUM(d.wins) / SUM(d.wins + d.losses), 1) AS win_rate_pct
FROM `mtgtesting.pauper_meta.decks` AS d
JOIN `mtgtesting.pauper_meta.events` AS e USING (event_id)
WHERE e.event_type = 'challenge'
  AND e.complete_field
  AND d.event_date > DATE_SUB((SELECT MAX(event_date) FROM `mtgtesting.pauper_meta.decks`), INTERVAL 90 DAY)
GROUP BY d.archetype
HAVING SUM(d.wins + d.losses) >= 40
ORDER BY win_rate_pct DESC;
