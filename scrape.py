
import os
import json
from datetime import datetime
from urllib import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo  # pip install tzdata

# TopDeck.gg API: https://topdeck.gg/docs/tournaments-v2
def fetch_TopDeck_gg(start: datetime, end: datetime):
	API_KEY = os.environ["TOPDECK_GG_API_KEY"]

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

	req = Request(url, json.dumps(body).encode("utf-8"), headers, method="GET")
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

if __name__ == "__main__":
	start = datetime(year=2026, month= 9, day=21, tzinfo=ZoneInfo("America/Los_Angeles"))
	end   = datetime(year=2026, month=12, day=21, tzinfo=ZoneInfo("America/Los_Angeles"))
	fetch_TopDeck_gg(start, end)
