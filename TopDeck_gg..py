import os
import json
from argparse import ArgumentParser
from collections import defaultdict
from collections.abc import Mapping
from datetime import datetime
from dateutil import parser as dateutil_parser
from tqdm import tqdm
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo  # pip install tzdata

# TopDeck.gg API: https://topdeck.gg/docs/tournaments-v2
def fetch_TopDeck_gg(start: datetime, end: datetime, API_KEY = os.environ["TOPDECK_GG_API_KEY"]):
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
		"start": int(start.timestamp()),
		"end":   int(end.timestamp()),
		"participantMin": 16,
		"leagues": False,
		"columns": ["id", "decklist"],  # standings per event
		"rounds": True,
		"tables": ["table", "players", "status"],  # per match per round
		"players": ["id"]  # per player per match
	}

	req = Request(url, json.dumps(body).encode("utf-8"), headers, method=method)
	try:
		with urlopen(req) as res:
			status = res.status
			if status != 200:
				raise RuntimeError(f"HTTP {status} returned from {method} {url}")
			# res.headers.get(...) or dict(res.getheaders())
			return json.loads(res.read().decode("utf-8"))
	except HTTPError as err:
		error_body = err.read().decode("utf-8", errors="replace")
		raise RuntimeError(f"HTTP {err.code} error: {error_body}") from err

def parse_datetime(timestr, args):
	datetime = dateutil_parser.parse(timestr)
	if datetime.tzinfo is None:
		datetime = datetime.replace(tzinfo=ZoneInfo(args.timezone))
	return datetime

if __name__ == "__main__":
	argp = ArgumentParser(description="Fetch and Save TopDeck.gg data using the official v2 API")
	argp.add_argument("-s", "--start", type=str, help="Start date (and time).")
	argp.add_argument("-e", "--end", type=str, help="End date (and time).")
	argp.add_argument("-z", "--timezone", type=str, default="America/Los_Angeles", help="Timezone.")
	argp.add_argument("-o", "--out", type=str, default="./TopDeck_gg.csv", help="Path for output file.")
	args = argp.parse_args()

	start = parse_datetime(args.start, args)
	end = parse_datetime(args.end, args)
	with tqdm(desc="Fetching TopDeck.gg"):
		events = fetch_TopDeck_gg(start, end)

	card_tally = defaultdict(int)
	commander_tally = defaultdict(int)
	total_event_count = len(events)
	total_round_count = 0
	total_table_count = 0
	total_player_count = 0
	total_entry_count = 0
	total_decklist_count = 0
	total_deck_count = 0

	for event in tqdm(events, desc="Tallying"):
		# calculate which players (id) are in this event and how many rounds they each played
		rounds_per_player = defaultdict(int)
		rounds = event.get("rounds") or []
		if len(rounds) > 0:
			total_round_count += len(rounds)
		for round in rounds:
			tables = round.get("tables") or []
			for table in tables:
				if table.get("table") == "Byes" or table.get("status") != "Complete":
					continue
				players = table.get("players") or []
				if len(players) > 0:
					total_table_count += 1
				for player in players:
					id = player.get("id")
					if id:
						rounds_per_player[id] += 1
		total_player_count += len(rounds_per_player)

		# for each deck, tally the card usage of each card
		standings = event.get("standings") or []
		for entry in standings:
			id = entry.get("id")
			round_count = rounds_per_player.get(id, 0)
			if round_count <= 0:
				continue
			total_entry_count += 1

			deck = entry.get("deckObj")
			if isinstance(deck, Mapping) and len(deck) > 0:
				total_valid_deck_count += 1
			else:
				continue

			
