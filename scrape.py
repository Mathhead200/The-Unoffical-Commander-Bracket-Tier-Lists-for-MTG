
import os
import json
from urllib.request import Request, urlopen

# TopDeck.gg API: https://topdeck.gg/docs/tournaments-v2
def TopDeck_gg():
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
		"last": 90,
		"participantMin": 16,
		"leagues": False,
		"columns": ["name", "id", "decklist", "wins", "draws", "losses"],  # standings per event
		"rounds": True,
		"tables": ["table", "players", "winner", "winner_id", "status"],  # per match per round
		"players": ["name", "id"]  # per player per match
	}

	req = Request(url, json.dumps(body).encode("utf-8"), headers, method="method")
	with urlopen(req) as res:
		status = res.status
		if status != 200:
			raise RuntimeError(f"(({status}) {method} request to {url} returned a non-200 (OK) status")
		# res.headers.get(...) or dict(res.getheaders())
		body = json.loads(res.read().decode("utf-8"))

