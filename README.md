# Groww SIP Discovery Engine

A rules-based engine that reads public reviews and comments about SIPs and gives each one a main failure label. It powers a small dashboard on where first-year SIPs break.
Independent academic project. Not affiliated with Groww.

## How it works
1. Merge Reddit, YouTube and App Store text into one master sheet.
2. Drop duplicates and very short rows. Keep rows about SIPs in an investing context (drinks, phone SIP and other noise are dropped).
3. Give each row one label by fixed rules in priority order: A payment failed, S support, B skip or cancel, C money tight, D loss fear, G confusion, E moving money, O other.
4. Compare with a human-labelled set. First rules 11 of 20 (55%). Corrected rules 15 of 20 (75%, tuned on the same items, so optimistic).

## What is in the page
Tabs: Overview, Answers (the nine discovery questions with evidence counts), Opportunities (reach x severity x fit, editable), Try it (paste any post), How it works.
`site/engine.js` is generated from `engine.py`, so the page and the script give the same labels.

## Optional AI second opinion
`api/classify.js` is a Vercel function that asks Claude for a second label. Set `ANTHROPIC_API_KEY` in Vercel project settings. Answers outside the codebook or with advice wording are rejected, and the page falls back to rules. Without the key the page works in rules mode.

## Run it
    pip install -r requirements.txt
    # put your merged export at data/master.xlsx (sheet "Master": master_id, platform, date, text, dup_text, chars, ...)
    python3 engine.py
This writes `outputs/engine_labels.csv` and `site/data.json`.

## View the dashboard
Open `site/` through any static server, for example `python3 -m http.server -d site`.

## Deploy on Vercel
Import this repo in Vercel. Framework: Other. No build command. `vercel.json` serves `site/` and keeps `api/` as functions.

## Data
Raw review and comment text is not stored in this repo. Only ids, platform and labels are in `outputs/`.
## Limits
Public posts lean towards complaints and advice. Many Reddit and YouTube rows are not about Groww; the dashboard has a Mentions Groww tab. Counts are directional. The match rate rests on 20 items.
