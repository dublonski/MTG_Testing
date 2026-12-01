-- Monthly Challenge meta share for the archetypes that are currently most popular.
WITH top AS (
  SELECT archetype FROM `mtgtesting.pauper_meta.v_archetype_meta_share`
  WHERE event_type = 'challenge'
    AND event_month = (SELECT MAX(event_month) FROM `mtgtesting.pauper_meta.v_archetype_meta_share`)
  ORDER BY decks DESC LIMIT 8
)
SELECT event_month, archetype, decks, meta_share
FROM `mtgtesting.pauper_meta.v_archetype_meta_share`
JOIN top USING (archetype)
WHERE event_type = 'challenge'
ORDER BY event_month, meta_share DESC;
