"""Build the Pauper meta dataset in BigQuery.

    python3 -m pauper_meta load                      # fetch new events, load everything
    python3 -m pauper_meta load --start 2026-06      # only load events from June 2026 on
    python3 -m pauper_meta load --skip-fetch         # re-load from the local cache (e.g. after
                                                     # editing archetypes.py)
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
from pathlib import Path

from . import archetypes, bigquery, mtgo, scryfall

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def build(args) -> dict[str, list]:
    cache = DATA / "raw" / "mtgo"
    if args.skip_fetch:
        tables = mtgo.collect_cached(cache, args.start, args.end)
    else:
        tables = mtgo.collect(args.start, args.end, cache, refresh=args.refresh)
    print({k: len(v) for k, v in tables.items()})

    names = {r["card_name"] for r in tables["deck_cards"] if r["card_name"]}
    cards = scryfall.fetch_cards(names, DATA / "raw" / "scryfall_cards.json")
    tables["cards"] = scryfall.card_rows(cards)
    colors = {r["card_name"]: r.get("colors") or [] for r in tables["cards"]}
    is_land = {r["card_name"]: bool(r.get("is_land")) for r in tables["cards"]}

    main: dict[str, dict[str, int]] = defaultdict(dict)
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for r in tables["deck_cards"]:
        counts[(r["deck_id"], r["board"])] += r["qty"] or 0
        if r["board"] == "main":
            main[r["deck_id"]][r["card_name"]] = r["qty"] or 0
    for d in tables["decks"]:
        mb = main.get(d["deck_id"], {})
        d["archetype"] = archetypes.classify(mb)
        d["colors"] = archetypes.deck_colors(mb, colors, is_land)
        d["mainboard_count"] = counts[(d["deck_id"], "main")]
        d["sideboard_count"] = counts[(d["deck_id"], "side")]
    return tables


def main() -> None:
    p = argparse.ArgumentParser(prog="pauper_meta")
    sub = p.add_subparsers(dest="cmd", required=True)
    load = sub.add_parser("load", help="fetch data and (re)load all BigQuery tables and views")
    load.add_argument("--project", default="mtgtesting")
    load.add_argument("--dataset", default="pauper_meta")
    load.add_argument("--location", default="US")
    load.add_argument("--start", default="2025-01", help="first month, YYYY-MM")
    load.add_argument("--end", default=date.today().strftime("%Y-%m"), help="last month, YYYY-MM")
    load.add_argument("--skip-fetch", action="store_true", help="use cached events only")
    load.add_argument("--refresh", action="store_true", help="re-download cached events")
    load.add_argument("--dry-run", action="store_true", help="build files but don't touch BigQuery")
    args = p.parse_args()

    tables = build(args)
    out_dir = DATA / "out"
    if args.dry_run:
        for name, rows in tables.items():
            bigquery.write_ndjson(rows, out_dir / f"{name}.ndjson")
        print(f"Dry run: wrote NDJSON to {out_dir}")
        return

    bigquery.ensure_dataset(args.project, args.dataset, args.location)
    for name, rows in tables.items():
        bigquery.load_table(args.project, args.dataset, name, rows, out_dir)
        print(f"loaded {args.dataset}.{name}: {len(rows)} rows")
    views = bigquery.create_views(args.project, args.dataset)
    print(f"views: {', '.join(views)}")


if __name__ == "__main__":
    main()
