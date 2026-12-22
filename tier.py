# Generate tierlist data given CSV input for a single tier

import csv
import json
from argparse import ArgumentParser
from tqdm import tqdm

if __name__ == "__main__":
	argp = ArgumentParser(description="Reads a CSV card frequency file (e.g TopDeck_gg.py) and generates a JSON tier list.")
	argp.add_argument("-n", "--expected", required=True, nargs="+", type=float, help="Tier list definitons: (list) The maximum number of four-player matches needed to reach the 50%% threshhold.")
	argp.add_argument("-i", "--inputs", required=True, nargs="+", type=str, help="List of input (.csv), one per n")
	argp.add_argument("-o", "--output", required=True, type=str, help="Output (.json)")
	args = argp.parse_args()

	I = len(args.inputs)
	N = len(args.expected)
	if I != 1 and I != N:
		argp.error(f"Must have either one input file, or an input file for each tier: {I} != 1, {N}")

	tierlist = []
	visited = set()
	input = None

	for i in tqdm(range(N), desc="Reading CSV(s)", total=N):
		expected = args.expected[i]
		if I == 1:
			input = args.inputs[0]
		elif args.inputs[i] != "*":
			input = args.inputs[i]
		# else: leave input unchanged
		
		with open(input, mode="r", newline="", encoding="utf-8") as file:
			reader = csv.DictReader(file)
			tier = [
				row["name"]
				for row in reader
				if row["name"] not in visited
				and float(row["expected"]) <= expected
				or expected < 0
			]
			visited.update(tier)
			tierlist.append({
				"n": expected,
				"tier": tier
			})

	with open(args.output, mode="w", encoding="utf-8") as file:
		json.dump(tierlist, file, separators=(",", ":"))
