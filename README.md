# CECS 427 — The Bets You Never Hear About

Investigating selective reporting in online sports betting communities.

Sports betting accounts often post their wins but rarely follow up on their losses. This project compares an account's *complete* settled record against the *subset* it actually reports to followers, quantifies the distortion, and models a practical disclosure fix — using graph theory, HITS, Bayes' rule, and game theory from CECS 427.

**Course:** CECS 427 · Dynamic Networks (Fall 2026)  
**Team project:** 5 operators + 5 affiliates, UK Twitter, Sept 16–29, 2019 (Houghton’s SocialMediaBetTracker workbook)  
**Final deliverables:** 4-page report + 9-slide presentation + per-member contribution log — due **Dec 7, 2026, 11:59 p.m.**

> Pilot example: *Football Tips* explicitly updated 12 picks — all wins (100%). Its complete record is 29 wins / 96 losses (23.2%). The 76.8-point gap is what this project measures across all 10 accounts.

## What's in this repo

Only what the team needs to build, verify, and present the project. No personal dev files (`.venv/`, `.Rhistory`) are included.

```
.
├── README.md                                      ← you are here
├── INSTRUCTIONS.md                                Assignment (Canvas, Dec 1 → superseded by Dec 7)
├── CECS_427_Project_Reference.md                  Current requirements + lecture map (Canvas screenshots)
├── The_Bets_You_Never_Hear_About_Final.md         Team's finalized project plan
├── Member_2_Instructions.md                       Member 2 role spec (this task)
├── Member_2_Handoff.md                            Ready-to-send messages (Member 3 → team)
├── Member_2_Report_and_Slide.md                   Member 2 report text + Slide 3 notes + contribution log
└── Data/
    ├── raw/
    │   └── SocialMediaBetTracker.xlsx             Original Mendeley workbook, unmodified (read-only)
    ├── preprocess_bets.py                         Reproducible cleaning script (pandas + openpyxl)
    ├── make_slide3_figure.py                      Generates the Slide 3 pipeline figure
    ├── preprocessing_notes.md                     Data dictionary, label maps, exclusions, checks, limits
    ├── cleaned/                                   Analysis exports
    │   ├── all_picks.csv                          3,905 recommendations (settled + excluded)
    │   ├── settled_picks.csv                      3,558 eligible WIN/LOSS picks
    │   ├── explicit_updates.csv                   168 picks with update = Yes
    │   ├── account_summary.csv                    Per-account counts, rates, coverage
    │   └── MANIFEST.sha256                        Checksums (reruns must match)
    └── figures/
        └── slide3_pipeline.png                    Slide 3 visual (regenerate with make_slide3_figure.py)
```

## Member 2 — Data Acquisition & Preprocessing (this repo's foundation)

Member 2's job is to turn the raw workbook into one traceable, analysis-ready table that never claims more than it can see.

**Unit of analysis:** one original account row = one advertised recommendation. Repeat ads are counted via `promotion_count`, not by duplicating rows. Every record keeps `source_sheet` + `source_row` (`record_id = <slug>-r<row>`).

**Coding rules that matter:**
- *Settled* = unambiguous WIN or LOSS only. VOID, N/A (unresolved), blank, and mixed-result rows are excluded with a reason — never inferred.
- *Explicit update* = `Update on Bet Success = Yes` only. Blank = **MISSING**, never “No.”
- Two “Partial” updates (both Winners Enclosure losses) are excluded from the primary rate and used only for the sensitivity check.
- Missing/invalid odds, dates, or counts are flagged in `quality_flags` — they do **not** drop a settled pick.
- Rates with a zero denominator are **blank / undefined**, never `0` (e.g. PaddyPower / Bet365 / William Hill have no explicit updates).

**Key totals (v0.1, all 13 built-in checks pass):**
- 3,905 recommendations → 3,558 settled (715 W / 2,843 L) + 347 excluded
- 168 explicit updates: 140 wins / 28 losses
- Overall win rate: 20.1% settled vs 83.3% among explicit updates
- Pilot check exact: Football Tips 29/96 + 12/0; FootyAccumulators 11/86 + 4/0

Full dictionary, maps, and cross-check vs. the authors’ `Summaries` sheet: [`Data/preprocessing_notes.md`](Data/preprocessing_notes.md)

## How to run the pipeline

```bash
# from this folder
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python Data/preprocess_bets.py
# → writes Data/cleaned/*.csv + MANIFEST.sha256, prints PASS/FAIL (exit 1 on failure)

.venv/bin/python Data/make_slide3_figure.py
# → regenerates Data/figures/slide3_pipeline.png
```

Two runs on the unchanged workbook must produce byte-identical hashes in `Data/cleaned/MANIFEST.sha256`. If a pilot count ever disagrees, stop and review with Member 3 — don't tune the rules to fit.

## Team workflow & handoff

1. **Member 2** (this repo) → sends `Data/` to **Member 3** (@kviruz27) for independent verification of source, account types, pilot counts, maps, exclusions, and odds.
2. After Member 3 signs off, tag **v1.0 verified** and release to:
   - **Member 1** @Van_ish — graphs
   - **Member 4** @dave — degree + HITS
   - **Member 5** @datonekiddo — dates + odds returns
   - **Member 7** @Kazuma — Bayes + partial-update sensitivity
   - **Member 6** @johongir — disclosure card + game theory (uses `account_summary.csv`)
3. Everyone analyzes the *same* verified CSVs. See [`Member_2_Handoff.md`](Member_2_Handoff.md) for ready-to-send messages.

## Project plan (the 4 analyses)

| Concept | Question | Member |
|---|---|---|
| Affiliation graphs (2 weighted bipartite) | What’s promoted vs. disclosed? | 1 + 4 |
| HITS (hub=account, authority=category) | Does disclosure change category prominence? | 4 |
| Bayes’ rule (P(W\|U) vs P(W)) | How much do updates inflate apparent success? | 7 |
| Game theory (promoter vs platform) | When would enforcement be a best response? | 6 |
| Temporal + equal-stake returns | Do cohorts / odds change the picture? | 5 |

Proposed solution: a standardized **complete-record disclosure card** (settled picks, W/L, win rate, coverage, update-only rate, gap in pp) — evaluated by how many outcomes/losses become visible (Member 6).

See [`The_Bets_You_Never_Hear_About_Final.md`](The_Bets_You_Never_Hear_About_Final.md) for the full plan, and [`CECS_427_Project_Reference.md`](CECS_427_Project_Reference.md) as the final requirements safety check.

## Limits (don't overclaim)

Historical UK data (2019), 10 accounts only. No follower exposure/beliefs/decisions, no update timestamps (`promotion_date` = first ad date only), and blank update fields don’t prove “no update.” Everything here is descriptive — a basis for disclosure, not a causal claim about followers.
