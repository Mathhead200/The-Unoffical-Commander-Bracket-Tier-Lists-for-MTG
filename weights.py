
# Modeled after Smogon:
# Scrape sources to generate wieghts for each player based on their "true" rating

# Smogon Algorithm translated to MTG:
# For each match, check the decklist of all players.
# Get the rating (r) and rating deviation (rd) for each player after the match is complete.
# Remove decks from players who's rd is too high (i.e. new or inexperienced players.)
# Calculate the percentage chance each players "true" rating is above some baseline (e.g. average)
# This chance becomes the weight accosiated with each deck.
#
# Notes: Follwoing Smogon, we will count card appearances based on them being in the decklist,
# 	irrespective of whether they were actally drawm or played.
def scrape(source, date_range):
	# ...
	return matches

def calc_weights(matches, baseline):
	deck_performances = default_dict(dict)
	for match in matches:
		for player in match.players:
			if player.rd > RD_CEIL:  continue
			weight = 0.5 * (1 + erf((player.rating - baseline) / (SQRT2 * player.rd)))
			deck_performances[player.decklist].weight = weight
	return deck_performances

def build_db(sources, baselines, date_range):
	db = Database()
	for source, baseline in zip(sources, baselines):
		matches = scrape(source, date_range)
		db.deck_performances = calc_weights(matches, ...)
	return db
