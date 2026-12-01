-- Archetype vs archetype record in Challenge top-8 matches (small samples, read with care).
SELECT archetype, opponent_archetype,
       COUNTIF(won_match) AS wins, COUNTIF(NOT won_match) AS losses,
       ROUND(AVG(IF(won_match, 1, 0)), 3) AS win_rate
FROM `mtgtesting.pauper_meta.v_top8_matchups`
WHERE archetype IS NOT NULL AND opponent_archetype IS NOT NULL AND archetype != opponent_archetype
GROUP BY archetype, opponent_archetype
HAVING wins + losses >= 5
ORDER BY archetype, win_rate DESC;
