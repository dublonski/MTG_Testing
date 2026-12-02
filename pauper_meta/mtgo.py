"""Fetch and parse Pauper event results from the official MTGO decklist site.

Each event page on mtgo.com embeds its full results as JSON in
``window.MTGO.decklists.data``. Raw pages are cached under ``data/raw/mtgo`` so
re-runs only download events that have not been seen before.
"""

from __future__ import annotations

import json
import re
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path

BASE = "https://www.mtgo.com"
USER_AGENT = "pauper-meta-loader/0.1 (personal research project)"
REQUEST_DELAY_SECONDS = 3.0

EVENT_LINK_RE = re.compile(r'href="(/decklist/pauper-[a-z0-9-]+)"')
DATA_RE = re.compile(r"window\.MTGO\.decklists\.data\s*=\s*(\{.*?\});\s*\n", re.S)

_last_request = 0.0


def _get(url: str) -> str:
    """GET a URL politely (rate limited, identified user agent)."""
    global _last_request
    wait = REQUEST_DELAY_SECONDS - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read().decode("utf-8")
    _last_request = time.monotonic()
    return body


def months_between(start: str, end: str) -> list[tuple[int, int]]:
    """Inclusive list of (year, month) from 'YYYY-MM' to 'YYYY-MM'."""
    y, m = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    out = []
    while (y, m) <= (ey, em):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def list_event_paths(year: int, month: int) -> list[str]:
    # A past month with no events means the site served an incomplete page; retry it.
    # (The current month can legitimately be empty on its first day.)
    is_past = (year, month) < (date.today().year, date.today().month)
    for attempt in range(4):
        html = _get(f"{BASE}/decklists/{year}/{month:02d}?filter=Pauper")
        paths = sorted(set(EVENT_LINK_RE.findall(html)))
        if paths or not is_past:
            return paths
        time.sleep(60 * (attempt + 1))  # empty pages usually mean we are being throttled
    raise ValueError(f"No events listed for {year}-{month:02d} after retries")


def fetch_event(path: str, cache_dir: Path, refresh: bool = False) -> dict:
    """Return the event's embedded JSON, using the on-disk cache when present."""
    cache_file = cache_dir / (path.rsplit("/", 1)[-1] + ".json")
    if cache_file.exists() and not refresh:
        return json.loads(cache_file.read_text())
    # The site occasionally serves a page without the embedded data; retry with backoff.
    for attempt in range(4):
        html = _get(BASE + path)
        match = DATA_RE.search(html)
        if match:
            break
        time.sleep(5 * (attempt + 1))
    else:
        raise ValueError(f"No decklist data found on {path} after retries")
    data = json.loads(match.group(1))
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(data))
    return data


def _int(value) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def event_type_from_name(name: str) -> str:
    n = name.lower()
    for key in ("league", "challenge", "showcase", "qualifier", "preliminary", "super"):
        if key in n:
            return key
    return "other"


def parse_event(data: dict, path: str) -> dict:
    """Normalise one event into rows for events, decks, deck_cards and matches."""
    is_league = "playeventid" in data and "event_id" not in data
    if is_league:
        event_id = data["instance_id"]
        name = data.get("name", "Pauper League")
        event_date = data["publish_date"]
        start_time = f"{event_date} 00:00:00"
        player_count = None
    else:
        event_id = str(data["event_id"])
        name = data.get("description", "")
        start_time = data["starttime"].split(".")[0]
        event_date = start_time[:10]
        player_count = _int((data.get("player_count") or {}).get("players"))

    event_type = event_type_from_name(name)
    url = BASE + path

    standings = {str(s["loginid"]): s for s in data.get("standings") or []}
    winloss = {str(w["loginid"]): w for w in data.get("winloss") or []}
    final_rank = {str(r["loginid"]): r for r in data.get("final_rank") or []}

    decks, cards = [], []
    for dl in data.get("decklists") or []:
        login = str(dl.get("loginid", ""))
        deck_id = str(dl.get("decktournamentid") or dl.get("loginplayeventcourseid") or f"{event_id}:{login}")
        st, wl, fr = standings.get(login, {}), winloss.get(login, {}), final_rank.get(login, {})
        league_wins = dl.get("wins") or {}
        wins = _int(wl.get("wins", league_wins.get("wins")))
        losses = _int(wl.get("losses", league_wins.get("losses")))
        decks.append({
            "deck_id": deck_id,
            "event_id": event_id,
            "event_date": event_date,
            "event_type": event_type,
            "player": dl.get("player"),
            "login_id": login or None,
            "wins": wins,
            "losses": losses,
            "final_rank": _int(fr.get("rank") or st.get("rank")),
            "points": _int(st.get("score")),
            "omw_pct": _float(st.get("opponentmatchwinpercentage")),
            "gw_pct": _float(st.get("gamewinpercentage")),
        })
        for board, key in (("main", "main_deck"), ("side", "sideboard_deck")):
            for c in dl.get(key) or []:
                attrs = c.get("card_attributes") or {}
                cards.append({
                    "deck_id": deck_id,
                    "event_id": event_id,
                    "event_date": event_date,
                    "board": board,
                    "card_name": attrs.get("card_name"),
                    "qty": _int(c.get("qty")),
                    "mtgo_color": attrs.get("color"),
                    "mtgo_card_type": (attrs.get("card_type") or "").strip() or None,
                })

    matches = []
    for bracket_round, bracket in enumerate(data.get("brackets") or [], start=1):
        for m in bracket.get("matches") or []:
            players = m.get("players") or []
            for me in players:
                opp = next((p for p in players if p is not me), {})
                matches.append({
                    "event_id": event_id,
                    "event_date": event_date,
                    "bracket_round": bracket_round,
                    "player": me.get("player"),
                    "login_id": str(me.get("loginid")),
                    "seeding": _int(me.get("seeding")),
                    "opponent": opp.get("player"),
                    "opponent_login_id": str(opp.get("loginid")) if opp else None,
                    "game_wins": _int(me.get("wins")),
                    "game_losses": _int(me.get("losses")),
                    "won_match": bool(me.get("winner")),
                })

    event = {
        "event_id": event_id,
        "event_name": name,
        "event_type": event_type,
        "event_date": event_date,
        "start_time": start_time,
        "player_count": player_count or len(decks),
        "decklist_count": len(decks),
        # Big Challenges only publish the top 32; win rates are only unbiased when every deck is in.
        "complete_field": bool(player_count) and len(decks) >= player_count,
        "url": url,
        "loaded_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return {"events": [event], "decks": decks, "deck_cards": _merge_printings(cards), "matches": matches}


def _merge_printings(cards: list[dict]) -> list[dict]:
    """A deck can list one card several times (different printings); sum them into one row."""
    merged: dict[tuple, dict] = {}
    for c in cards:
        key = (c["deck_id"], c["board"], c["card_name"])
        if key in merged:
            merged[key]["qty"] = (merged[key]["qty"] or 0) + (c["qty"] or 0)
        else:
            merged[key] = dict(c)
    return list(merged.values())


def collect(start: str, end: str | None, cache_dir: Path, refresh: bool = False, log=print) -> dict:
    """Fetch and parse every Pauper event between two months (inclusive)."""
    end = end or date.today().strftime("%Y-%m")
    tables: dict[str, list] = {"events": [], "decks": [], "deck_cards": [], "matches": []}
    for year, month in months_between(start, end):
        try:
            paths = list_event_paths(year, month)
        except Exception as exc:
            log(f"{year}-{month:02d}: skipped, {exc}")
            continue
        log(f"{year}-{month:02d}: {len(paths)} events")
        for path in paths:
            try:
                parsed = parse_event(fetch_event(path, cache_dir, refresh), path)
            except Exception as exc:  # keep going; one bad page shouldn't sink the load
                log(f"  skipped {path}: {exc}")
                continue
            for k, rows in parsed.items():
                tables[k].extend(rows)
    return tables


def collect_cached(cache_dir: Path, start: str | None = None, end: str | None = None) -> dict:
    """Parse every cached event without touching the network."""
    tables: dict[str, list] = {"events": [], "decks": [], "deck_cards": [], "matches": []}
    for cache_file in sorted(cache_dir.glob("*.json")):
        parsed = parse_event(json.loads(cache_file.read_text()), "/decklist/" + cache_file.stem)
        month = parsed["events"][0]["event_date"][:7]
        if (start and month < start) or (end and month > end):
            continue
        for k, rows in parsed.items():
            tables[k].extend(rows)
    return tables
