# CECS 427 — The Bets You Never Hear About

Investigating selective reporting in online sports betting communities.

Sports betting accounts often post their wins but rarely follow up on their losses. This project compares each account's *complete* settled record with the *subset* it explicitly reports to followers, measures the gap, and evaluates a complete-record disclosure as a fix. It applies four course concepts: affiliation graphs, HITS, Bayes' rule and game theory.

**Course:** CECS 427, Dynamic Networks (Fall 2026)
**Deliverables:** four-page report, nine-slide presentation and member contribution document, due **Dec 7, 2026 at 11:59 p.m.**

> **Opening example:** Football Tips explicitly updated followers on 12 bets, and all 12 won. Its complete record is 29 wins and 96 losses, a 23.2% win rate. That 76.8-point gap is what the project measures across all ten accounts.

## Repository contents

```
.
├── README.md
├── The_Bets_You_Never_Hear_About_Final.md   Finalized project plan: questions, methods, roles, schedule
├── Report/
│   └── dataset_section.md                   Draft report text and Slide 3 content for the dataset
├── requirements.txt
└── Data/
    ├── raw/SocialMediaBetTracker.xlsx       Original workbook from Mendeley Data, unmodified
    ├── preprocess_bets.py                   Cleaning script; rebuilds everything in cleaned/
    ├── make_slide3_figure.py                Builds figures/slide3_pipeline.png
    ├── preprocessing_notes.md               Data dictionary, coding rules, exclusions, checks, limitations
    ├── cleaned/
    │   ├── all_picks.csv                    3,905 recommendations, including excluded rows
    │   ├── settled_picks.csv                3,558 settled wins and losses
    │   ├── explicit_updates.csv             168 settled picks with an explicit "Yes" update
    │   ├── account_summary.csv              Per-account counts and rates
    │   └── MANIFEST.sha256                  Output checksums for reproducibility
    └── figures/slide3_pipeline.png
```

## The dataset

The source is Houghton's [SocialMediaBetTracker](https://data.mendeley.com/datasets/jwwkwj9wpc/1) workbook, the data behind [Houghton & Moss (2023)](https://doi.org/10.1080/14459795.2022.2114527). It records bets advertised on Twitter by five UK gambling operators (SkyBet, PaddyPower, Bet365, Coral and William Hill) and five affiliates (FootyAccumulators, FootySuperTips, Winners Enclosure, My Racing Tips and Football Tips), first advertised between September 16 and 29, 2019.

| Stage | Count |
|---|---:|
| Recommendations, one row per advertised pick | 3,905 |
| Settled picks (wins and losses) | 3,558 (715 W / 2,843 L) |
| Excluded: unresolved, void, mixed-result or blank outcome | 347 |
| Settled picks with an explicit "Yes" update | 168 (140 W / 28 L) |

The coding rules that matter for every analysis:
- **Settled** means an unambiguous win or loss. Void, unresolved and mixed-result bets are excluded with a recorded reason, and no outcome is ever inferred.
- **Explicit update** means the workbook records "Yes". A blank update field is coded `MISSING`, not "No". The two "Partial" updates are used only in the sensitivity check.
- **Traceability:** every row keeps its source sheet and Excel row, so `record_id` `footballtips-r2` is row 2 of the Football Tips sheet.
- **Undefined rates are blank, not 0.** PaddyPower, Bet365 and William Hill have no recorded explicit updates, so their update-only win rates are undefined.

Full column definitions and every cleaning decision are in [`Data/preprocessing_notes.md`](Data/preprocessing_notes.md).

## Which file to use

| Analysis | Files and columns |
|---|---|
| Affiliation graphs and weighted degree | `settled_picks.csv` (complete graph) and `explicit_updates.csv` (follow-up graph), using `account`, `bet_type`, `outcome` |
| HITS | Same two graphs, with identical settings on each |
| Bayes' rule, P(W \| U) vs P(W) | `account_summary.csv`, or count directly from `settled_picks.csv` using `outcome` and `explicit_update` |
| Partial-update sensitivity | `settled_picks.csv` filtered on `partial_or_explicit_update` |
| Promotion-date cohorts and equal-stake returns | `settled_picks.csv`, using `promotion_date` and `decimal_odds` (valid on 3,552 settled rows) |
| Disclosure card and evaluation | `account_summary.csv` |

## Running the pipeline

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python Data/preprocess_bets.py      # rebuilds Data/cleaned/ and prints validation checks
.venv/bin/python Data/make_slide3_figure.py   # rebuilds the Slide 3 figure
```

The script prints PASS or FAIL for 13 checks, including exact reproduction of the pilot counts, and exits with an error if any check fails. Two runs on the unchanged workbook produce identical files, which you can confirm against `Data/cleaned/MANIFEST.sha256`.

## Status

The dataset is **v1.0 (verified)**, tagged [`v1.0`](https://github.com/cleanjesus/CECS-427-Group-Project/releases/tag/v1.0). The data audit is signed off and every item is resolved (section 11 of the preprocessing notes). Everyone should use this version for their final numbers.

One number to report carefully: FootyAccumulators is **11/97 (11.34%)** in our data, while the published study shows 10/97. A formula in the source workbook points at the wrong sheet for one winning bet (details in section 8 of the notes).

## Limitations

The data is a historical UK sample of ten accounts from 2019. It contains no information about followers' exposure, beliefs or decisions. It also records only the date a bet was first advertised, not when an update was posted, and a blank update field doesn't prove an update never happened. Findings should be presented as descriptive, not causal.
