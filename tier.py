# Generate tierlist data given CSV input for a single tier

import csv
import json
from argparse import ArgumentParser
from collections import defaultdict
from math import inf
from tqdm import tqdm

if __name__ == "__main__":
	argp = ArgumentParser(description="Reads a CSV card frequency file (e.g TopDeck_gg.py) and generates a JSON tier list.")
	argp.add_argument("-i", "--inputs", required=True, nargs="+", type=str, help="List of input (.csv), one per n")
	argp.add_argument("-o", "--output", required=True, type=str, help="Output (.json)")
	argp.add_argument("-n", "--expected", nargs="+", type=float, default=[5, 15, 65, 260], help="Tier list definitons: (list) The maximum number of four-player matches needed to reach the 50%% threshhold.")
	argp.add_argument("-g", "--game-changers", dest="game_changers", type=str, default="game_changers.txt", help="Plaintext Game changers list")
	argp.add_argument("-1", "--bracket-1", dest="bracket_1", action="store_true", help="Include explicit bracket 1 as all cards seen in event database")
	argp.add_argument("-F", "--dont-force-game-changers", dest="dont_force_game_changers", action="store_true", help="Only add game changers when the are in the CSV.")
	args = argp.parse_args()

	I = len(args.inputs)
	N = len(args.expected)
	if I != 1 and I != N:
		argp.error(f"Must have either one input file, or an input file for each tier: {I} != 1, {N}")
	
	class Tier:
		def __init__(self, index=1, expected=inf):
			self.index = index
			self.expected = expected
	
	tierlist = defaultdict(Tier)  # name -> tier
	input = None

	for i in tqdm(range(N), desc="Reading CSV(s)", total=N):
		n = args.expected[i]  # threshold
		index = len(args.expected) + 1 - i  # index, e.g. bracket 5 -> 5, etc.
		if I == 1:
			input = args.inputs[0]  # sae file for all tiers
		elif args.inputs[i] != "*":
			input = args.inputs[i]  # read from parallel input files for different tiers
		# else: leave input unchanged
		
		with open(input, mode="r", newline="", encoding="utf-8") as file:
			reader = csv.DictReader(file)
			for row in reader:
				name = row["name"]  # card name
				expected = float(row["expected"])  # expected for this card in this input
				tier = tierlist[name]  # use defaultdict to record all seen cards for an explicit bracket 1
				tier.expected = min(expected, tier.expected) # use the closest expected they had to getting tiered
				if expected > n:
					continue  # this card is past the threshhold for this bracket
				if tier.index > 1:
					continue  # this card was already tiered previously
				tier.index = index  # tier this card
				tier.expected = expected

	# explicit game changers tier
	index = len(args.expected) + 2
	with open(args.game_changers, "r", encoding="utf-8") as file:
		for line in file:
			name = line.strip()
			if len(name) == 0:
				continue
			if args.dont_force_game_changers and name not in tierlist:
				continue
			tierlist[name] = Tier(6, -1)

	# remove explicit bracket 1, maybe
	if not args.bracket_1:
		tierlist = { name: tier for name, tier in tierlist.items() if tier.index > 1 }

	# sort by tier
	tierlist = { name: tier.index for name, tier in sorted(tierlist.items(), key=lambda item: (-item[1].index, item[1].expected)) }

	# output
	with open(args.output, mode="w", encoding="utf-8") as file:
		json.dump(tierlist, file, separators=(",", ":"))
