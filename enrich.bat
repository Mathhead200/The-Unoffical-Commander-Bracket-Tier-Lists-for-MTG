python ai/enrich_json.py -t lists/n15,2026Sep21-Dec21.json -c data\TopDeck_gg\2026Sep21-Dec21.csv data\TopDeck_gg\8p,2023Dec22-2026Dec22.csv -o ai\cards.enriched.json
python ai/enrich_json.py -t lists/2026Dec.commanders.json -c data\TopDeck_gg\2026Sep21-Dec21.commanders.csv data\TopDeck_gg\8p,2023Dec22-2026Dec22.commanders.csv -o ai\commanders.enriched.json
python ai/enrich_json.py -t lists/n15,2026Sep21-Dec21.long.json -c data\TopDeck_gg\2026Sep21-Dec21.csv data\TopDeck_gg\8p,2023Dec22-2026Dec22.csv -o ai\bracket1.enriched.json
python ai/enrich_json.py -t lists/2026Dec.commanders.1.json -c data\TopDeck_gg\2026Sep21-Dec21.commanders.csv data\TopDeck_gg\8p,2023Dec22-2026Dec22.commanders.csv -o ai\commanders.bracket1.enriched.json
