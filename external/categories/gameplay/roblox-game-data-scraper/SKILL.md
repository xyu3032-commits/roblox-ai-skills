---
name: roblox-game-data-scraper
description: Scrape cards from public Trello boards of Roblox games, and extract structured data for items and redemption codes. Suitable for data organization of login-free public boards and JSON data preparation.
metadata:
  keywords: roblox, trello, public board, data scraping, game data, codes, items
---

> Translated from the original Chinese (MIT, kennyzir).

# Roblox Trello Game Data Scraper

This Skill only provides public Trello board scraping capabilities. It uses [resources/trello_scraper.py](resources/trello_scraper.py) to call the Trello Public API, reads lists and cards, and extracts items and redemption codes.

## Implemented Scope

- Fetch lists and cards of public Trello boards via board ID.
- Extract items from lists whose names contain `item`, `weapon`, `accessory`, or `equipment`.
- Extract redemption codes from lists whose names contain `code`, and determine Active/Expired status based on list names.
- Extract rarity, drop rate, partial attributes, obtain methods, and rewards from card descriptions and labels.
- Serialize extraction results into JSON.

Parsing adopts heuristic rules. When fields do not appear in the card, `None`, empty dictionaries, or `Unknown` will be returned. Do not fabricate missing values into facts.

## Unimplemented Boundaries

Discord, Reddit, Roblox in-game APIs, continuous monitoring, type file generation, and automatic deployment are currently not implemented. They are roadmap items only; do not claim to have scraped these sources, nor configure credentials or scheduled tasks for them.

## Prerequisites

- Python 3.8+
- `requests`
- A public Trello board ID accessible without login

Install dependencies:

```bash
python3 -m pip install requests
```

## Usage Workflow

1. Obtain `<board-id>` from the public board URL `https://trello.com/b/<board-id>/...`.
2. Instantiate `TrelloScraper` in Python and call `get_board_data(board_id)`.
3. Call `extract_items(board_data)` and `extract_codes(board_data)` respectively.
4. Retain original source URLs and scraping timestamps, and manually review the heuristic parsing results.

```python
import json
from resources.trello_scraper import TrelloScraper

scraper = TrelloScraper()
board_data = scraper.get_board_data("your-public-board-id")
output = {
    "items": [vars(item) for item in scraper.extract_items(board_data)],
    "codes": scraper.extract_codes(board_data),
}
print(json.dumps(output, ensure_ascii=False, indent=2))
```

Directly executing the script will run the example board at the bottom of the file and write `trello_data.json` to the current directory. General workflows should import `TrelloScraper`, explicitly providing their own board ID and output location.

## Output Fields

Item records include:

- `name`
- `category`
- `rarity`
- `drop_rate`
- `stats`
- `obtain_method`
- `description`

Redemption code records include:

- `code`
- `reward`
- `status`
- `notes`

## Errors and Data Boundaries

- Private, deleted, or non-existent boards will be terminated by `requests` HTTP errors.
- Changes in Trello card formats may reduce extraction completeness; original card content should be retained for review.
- Public access does not require an API Key. If private boards are used in the future, credentials can only be passed from the caller and must not be written into Skill files or the repository.

## Roadmap

Discord and Reddit scraping can only be added to the "Supported" scope after real clients, credential boundaries, rate-limiting handling, and offline testing are implemented. Prior to that, related data must be provided separately by the user with sources indicated.
