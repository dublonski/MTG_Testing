"""Look up card details for every card seen in the decklists via the Scryfall API.

Uses the /cards/collection endpoint (75 names per request) and caches results in
``data/raw/scryfall_cards.json`` so known cards are never re-requested.
"""

from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

API = "https://api.scryfall.com/cards/collection"
USER_AGENT = "pauper-meta-loader/0.1"
BATCH = 75


def _post(payload: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps(payload).encode(),
        headers={"User-Agent": USER_AGENT, "Accept": "application/json",
                 "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


def _lookup(names: list[str], key=lambda n: n) -> dict[str, dict]:
    """Look up names in batches; returns only the ones Scryfall found."""
    found: dict[str, dict] = {}
    for i in range(0, len(names), BATCH):
        chunk = names[i:i + BATCH]
        result = _post({"identifiers": [{"name": key(n)} for n in chunk]})
        by_name = {}
        for card in result.get("data", []):
            by_name[card["name"].lower()] = card
            by_name[card["name"].split(" // ")[0].lower()] = card
        for n in chunk:
            if key(n).lower() in by_name:
                found[n] = by_name[key(n).lower()]
        time.sleep(0.1)  # Scryfall asks for 50-100ms between requests
    return found


def fetch_cards(names: set[str], cache_file: Path, log=print) -> dict[str, dict]:
    cache: dict[str, dict] = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    # Retry cards Scryfall didn't know last time; new sets get added over time.
    missing = sorted(n for n in names if n not in cache or cache[n].get("not_found"))
    log(f"Scryfall: {len(names)} distinct cards, {len(missing)} to look up")
    found = _lookup(missing)
    # MTGO writes split/MDFC cards as 'A/B'; retry those by front face only.
    retry = [n for n in missing if n not in found and "/" in n]
    found.update(_lookup(retry, key=lambda n: n.split("/")[0].strip()))
    for n in missing:
        cache[n] = found.get(n, {"not_found": True})
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(cache))
    return {n: cache[n] for n in names}


def card_rows(cards: dict[str, dict]) -> list[dict]:
    rows = []
    for name, c in sorted(cards.items()):
        if c.get("not_found"):
            rows.append({"card_name": name, "found_on_scryfall": False})
            continue
        faces = c.get("card_faces") or []
        front = faces[0] if faces else c
        rows.append({
            "card_name": name,
            "found_on_scryfall": True,
            "scryfall_name": c.get("name"),
            "oracle_id": c.get("oracle_id"),
            "mana_cost": c.get("mana_cost") or front.get("mana_cost"),
            "cmc": c.get("cmc"),
            "type_line": c.get("type_line"),
            "oracle_text": c.get("oracle_text") or front.get("oracle_text"),
            "colors": c.get("colors") or front.get("colors") or [],
            "color_identity": c.get("color_identity") or [],
            "is_land": "Land" in (c.get("type_line") or "").split(" // ")[0],
            "pauper_legality": (c.get("legalities") or {}).get("pauper"),
            "released_at": c.get("released_at"),
            "scryfall_uri": c.get("scryfall_uri"),
            "image_uri": (c.get("image_uris") or front.get("image_uris") or {}).get("normal"),
        })
    return rows
