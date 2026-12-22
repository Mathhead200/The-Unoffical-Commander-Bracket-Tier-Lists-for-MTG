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
	args = argp.parse_args()

	I = len(args.inputs)
	N = len(args.expected)
	if I != 1 and I != N:
		argp.error(f"Must have either one input file, or an input file for each tier: {I} != 1, {N}")

	tierlist = defaultdict(lambda: inf)  # name -> tier
	input = None

	for i in tqdm(range(N), desc="Reading CSV(s)", total=N):
		n = args.expected[i]
		if I == 1:
			input = args.inputs[0]
		elif args.inputs[i] != "*":
			input = args.inputs[i]
		# else: leave input unchanged
		
		with open(input, mode="r", newline="", encoding="utf-8") as file:
			reader = csv.DictReader(file)
			for row in reader:
				name = row["name"]
				if args.bracket_1:
					tierlist[name] = inf
				if float(row["expected"]) > n and n >= 0:
					continue
				tierlist[name] = min(tierlist[name], n)

	GC_N = -1
	with open(args.game_changers, "r", encoding="utf-8") as file:
		for line in file:
			name = line.strip()
			if len(name) == 0:
				continue
			tierlist[name] = GC_N

	tiers = { n: len(args.expected) + 1 - i for i, n in enumerate(args.expected) }
	tiers[GC_N] = len(args.expected) + 2
	tiers[inf] = 1
	tierlist = { name: tiers[n] for name, n in sorted(tierlist.items(), key=lambda item: item[1]) }

	with open(args.output, mode="w", encoding="utf-8") as file:
		json.dump(tierlist, file, separators=(",", ":"))
