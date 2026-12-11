# LoL Esports 2026 Dashboard

![Dashboard Preview](assets/cover-image.png)

This work is an open data reuse of [the chain-cc data sets](https://chaincc.lol/free/data), developed as part of a coursework assignment at **Mines Saint-Étienne** in order to showcase a summary of League Of Legends Esport Tier 1 performances during the year 2026.

## Features

- Competition overview by league or international event
- League win rates, game duration, kills, gold difference, top picks, and top bans
- Team rosters with role, games played, KDA, and most-played champions
- Match series with game scores, sides, kills, gold at 15 minutes, bans, and picks
- Champion, team, competition, and role artwork

## Live Demo & Open Data Portal

- **Live Dashboard :** *[Click here to access the Github Pages website](https://caron-emse-fr.github.io/2026-LoL-pro-data-reuse/)*
- **Open Data Reuse Catalog :** *[Click here to access the official Reuse page on data.gouv.fr](https://www.data.gouv.fr/reuses/lol-esports-2026-dashboard-visualisation-interactive-des-ligues-et-equipes)*
## Run locally

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Serve the project from the repository root:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.

## Data pipeline

The raw and filtered CSV files are stored in `data_processing/`.

`data_processing/data-processor.py` uses pandas and jsonschema to:

- filter major 2026 competitions into the T1 CSV files
- normalize team and champion data
- generate validated JSON under `final_data/leagues/` and `final_data/teams/`
- rename team image assets

The processed JSON files are already included and are loaded directly by `index.html` with the browser Fetch API.

To regenerate the team JSON files:

```bash
python data_processing/data-processor.py
```

## Project structure

- `index.html` - interactive dashboard
- `data_processing/` - source CSV files and Python processing script
- `schemas/` - JSON schemas for league and team output
- `final_data/` - processed league and team JSON
- `assets/` - champion, team, competition, logo, and role images

## Data format

League and team files are validated with JSON Schema draft-07 before being written to `final_data/`.

## License & Attribution
Open Data Source: Match and player statistics are provided by [chaincc.lol](https://chaincc.lol/free/data) under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license.

Riot Games Disclaimer: This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.

## AI disclosure

Github Copilot has been used through this project in order to make the website showcase the data dynamically after it was given clear static examples. It was also used to ensure that the logic of the schemas and the python functions were correct. 