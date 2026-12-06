

# Smogon Algorithm translated to MTG:
# The usage percentage of each card is the sum of wieghts of all decks that use that card,
# divided by the sum of weights of all decks.
def usage(card):
	# 1. Get the decks that use this card
	decks = db.deck_performances.filter(card = card)

	# 2. Sum the weights of all those decks
	w = sum(performace.weight for performace in decks)

	# 3. Divide that sum by the total weight of all decks
	return w / db.total_weight

