-- How a single card's play rate has changed month to month. Change the card name to explore.
SELECT event_month, board, decks_playing, pct_of_decks, avg_copies
FROM `mtgtesting.pauper_meta.v_card_popularity`
WHERE card_name = 'Lightning Bolt'
ORDER BY event_month, board;
