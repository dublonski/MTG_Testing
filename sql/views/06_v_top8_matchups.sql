-- Head-to-head results from Challenge top-8 brackets (the only published individual matches).
CREATE OR REPLACE VIEW `${project}.${dataset}.v_top8_matchups` AS
SELECT
  m.event_id,
  m.event_date,
  CASE m.bracket_round WHEN 1 THEN 'Quarterfinal' WHEN 2 THEN 'Semifinal' WHEN 3 THEN 'Final' END AS stage,
  m.player,
  me.archetype,
  m.opponent,
  opp.archetype AS opponent_archetype,
  m.game_wins,
  m.game_losses,
  m.won_match
FROM `${project}.${dataset}.matches` AS m
LEFT JOIN `${project}.${dataset}.decks` AS me
  ON me.event_id = m.event_id AND me.login_id = m.login_id
LEFT JOIN `${project}.${dataset}.decks` AS opp
  ON opp.event_id = m.event_id AND opp.login_id = m.opponent_login_id;
