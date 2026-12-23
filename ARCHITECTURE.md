# Architecture: Groww SIP Discovery Engine

## Folder layout (keep exactly this on GitHub)

```
groww-sip-engine/
├── README.md              how to run and deploy
├── ARCHITECTURE.md        this file
├── engine.py              build step: labels the data, writes site/data.json
├── requirements.txt       pandas, openpyxl
├── vercel.json            serve the site/ folder
├── .gitignore             keeps data/ (raw reviews) out of GitHub
├── api/
│   └── classify.js        optional AI second opinion (serverless)
├── site/                  what the visitor sees
│   ├── index.html         the page (Home, Answers, Opportunities, Evidence, How it works)
│   ├── engine.js          the same rules as engine.py, runs in the browser
│   ├── data.json          computed numbers for the page
│   ├── research.json      survey, interviews, corrected examples
│   └── index_standalone.html   single-file copy with data inside (quick checks only)
└── outputs/
    └── engine_labels.csv  ids and labels only, no review text or names
```

## How data flows

```
 data/master.xlsx  (private, not in repo: 2,661 rows from Reddit, YouTube, App Store)
        |
        v
 engine.py  ---- 1 Gate: keep SIP-related, drop noise      (2,661 -> 546)
        |        2 Label: one main reason per row (A B C D E G S O)
        |        3 Stage and cues: journey stage, who, checking, help sought
        |        4 Rank: opportunity score = reach, severity, fit
        v
 site/data.json + outputs/engine_labels.csv
        |
        v
 site/index.html  <-- loads data.json, research.json, engine.js
        |
        |  "Try it now": visitor pastes a post
        |       |-- engine.js labels it in the browser (always works)
        |       '-- POST /api/classify  (optional)
        |              v
        |         api/classify.js -> Anthropic API -> quality gate
        |              (rejects labels outside the codebook and advice-like wording)
        |              v
        |         shown as "AI second opinion" only if it passes; else rules only
```

## Components

| Part | Job | Runs where |
|---|---|---|
| engine.py | Clean, gate, label, stage, rank the full dataset | Your laptop, once |
| engine.js | Same rules, for one pasted post | Visitor's browser |
| data.json | Numbers the page displays | Static file |
| research.json | Survey, interviews, corrected examples | Static file |
| index.html | Interface | Static file |
| classify.js | AI second opinion with a quality gate | Vercel serverless |
| engine_labels.csv | Proof of labels without exposing text | Static file |

## Rules built in
- No fund or stock recommendations, no investment advice, no fear or urgency wording.
- Rules always give the answer; AI only adds an opinion that passes the gate.
- Raw review text and reviewer names stay out of the public repo.

## Rebuild after changing rules
`python engine.py` then copy the new engine.js and data.json into site/.

## Known limits
- Golden set is 20 items, one labeller; 75% is tuned on the same items.
- AI step is untested until deployed with a key.
- Public posts show reasons, not who quietly stopped.
