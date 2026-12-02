This Repository is for Magic the Gathering pet projects

- `mtg_hand_probability.py`: simulate opening hands for a decklist.
- `pauper_meta/`: Pauper metagame dataset in BigQuery (below).

# Pauper meta in BigQuery

Pulls every Pauper Challenge and League result from the official
[MTGO decklists](https://www.mtgo.com/decklists) site, adds card details from the
[Scryfall API](https://scryfall.com/docs/api), labels each deck with an archetype,
and loads it all into BigQuery dataset **`mtgtesting.pauper_meta`**.

## Setup

Needs Python 3.10+ (standard library only) and the
[Google Cloud CLI](https://cloud.google.com/sdk/docs/install), which provides `bq`.

```bash
gcloud auth login
gcloud config set project mtgtesting
```

No service-account keys are used. `bq` uses your own `gcloud` login.

## Load / refresh

```bash
python3 -m pauper_meta load                    # fetch new events since 2025-01 and reload everything
python3 -m pauper_meta load --start 2026-06    # limit to a date range (--end YYYY-MM too)
python3 -m pauper_meta load --skip-fetch       # rebuild from the local cache, e.g. after editing archetypes
python3 -m pauper_meta load --dry-run          # write NDJSON to data/out/ without touching BigQuery
```

Downloaded pages are cached in `data/raw/` (gitignored), so a refresh only fetches new
events. Requests to mtgo.com are spaced 3 seconds apart; the site throttles faster clients by serving empty pages. Each load replaces the tables.

> **BigQuery sandbox:** the project has no billing account, so tables expire 60 days
> after they're loaded. Re-running the loader recreates them. Tables are clustered,
> not partitioned, because sandbox partitions expire 60 days after their *date*,
> which would delete older events immediately.

## Tables

| Table | One row per | Notes |
|---|---|---|
| `events` | event | `event_type` = challenge / league. `complete_field` = every deck was published |
| `decks` | deck | player, record, final rank, `archetype`, `colors` (e.g. `UB`) |
| `deck_cards` | card in a deck | `board` = main / side, `qty` |
| `matches` | player in a top-8 match | Challenge quarterfinals, semifinals and finals |
| `cards` | distinct card | Scryfall data: mana cost, type, oracle text, colors, Pauper legality |

## Views

| View | What it answers |
|---|---|
| `v_decks` | Decks joined to events, with `event_month`, `made_top8`, `match_win_rate` |
| `v_archetype_meta_share` | Archetype share by month and event type |
| `v_archetype_performance` | Challenge win rate, top 8s and wins by archetype and month |
| `v_card_popularity` | % of decks playing each card, by month and board |
| `v_archetype_cards` | Typical list per archetype (inclusion rate, average copies, last 90 days) |
| `v_top8_matchups` | Archetype vs archetype results in top-8 brackets |

View definitions live in `sql/views/` and are recreated on every load. Example
queries are in `sql/queries/`, and the queries behind the charts (meta share, Challenge
win rate, top-8 appearances) are in `sql/charts/`. To chart one in BigQuery Studio, run it
and open the **Chart** tab in the query results.

### Caveats

- **Leagues** publish only some 5-0 decks, so league data shows what's winning, not the whole field.
- **Large Challenges** publish only the top 32. Win rates therefore use only events with
  `complete_field = TRUE`. Meta share from Challenges is "top-32 meta" for big events.
- **Archetypes** are rule-based (`pauper_meta/archetypes.py`): each archetype has weighted
  signature cards, and decks that don't match any are labelled `Other`. Edit the rules and
  run `load --skip-fetch` to relabel everything.
