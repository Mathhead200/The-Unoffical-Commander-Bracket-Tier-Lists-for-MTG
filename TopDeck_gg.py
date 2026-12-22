import csv
import json
import os
from argparse import ArgumentParser
from collections import defaultdict
from collections.abc import Mapping
from datetime import datetime
from dateutil import parser as dateutil_parser  # pip install python-dateutil
from hashlib import blake2b
from math import ceil, inf, log2
from pathlib import Path
from time import sleep, time
from tqdm import tqdm
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo  # pip install tzdata

TID = "TID"               # Tournament property
START_DATE = "startDate"  # Tournament property
ROUNDS = "rounds"         # per Tournament property
TABLES = "tables"         # per ROUNDS property
TABLE = "table"           # per TABLE property, e.g. BYES
STATUS = "status"         # per TABLE property, e.g. COMPLETED
BYES = "Byes"             # TABLE.TABLE value
COMPLETED = "Completed"   # TABLE.STATUS value
PLAYERS = "players"       # per TABLE property
ID = "id"                 # per PLAYER property
DECKLIST = "decklist"     # per STANDINGS property
DECK_OBJ = "deckObj"      # per STANDINGS property
STANDINGS = "standings"   # per Tournament
COMMANDERS = "Commanders" # per DECK_OBJ property
MAINBOARD = "Mainboard"   # per DECK_OBJ prperty

def _fetch_TopDeck_gg(start: int, end: int, pmin=16, API_KEY: str|None = None, cache: Path|None = Path(".") / "cache" / "TopDeck_gg") -> tuple[list, bool]:
	if API_KEY is None:
		API_KEY = os.environ["TOPDECK_GG_API_KEY"]

	# Build request
	method = "POST"
	url = "https://topdeck.gg/api/v2/tournaments"
	headers = {
		"Authorization": API_KEY,
		"Content-Type": "application/json"
	}
	body = {
		"game": "Magic: The Gathering",
		"format": "EDH",
		# "last": 90,
		"start": start,
		"end":   end,
		"participantMin": pmin,
		"leagues": False,
		"columns": ["id", "decklist"],  # standings per event
		"rounds": True,
		"tables": ["table", "players", "status"],  # per match per round
		"players": ["id"]  # per player per match
	}

	# Check cache first
	if cache is not None:
		key = {
			"method": method,
			"url": url,
			"headers": { k: v for k, v in headers.items() if k != "Authorization" },  # sensitive
			"body": body
		}
		hash = blake2b(json.dumps(key, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
		cache_file = cache / f"{hash}.json"
		bucket = []
		if cache_file.exists():
			bucket = json.loads(cache_file.read_text(encoding="utf-8"))
			for cached in bucket:
				if cached["key"] == key:
					return cached["value"], True
	
	# Make an API call.
	req = Request(url, json.dumps(body).encode("utf-8"), headers, method=method)
	try:
		with urlopen(req) as res:
			status = res.status
			if status != 200:
				raise RuntimeError(f"HTTP {status} returned from {method} {url}")
			# res.headers.get(...) or dict(res.getheaders())
			value = json.loads(res.read().decode("utf-8"))
			if cache is not None:
				bucket.append({ "key": key, "value": value })
				# write to temp file then rename so cache update is atomic
				tmp_file = cache_file.with_suffix(".tmp")
				with open(tmp_file, "w", encoding="utf-8") as file:
					json.dump(bucket, file, separators=(",", ":"), ensure_ascii=False)
				tmp_file.replace(cache_file)
			return value, False
	except HTTPError as err:
		error_body = err.read().decode("utf-8", errors="replace")
		raise RuntimeError(f"HTTP {err.code} error: {error_body}") from err

# TopDeck.gg API: https://topdeck.gg/docs/tournaments-v2
def fetch_TopDeck_gg(start: datetime, end: datetime, divvy=1, pmin=16, API_KEY: str|None = None, epoch_durration=70, cache = Path(".") / "cache" / "TopDeck_gg") -> list:
	start = int(start.timestamp())
	end = int(end.timestamp())
	delta = ceil((end - start) / divvy)
	events = {}
	epoch, req_count = time(), 0
	for t in tqdm(range(start, end, delta), desc="Fetching TopDeck.gg", total=divvy):
		if req_count >= 5:  # pause
			while True:  # wait for the next epoch
				rem = epoch_durration - (time() - epoch)  # (default) each epoch is at least 1:10 minutes
				if rem < 0:  break
				sleep(rem)
			epoch, req_count = time(), 0  # start a new epoch
		# get event data
		part, cached = _fetch_TopDeck_gg(t, min(t + delta, end), API_KEY=API_KEY, cache=cache)
		if not cached:  req_count += 1  # did we burn an API call?
		events.update({ event.get(TID): event for event in part })
	return sorted(events.values(), key=lambda event: event.get(START_DATE))

def write_tally(out: Path, tally: Mapping, total: int):
	if total == 0:
		total = 1  # avoid potential divide-by-zero
	pairs = sorted(tally.items(), key=lambda item: -item[1])
	with open(out, "w", newline="", encoding="utf-8") as file:
		writer = csv.writer(file)
		writer.writerow(["name", "games", "usage", "expected"])
		for card, count in pairs:
			freq = count / total  # usage rate
			# Solve for n: 1 - (1 - f)^(3n) = 0.50  <-- 50% chance we see this card with usage rate freq at least once in an opponents deck within n matchs.
			if   freq == 0:  expected = inf
			elif freq == 1:  expected = 0
			else:            expected = -1 / (3 * log2(1 - freq))
			writer.writerow([card, count, freq, expected])

def parse_datetime(timestr, args):
	datetime = dateutil_parser.parse(timestr)
	if datetime.tzinfo is None:
		datetime = datetime.replace(tzinfo=ZoneInfo(args.timezone))
	return datetime

if __name__ == "__main__":
	argp = ArgumentParser(description="Fetch and Save TopDeck.gg data using the official v2 API")
	argp.add_argument("-s", "--start", required=True, type=str, help="Start date (and time).")
	argp.add_argument("-e", "--end", required=True, type=str, help="End date (and time).")
	argp.add_argument("-o", "--out", required=True, type=str, default="./TopDeck_gg.csv", help="Path for output file.")
	argp.add_argument("-d", "--divvy", type=int, default=1, help="Divvy a single request into multiple requests")
	argp.add_argument("-z", "--timezone", type=str, default="America/Los_Angeles", help="Timezone.")
	argp.add_argument("-E", "--epoch", type=int, default=70, help="Number of seconds between request batchs.")
	argp.add_argument("-p", "--participants", type=int, default=16, help="(Inclusive) minimum number of participants per event.")
	args = argp.parse_args()

	start = parse_datetime(args.start, args)
	end = parse_datetime(args.end, args)
	events = fetch_TopDeck_gg(start, end, args.divvy, pmin=args.participants, epoch_durration=args.epoch)

	card_tally = defaultdict(int)
	commander_tally = defaultdict(int)
	total_event_count = len(events)
	total_round_count = 0
	total_table_count = 0
	total_player_count = 0
	total_entry_count = 0
	total_decklist_count = 0
	total_deck_count = 0
	total_deck_appearance_count = 0  # incremented for any valid deck for each time it is played

	for event in tqdm(events, desc="Tallying"):
		# calculate which players (id) are in this event and how many rounds they each played
		rounds_per_player = defaultdict(int)
		rounds = event.get(ROUNDS) or []
		total_round_count += len(rounds)
		for round in rounds:
			tables = round.get(TABLES) or []
			for table in tables:
				if table.get(TABLE) == BYES or table.get(STATUS) != COMPLETED:
					continue
				players = table.get(PLAYERS) or []
				if len(players) > 0:
					total_table_count += 1
				for player in players:
					id = player.get(ID)
					if id:
						rounds_per_player[id] += 1
		total_player_count += len(rounds_per_player)

		# for each deck, tally the card usage of each card
		standings = event.get(STANDINGS) or []
		for entry in standings:
			id = entry.get(ID)
			round_count = rounds_per_player.get(id, 0)
			if round_count <= 0:
				continue
			total_entry_count += 1

			decklist = entry.get(DECKLIST)
			if decklist and str(decklist).strip():
				total_decklist_count += 1

			deck = entry.get(DECK_OBJ)
			if isinstance(deck, Mapping) and len(deck) > 0:
				total_deck_count += 1
			else:
				continue

			commanders = deck.get(COMMANDERS) or {}
			mainboard = deck.get(MAINBOARD) or {}
			if len(mainboard) == 0:
				continue

			cards = set(commanders.keys()) | set(mainboard.keys())
			for card in cards:
				card_tally[card] += round_count

			for commander in commanders:
				commander_tally[commander] += round_count

			total_deck_appearance_count += round_count

	print(f"Total Events:   {total_event_count   :7}")
	print(f"Total Rounds:   {total_round_count   :7}  Average, per Event: {total_round_count / max(total_event_count, 1)}")
	print(f"Total Tables:   {total_table_count   :7}  Average, per Round: {total_table_count / max(total_round_count, 1)}")
	print(f"Total Players:  {total_player_count  :7}  Average, per Event: {total_player_count / max(total_event_count, 1)}")
	print(f"# of Decklists: {total_decklist_count:7}")
	print(f"# of Decks:     {total_deck_count    :7}  / Decklist: {total_deck_count / max(total_decklist_count, 1)}")
	print(f"Total Deck Appearances: {total_deck_appearance_count:7}  Valid Decks per Table: {total_deck_appearance_count / max(total_table_count, 1)}")
	print()

	# save as 2 CSV files
	with tqdm(desc="Saving"):
		out = Path(args.out)
		out2 = out.with_name(f"{out.stem}.commanders{out.suffix}")
		write_tally(out, card_tally, total_deck_appearance_count)
		write_tally(out2, commander_tally, total_deck_appearance_count)
		print(f"Output (Cards):    {out}")
		print(f"Output (Commands): {out2}")
		print()
