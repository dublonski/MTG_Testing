-- The "stock" list for an archetype: cards in at least half of recent lists.
SELECT board, card_name, inclusion_rate, avg_copies, decks_playing, archetype_decks
FROM `mtgtesting.pauper_meta.v_archetype_cards`
WHERE archetype = 'Terror' AND inclusion_rate >= 0.5
ORDER BY board, inclusion_rate DESC, avg_copies DESC;
