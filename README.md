Assumptions:
- ~5 games of four-player commander per night/event.
- ~1 event per week.
   13 weeks --> ~65 games per season, i.e. time between tier list updates.

Let n be the number of game needed to play for a card with usage rate f to appear in at least one opponent's decks.
p = 1 - (1 - f)^(3n)  -->  n = -1 / (3 * log2(1 - f))

cEDH (Ubers): Bracket 5 + all game changers are allowed.
	Vintage-esk. Same rules as cEDH.
Bracket 5 (OU): (n <= 5, ~350 cards) 50% to see at least one copy per night. These cards are meta defining. (f >= 4.52%)
	Competative. Same as current eDH, but minus the game changers for better balance.
Bracket 4 (UU): (n <= 15, ~750 cards) 50% to see at least one copy per three events. These cards are somewhat meta, but infrequent. These cards have a 20.6% chance to be seen in any sinlge five-game night. (f >= 1.53%)
	Competative. Shakes things up by removing the meta staples as well.
Bracket 3 (NU): (n <= 65, ~1750 cards) 50% to see at least one copy per season. These cards have a "statisitcally significant" 5.19% chance to be seen in any single five-game night. (f >= 0.355%)
	Balanced. Removes almost all meta cards, but leaves competatively playable cards.
Bracket 2 (PU): (n <= 260, ~3500 cards) 50% to see at least one copy per year. The chance of seeing this card in any single five-game night is 1.32%, and in a three-month season is 15.9%. (f >= 0.0888%)
	Casual. Removes almost all competatively playable cards.
Bracket 1 (ZU): (n > 260, 32000+) Everything left.
	Experimental. Removes anything even remotely playable.

Ubers and all brackets update when game changer list updates.
OU and UU brackets use 16+ player event data over the previous 3 months. Updated once per quarter.
NU and PU brackets use 8+ player events over the previous 3 years. Update once per years.
