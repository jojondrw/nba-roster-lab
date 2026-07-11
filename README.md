# NBA Roster Lab

Grouping NBA players (2000-2026) into playing-style archetypes with k-means clustering, then using those archetypes to find similar players, diagnose team rosters, build custom rosters, and track how the league has changed.

Traditional positions (PG, SG, SF, PF, C) no longer describe how players actually play. A center might shoot threes, a guard might defend like a big. This project lets the data define the roles instead, and builds four tools on top of them.

## What it does

**Player Explorer.** Pick a player and see their archetype plus their statistical twins, other players with a near-identical style. The clustering uses playing style and not quality, so a star's twins include cheaper players who play the same way. That is the whole point of the feature.

**Team Doctor.** Diagnose a team in two ways. *Missing pieces* compares a roster's archetype mix to the winning teams of that era and flags what it lacks. *Upgrade targets* compares each position's best player to the elite level and flags where a better player would help most. Both suggest real players to target.

**Roster Builder.** Assemble a custom roster (starters plus bench), then audit it against recent winning teams: a total Win Shares score, a composition comparison, and the weak spots with players to add.

**League Trends.** Track each archetype's share of the league from 2000 to 2026. The 3-Point Specialist share nearly tripled while the old-school Energy Big collapsed.

## How it works

- Data comes from Basketball Reference (Kaggle: `sumitrodatta/nba-aba-baa-stats`). Two files are used, per-game stats and advanced stats, merged on player and season.
- Clustering uses eight rate-based style features: three-point attempt rate, assist %, offensive and defensive rebound %, usage, steals %, blocks %, and turnovers %. Quality metrics like win shares are deliberately left out so the clusters capture how a player plays, not how good they are.
- k = 7 was chosen for interpretability. The elbow and silhouette gave no sharp answer because playing style is a continuum, so the clusters were validated by checking that they hold recognizable players (rim protectors land with Gobert, creators with Luka).
- A player can carry a secondary archetype when they sit between two clusters, for example Jokic reading as both Scoring Big and Primary Creator.

## Two front-ends

- A Streamlit app (`src/app.py`) for the full analysis, quickest to run.
- A custom static web front-end (`web/`) in an NBA-broadcast style: transparent player-cutout photos and team logos from the official NBA CDN, and a Chart.js trends chart. It reads precomputed JSON, so the machine learning stays in Python.

## Structure

```
nba-analysis/
  data/                raw CSVs from Kaggle (not committed)
  notebook/            exploration notebook
  src/
    data_ingestion.py  read the raw files
    preprocessing.py   clean, filter, scale
    clustering.py      k-means and archetype assignment
    analysis.py        twins and team doctor logic
    main_pipeline.py   runs the pipeline, writes artifacts
    export_web.py      writes the JSON the web front-end reads
    app.py             Streamlit app
    artifacts/         precomputed outputs the apps read
  web/                 static HTML/CSS/JS front-end
  requirements.txt
```

## Run it

Streamlit app:

```
pip install -r requirements.txt
cd src
python main_pipeline.py     # builds the artifacts
streamlit run app.py        # launches the app
```

Web front-end:

```
cd web
python -m http.server 8000  # then open http://localhost:8000
```

The apps read only from precomputed files, so they run without the raw data. To rebuild everything from scratch, download the dataset from Kaggle into `data/`, then run `python src/main_pipeline.py` followed by `python src/export_web.py`.
