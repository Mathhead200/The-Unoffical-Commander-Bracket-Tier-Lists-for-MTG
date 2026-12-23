#!/usr/bin/env python3
"""
Enriches a tier.py JSON output with Scryfall metadata (color identity,
image URI, type line, mana value) and usage/expected stats from the
source TopDeck_gg.py CSV files.

Example:
  python ai/enrich_json.py \
    -t "lists/n15,2026Sep21-Dec21.json" \
    -c "data/TopDeck_gg/2026Sep21-Dec21.csv" "data/TopDeck_gg/8p,2023Dec22-2026Dec22.csv" \
    -o "ai/cards.enriched.json"
"""

import csv
import gzip
import json
from argparse import ArgumentParser
from pathlib import Path
from urllib.request import Request, urlopen

BULK_API_URL = "https://api.scryfall.com/bulk-data"
CACHE_PATH = Path("cache/scryfall_oracle_cards.jsonl.gz")
HEADERS = {
    "User-Agent": "CommanderBracketTierList/1.0",
    "Accept": "application/json;q=0.9,*/*;q=0.8",
}

BAD_LAYOUTS = {
    "art_series",
    "token",
    "double_faced_token",
    "emblem",
    "memorabilia",
    "vanguard",
    "scheme",
    "planar",
}

BAD_SET_TYPES = {
    "token",
    "memorabilia",
    "alchemy",
    "minigame",
}

# Known TopDeck -> Scryfall name variants
NAME_ALIASES = {
    "________ Goblin": "_____ Goblin",
}


def fetch_scryfall_oracle_cards(force_refresh: bool = False) -> dict[str, dict]:
    if not CACHE_PATH.exists() or force_refresh:
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        print("Fetching Scryfall bulk data manifest...")
        req = Request(BULK_API_URL, headers=HEADERS)
        with urlopen(req) as res:
            manifest = json.loads(res.read().decode("utf-8"))

        entry = next(
            (item for item in manifest.get("data", []) if item.get("type") == "oracle_cards"),
            None,
        )
        if not entry:
            raise RuntimeError(f"Could not find oracle_cards entry in manifest: {manifest}")

        download_uri = entry.get("jsonl_download_uri") or entry.get("download_uri")
        if not download_uri:
            raise RuntimeError(f"No download URI found in oracle_cards entry: {entry}")

        print(f"Downloading Oracle Cards bulk file (~25MB compressed) to {CACHE_PATH}...")
        req = Request(download_uri, headers=HEADERS)
        with urlopen(req) as res:
            CACHE_PATH.write_bytes(res.read())

    print("Indexing Scryfall Oracle Cards...")
    index: dict[str, dict] = {}

    open_fn = gzip.open if CACHE_PATH.suffix == ".gz" else open
    with open_fn(CACHE_PATH, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            card = json.loads(line)
            name = card.get("name", "")
            if not name:
                continue

            # Skip tokens, art series, emblems, memorabilia, etc.
            layout = card.get("layout", "")
            set_type = card.get("set_type", "")
            type_line = card.get("type_line", "")
            if layout in BAD_LAYOUTS or set_type in BAD_SET_TYPES:
                continue
            if type_line.startswith("Token ") or type_line == "Card // Card":
                continue

            # Grab normal image URI (handles DFCs / split cards)
            image_uri = None
            if "image_uris" in card:
                image_uri = card["image_uris"].get("normal") or card["image_uris"].get("small")
            elif "card_faces" in card and card["card_faces"]:
                first_face = card["card_faces"][0]
                if "image_uris" in first_face:
                    image_uri = first_face["image_uris"].get("normal") or first_face["image_uris"].get("small")

            meta = {
                "name": name,
                "color_identity": card.get("color_identity", []),
                "cmc": card.get("cmc", 0),
                "type_line": type_line,
                "image_uri": image_uri,
                "scryfall_uri": card.get("scryfall_uri", ""),
            }
            # Don't overwrite an already-indexed playable card
            index.setdefault(name, meta)
            # Also index the front-face name for DFCs (e.g. "Etali, Primal Conqueror")
            if " // " in name:
                front = name.split(" // ", 1)[0]
                index.setdefault(front, meta)

    return index


def load_csv_stats(csv_paths: list[str]) -> dict[str, dict]:
    """Reads one or more TopDeck_gg.py CSVs, keeping the best (lowest expected) stat per card."""
    stats: dict[str, dict] = {}
    for path_str in csv_paths:
        with open(path_str, mode="r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                name = row["name"]
                games = int(row["games"])
                usage = float(row["usage"])
                expected = float(row["expected"])
                prev = stats.get(name)
                if prev is None or expected < prev["expected"]:
                    stats[name] = {
                        "games": games,
                        "usage": round(usage, 6),
                        "expected": round(expected, 2) if expected != float("inf") else None,
                    }
    return stats


def main():
    parser = ArgumentParser(description="Enrich tier.py JSON with Scryfall data and usage stats.")
    parser.add_argument("-t", "--tier-json", required=True, help="Input JSON from tier.py")
    parser.add_argument("-c", "--csvs", nargs="+", default=[], help="Source CSV(s) from TopDeck_gg.py")
    parser.add_argument("-o", "--output", required=True, help="Output enriched JSON path")
    parser.add_argument("--refresh-cache", action="store_true", help="Re-download Scryfall bulk data")
    args = parser.parse_args()

    tier_map: dict[str, int] = json.loads(Path(args.tier_json).read_text(encoding="utf-8"))
    scryfall = fetch_scryfall_oracle_cards(force_refresh=args.refresh_cache)
    csv_stats = load_csv_stats(args.csvs)

    enriched: dict[str, dict] = {}
    missing = 0
    for raw_name, tier in tier_map.items():
        lookup_name = NAME_ALIASES.get(raw_name, raw_name)
        meta = scryfall.get(lookup_name)
        if meta is None:
            # Normalize smart apostrophes if present in TopDeck data
            norm_name = lookup_name.replace("\u2019", "'")
            meta = scryfall.get(norm_name)

        if meta is None:
            missing += 1
            canonical_name = raw_name
            meta = {
                "color_identity": [],
                "cmc": 0,
                "type_line": "",
                "image_uri": None,
                "scryfall_uri": "",
            }
        else:
            # Collapse front-face-only MDFC names into the canonical Scryfall name
            canonical_name = meta.get("name", raw_name)

        stat = csv_stats.get(raw_name) or csv_stats.get(canonical_name, {})

        if canonical_name in enriched:
            existing = enriched[canonical_name]
            existing["tier"] = max(existing["tier"], tier)
            new_exp = stat.get("expected")
            old_exp = existing.get("expected")
            if new_exp is not None and (old_exp is None or new_exp < old_exp):
                existing["usage"] = stat.get("usage")
                existing["expected"] = new_exp
                existing["games"] = stat.get("games")
            continue

        enriched[canonical_name] = {
            "tier": tier,
            "ci": meta["color_identity"],
            "cmc": meta["cmc"],
            "type": meta["type_line"],
            "img": meta["image_uri"],
            "url": meta["scryfall_uri"],
            "usage": stat.get("usage"),
            "expected": stat.get("expected"),
            "games": stat.get("games"),
        }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(enriched, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(enriched)} cards to {out_path} ({missing} missing Scryfall match).")


if __name__ == "__main__":
    main()
