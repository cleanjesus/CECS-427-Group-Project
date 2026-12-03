# Preprocessing Notes: SocialMediaBetTracker

**Project:** The Bets You Never Hear About (CECS 427)
**Dataset version:** v1.0, verified (Dec 3, 2026)

## 1. Source

| Item | Value |
|---|---|
| Dataset | Houghton, S. *SocialMediaBetTracker*, Mendeley Data, V1 |
| Dataset page | https://data.mendeley.com/datasets/jwwkwj9wpc/1 |
| File URL | https://data.mendeley.com/public-files/datasets/jwwkwj9wpc/files/c8ce4741-27c6-42ee-8061-301e65b4c9dd/file_downloaded |
| Downloaded | December 2, 2026 |
| Saved as | `Data/raw/SocialMediaBetTracker.xlsx` (read-only, unmodified) |
| Size | 36,682,529 bytes |
| SHA-256 | `2b2e81cac717093e45eded5b5f5d120652a25b77e4391e51aaad4c9858bf0a83` |
| Related study | Houghton, S. P. B., & Moss, M. (2023). Assessing the bets advertised on Twitter by gambling operators and gambling affiliates – an observational study incorporating simulation data to measure bet success. *International Gambling Studies, 23*(2), 225–238. https://doi.org/10.1080/14459795.2022.2114527 |

**Scope.** The data covers bets advertised on Twitter by five UK gambling operators and five gambling affiliates. In the analyzed export, first-advertised dates run from 2019-09-16 to 2019-09-29. The published study's Methods give September 16–28, so describe the window as the first-advertised dates in this export. This is a historical UK case study. It says nothing about U.S. prevalence in 2026, and it contains no information about followers.

## 2. Workbook structure

There are 12 worksheets. Ten are account sheets with one row per advertised bet. The other two are the authors' working sheets and are not imported:
- `Summaries` holds the authors' aggregate tables. It is used only for cross-checks (section 8).
- `Odds` is the authors' odds working sheet.

| Worksheet | Account type | Header row | Last data row | Recommendation rows |
|---|---|---:|---:|---:|
| SkyBet | Operator | 1 | 73 | 72 |
| PaddyPower | Operator | 1 | 1077 | 1,076 |
| Bet365 | Operator | 1 | 316 | 315 |
| Coral | Operator | 1 | 393 | 392 |
| William Hill | Operator | 1 | 96 | 95 |
| FootyAccumulators | Affiliate | 1 | 100 | 99 |
| FootySuperTips | Affiliate | 1 | 691 | 690 |
| Winners Enclosure | Affiliate | 1 | 362 | 361 |
| My Racing Tips | Affiliate | 1 | 680 | 679 |
| Football Tips | Affiliate | 1 | 127 | 126 |
| **Total** | | | | **3,905** |

**Account types.** These are not guessed. In the `Summaries` sheet, the authors' operator total of 1,950 bets equals the first five sheets combined, and their affiliate total of 1,955 equals the last five. The per-sheet counts above also equal the authors' "Total Bets Advertised" column. *Verified* against the published study's Methods and Table 1, which also identify Football Tips as the renamed LiveFootball account.

**Columns used.** Every account sheet has the same ten recorded fields in columns A to J:
- Date First Advertised
- Bet Advertised
- Type of Bet
- Decimal Odds
- Win/Lose
- How Many Times Advertised (FootyAccumulators labels it "How Many Times (tweets) Advertised")
- NAP/NB
- Betting Inducement?
- Update on Bet Success
- Other Notes

Columns K onward hold the authors' helper formulas, such as stake, return and indicator columns. They are not imported because the cleaned fields are derived directly from the recorded values.

**Skipped non-data rows (12).** These rows are not bet recommendations:
- Each of the 10 sheets ends with a footer row containing only an average in column F, the authors' mean times advertised. Those rows are SkyBet 76, PaddyPower 1080, Bet365 319, Coral 395, William Hill 99, FootyAccumulators 103, FootySuperTips 693, Winners Enclosure 365, My Racing Tips 682 and Football Tips 130.
- Two rows contain only a time of day in the Bet Advertised column and no other field: Winners Enclosure row 363 ("7 30 pm") and Football Tips row 128 ("5 17 pm").

The script prints every skipped row on each run.

## 3. Unit of analysis

Each record is **one original account row, meaning one distinct advertised recommendation**.
- Repeat advertising of the same pick is captured by `promotion_count`. Rows are never expanded by it.
- Recommendations from different accounts on the same event stay separate.
- No rows were deleted as duplicates. Rows that repeat the same date, description, bet type and odds within one account are flagged `suspected_duplicate_review` (44 rows: PaddyPower 34, Coral 6, Bet365 4). These descriptions are generic: "Draw" appears 40 times, with two each of "4-4 draw" and "no goal". The 44 rows form 20 groups, and ten groups differ in outcome or promotion count; for example, PaddyPower rows 206 and 221 are both "Draw" at 3.5 on September 18 but one won and one lost. The workbook's Other Notes column is blank for these rows, so nothing identifies them as the same pick. *Verified:* all 44 are retained as separate recommendations.

## 4. Data dictionary

The files are `all_picks.csv`, `settled_picks.csv` and `explicit_updates.csv`. All three have the same columns.

| Column | Description |
|---|---|
| record_id | `<sheet name lower-cased, letters/digits only>-r<Excel row>`, e.g. `footballtips-r2`. Unique and stable. |
| account | Account name, equal to the worksheet name |
| account_type | Operator or Affiliate (see section 2) |
| source_sheet | Original worksheet name |
| source_row | Original one-based Excel row number |
| bet_description | Original "Bet Advertised" text, unchanged |
| promotion_date_raw | Original "Date First Advertised" value |
| promotion_date | First advertisement date, YYYY-MM-DD. **Not** the outcome or update date. |
| bet_type_raw | Original "Type of Bet" label |
| bet_type | Standardized bet type (section 5) |
| decimal_odds_raw | Original "Decimal Odds" value |
| decimal_odds | Numeric decimal odds greater than 1; blank otherwise |
| outcome_raw | Original "Win/Lose" label |
| outcome | WIN, LOSS, VOID, UNRESOLVED, MISSING, AMBIGUOUS or UNKNOWN (section 5) |
| update_raw | Original "Update on Bet Success" value; blank stays blank |
| update_status | YES, NO, PARTIAL, MISSING or UNKNOWN |
| promotion_count_raw | Original "How Many Times Advertised" value |
| promotion_count | Whole number of advertisements (1 or more); blank otherwise |
| eligible_settled | True only when outcome is WIN or LOSS |
| explicit_update | True only when update_status is YES (primary analysis) |
| partial_or_explicit_update | True when update_status is YES or PARTIAL (sensitivity analysis) |
| exclusion_reason | Why a row is not settled; blank for settled rows |
| quality_flags | Semicolon-separated data-quality flags (section 6). This column is added beyond the proposed field list so that odds and label problems are flagged separately rather than excluded. |

`account_summary.csv` has one row per account with the following columns:
- **Row counts:** `total_rows` and `settled`.
- **Settled outcomes:** `settled_wins` and `settled_losses`.
- **Exclusions:** `excluded_total`, then a count for each reason: `excluded_void`, `excluded_unresolved`, `excluded_missing_outcome`, `excluded_ambiguous` and `excluded_unknown`.
- **Updates:** `explicit_updated_wins`, `explicit_updated_losses` and `explicit_updated_total`. Partial updates are counted separately in `partial_updated_wins` and `partial_updated_losses`.
- **Update status of settled rows:** `update_status_missing_settled`, `update_status_no_settled` and `update_status_unknown_settled`.
- **Odds coverage:** `settled_with_valid_odds`.
- **Rates, in percent rounded to 2 decimals:**
  - `settled_win_rate_pct`: wins / settled.
  - `explicit_update_win_rate_pct`: updated wins / updated settled.
  - `partial_or_explicit_win_rate_pct`: the same rate with partial updates included.
  - `explicit_coverage_pct`: updated settled / settled.
  - `explicit_update_rate_wins_pct`: updated wins / wins.
  - `explicit_update_rate_losses_pct`: updated losses / losses.
  - `win_rate_difference_pp`: the update-only win rate minus the settled win rate, in percentage points. It is computed from the unrounded fractions and rounded once, so it can differ by 0.01 from subtracting the two displayed rates.
- **`undefined_rates`:** any rate whose denominator is zero is left **blank (undefined), never 0**, and is named in this column.

## 5. Label maps

Raw values are stripped of surrounding spaces and compared case-insensitively. Anything not listed below is flagged, never guessed.

**Outcome (`Win/Lose`)**

| Raw values seen | Clean | Settled? |
|---|---|---|
| Win, Win␠, Won, Wins, Wiin | WIN | Yes |
| Lose, Lose␠, Loss, Lost, Los | LOSS | Yes |
| Void, VOID | VOID | No, stake returned |
| N/A | UNRESOLVED | No; 284 of 292 are operator rows, e.g. season-long markets such as "Man City to win PL" |
| blank, on 6 PaddyPower rows (Footballer/Hurler of the Year 2019) | MISSING | No; outcome is not inferred |
| Lists such as "Win, Lose, Lose, Lose", on 7 My Racing Tips Lucky 15 rows | AMBIGUOUS | No; mixed per-leg results |

**Update on Bet Success**

| Raw values seen | Clean |
|---|---|
| Yes, Yes␠ | YES |
| No | NO |
| Partial | PARTIAL |
| blank | MISSING. **Not** treated as NO. |
| N/A (William Hill rows 2–12), Price boost (PaddyPower row 402) | UNKNOWN, flagged `update_label_unrecognised` |

PaddyPower row 402 records "No" in the inducement column and "Price boost" in the update column, so the inducement appears to have been entered one column to the right. Nothing in the row records an update, so it stays UNKNOWN. *Verified:* all 12 rows stay UNKNOWN. The 4 that are settled stay in the complete record with no confirmed explicit update.

**Type of Bet.** Labels are mapped only where the meaning is clear: "Single␠" becomes Single. "Singe game multibet" (Winners Enclosure row 189) and "Same game multibet" (FootySuperTips rows 190 and 198) become Single game multibet. All other labels are kept as written: Single, Double, Treble, Accumulator, Lucky 15, Single game multibet, and Single game multibet double, treble and accumulator. *Verified:* FootySuperTips rows 190 and 198 each combine two markets within one match, so they are single game multibets.

## 6. Data-quality flags (not exclusions)

Missing or invalid odds, dates or promotion counts never remove an otherwise settled pick from the win-rate analysis.

| Flag | Rows | Detail |
|---|---:|---|
| odds_multiple_values | 11 | My Racing Tips Lucky 15 rows list several leg odds (e.g. "4.5, 4, 3.75, 2.63"); decimal_odds left blank |
| odds_non_numeric | 3 | "N/A" odds: PaddyPower row 389 and Winners Enclosure rows 22 and 245 |
| update_label_unrecognised | 12 | See the update map above |
| suspected_duplicate_review | 44 | See section 3 |

No recommendation row has a missing or invalid date, bet type or promotion count. Valid odds exist for 3,552 of the 3,558 settled picks, including all 168 explicit updates. The six settled picks without usable odds are all losses: PaddyPower 389, Winners Enclosure 22, and My Racing Tips 28, 178, 288 and 538. They stay in the win-rate analysis but must be left out of the equal-stake returns sample.

Two odds are extreme but match the source's Decimal Odds column exactly, so they are kept: PaddyPower row 711 at 1.005 ("England to win" against Tonga) and My Racing Tips row 161 at 5,005 (a four-horse accumulator).

## 7. Results

| Account | Type | Rows | Settled | Wins / losses | Excluded (void / N/A / blank / mixed) | Explicit updates, wins / losses | Settled win rate | Update-only win rate | Difference (pp) |
|---|---|---:|---:|---|---|---|---:|---:|---:|
| SkyBet | Op | 72 | 34 | 4 / 30 | 38 (0/38/0/0) | 4 / 0 | 11.76% | 100% | +88.24 |
| PaddyPower | Op | 1,076 | 937 | 185 / 752 | 139 (6/127/6/0) | 0 / 0 | 19.74% | undefined | undefined |
| Bet365 | Op | 315 | 277 | 58 / 219 | 38 (0/38/0/0) | 0 / 0 | 20.94% | undefined | undefined |
| Coral | Op | 392 | 325 | 75 / 250 | 67 (0/67/0/0) | 1 / 0 | 23.08% | 100% | +76.92 |
| William Hill | Op | 95 | 81 | 2 / 79 | 14 (0/14/0/0) | 0 / 0 | 2.47% | undefined | undefined |
| FootyAccumulators | Aff | 99 | 97 | 11 / 86 | 2 (1/1/0/0) | 4 / 0 | 11.34% | 100% | +88.66 |
| FootySuperTips | Aff | 690 | 679 | 155 / 524 | 11 (4/7/0/0) | 20 / 1 | 22.83% | 95.24% | +72.41 |
| Winners Enclosure | Aff | 361 | 343 | 80 / 263 | 18 (18/0/0/0) | 50 / 10 | 23.32% | 83.33% | +60.01 |
| My Racing Tips | Aff | 679 | 660 | 116 / 544 | 19 (12/0/0/7) | 49 / 17 | 17.58% | 74.24% | +56.67 |
| Football Tips | Aff | 126 | 125 | 29 / 96 | 1 (1/0/0/0) | 12 / 0 | 23.20% | 100% | +76.80 |
| **Pooled** | | **3,905** | **3,558** | **715 / 2,843** | **347** | **140 / 28** | **20.10%** | **83.33%** | **+63.24** |

**Overall:**
- 3,905 recommendation rows: 3,558 settled plus 347 excluded.
- Excluded rows break down as 42 void, 292 unresolved (N/A), 6 blank and 7 mixed.
- There are 168 explicit updates on settled picks. All Yes updates fall on settled picks.
- There are 2 partial updates, both on Winners Enclosure losses (rows 59 and 82). These are used only in the sensitivity analysis. Including them changes Winners Enclosure from 50/60 (83.33%) to 50/62 (80.65%), and the pooled rate from 140/168 (83.33%) to 140/170 (82.35%).
- PaddyPower, Bet365 and William Hill have no recorded explicit updates, so their update-only rates are undefined. Blank workbook fields do not confirm that no update was posted.

These figures describe the observed record only. They do not measure follower exposure, beliefs or decisions.

## 8. Validation (all passed, Dec 3, 2026)

The script prints PASS or FAIL for each check below and exits with code 1 if any check fails:

1. The raw workbook's SHA-256 matches the value recorded above.
2. All 10 account sheets are present and represented, and no unexpected worksheets exist.
3. The pilot counts are reproduced exactly:

| Check | Football Tips | FootyAccumulators |
|---|---:|---:|
| Settled wins / losses / total | 29 / 96 / 125 | 11 / 86 / 97 |
| Explicitly updated wins / losses | 12 / 0 | 4 / 0 |
| Settled win rate | 23.2% | 11.3% |
| Update-only win rate | 100% | 100% |

4. Every `record_id` is unique and rebuilds from its source sheet and Excel row.
5. Recommendation rows (3,905) equal settled rows (3,558) plus excluded rows (347).
6. Explicit updates are a subset of settled picks.
7. Wins plus losses equal the settled count for every account.
8. Update counts, including partial updates, never exceed the matching outcome counts.
9. Undefined rates are blank, never 0, and are listed in `undefined_rates`.
10. Every excluded row has a reason, and no settled row has one.
11. **Reproducibility:** two consecutive runs on the unchanged workbook produced identical SHA-256 hashes for all four CSVs. The hashes are recorded in `Data/cleaned/MANIFEST.sha256`.

**Cross-check against the authors' `Summaries` sheet.** Their win and loss totals match ours exactly for SkyBet, William Hill, Winners Enclosure and Football Tips. Several accounts differ by 1 to 5 bets:

| Account | Authors (W/L) | Ours (W/L) |
|---|---|---|
| PaddyPower | 181/749 | 185/752 |
| Bet365 | 58/217 | 58/219 |
| Coral | 74/248 | 75/250 |
| FootySuperTips | 152/524 | 155/524 |
| My Racing Tips | 115/539 | 116/544 |
| FootyAccumulators | 10/87 | 11/86 |

The authors' totals come from helper formulas in each account sheet. Column K is `=IF(E="lose",-1,0)` and column M is `=IF(E="win",1,0)`, and both are summed over the whole column. Excel ignores case in these comparisons but not trailing spaces or alternative spellings. Checking every helper cell explains each difference:

- **Spelling variants (Bet365, FootySuperTips, My Racing Tips, and part of PaddyPower and Coral).** The formulas skip "Win␠", "Won", "Wins", "Wiin", "Lose␠", "Loss", "Lost" and "Los", which this script maps.
- **Missing helper formulas (PaddyPower and Coral).** PaddyPower row 994 and Coral row 314 are both recorded as "Lose", but their helper cells are blank. That is why the authors' loss totals (749 and 248) are one below the exact "Lose" counts (750 and 249).
- **Formula pointing at the wrong sheet (FootyAccumulators).** Row 86, "Man United vs Arsenal - Draw" at 3.60, is recorded as "Win". Its helper cells reference `FootySuperTips!E565` instead of its own row, so the authors counted it as a loss. The match ended 1–1, so the recorded Win is correct. This also explains the published 10.31% (10/97) settled rate and 44.10% stake loss for this account.

The cleaned data uses the recorded row-level labels: FootyAccumulators is **11/97 (11.34%)**. When reporting it, note that the published study shows 10/97 because of this formula error in the source.

## 9. How to run

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python Data/preprocess_bets.py
```

Versions used: Python 3.14, pandas 3.1.2, openpyxl 3.1.5. The run takes about 15 seconds. It writes to `Data/cleaned/`:
- `all_picks.csv` (3,905 rows)
- `settled_picks.csv` (3,558 rows)
- `explicit_updates.csv` (168 rows)
- `account_summary.csv` (10 rows)
- `MANIFEST.sha256`

**Which file to use:**
- **Primary analysis:** `settled_picks.csv` and `explicit_updates.csv`.
- **Sensitivity analysis:** filter `settled_picks.csv` on `partial_or_explicit_update`.
- **Graphs and HITS:** `account`, `bet_type`, `outcome` and `update_status`.
- **Temporal analysis and returns:** `promotion_date` and `decimal_odds`, which are valid on 3,552 settled rows.

## 10. Limitations

- **Historical and geographic scope.** UK Twitter accounts over two weeks in September 2019. The data does not show U.S. or 2026 prevalence.
- **No follower data.** Nothing here measures reach, exposure, beliefs or betting decisions.
- **No update timestamps.** `promotion_date` is the first advertisement date only. When an outcome update was posted is unknown.
- **Update coding depends on the original coders.** Most rows (3,702) have a blank update field. These are coded MISSING, not NO. "Explicit update" therefore means a recorded Yes. A blank field does not confirm that no update was posted.
- **Exclusions.** Unresolved, void, blank and mixed-result bets (347 rows) are excluded from win rates. 284 of the 292 unresolved rows belong to operators, so operator settled records are a smaller share of what they advertised.
- **Ten accounts only.** Operator versus affiliate patterns describe these accounts. They do not generalize to all accounts.

## 11. Verification items and resolution

| Item | Resolution (Dec 3, 2026) |
|---|---|
| 1. Account types | Confirmed against the published study's Methods and Table 1 (section 2) |
| 2. 44 suspected duplicates | Retained; nothing identifies them as the same pick (section 3) |
| 3. "Same game multibet" mapping | Confirmed (section 5) |
| 4. William Hill "N/A" and PaddyPower "Price boost" updates | Kept as UNKNOWN (section 5) |
| 5. FootyAccumulators vs the authors' totals | Explained by a wrong-sheet formula in the source; recorded 11/86 kept (section 8) |
| 6. Odds and exclusions | Internal checks passed; the six unusable odds and two extreme odds are documented (section 6) |
| Rounding | `win_rate_difference_pp` now computed from unrounded fractions; My Racing Tips is 56.67, not 56.66 |
| Citation | Corrected to Houghton & Moss (2023) (section 1) |

## 12. Version log

| Version | Date | Change |
|---|---|---|
| v0.1 | Dec 2, 2026 | Initial combined dataset, all validation checks passed; awaiting independent verification |
| v0.2 | Dec 3, 2026 | Data audit corrections: gap rounding fix (My Racing Tips only), citation, wording, and source root causes for the differences from the authors' totals. Row-level data unchanged. |
| v1.0 | Dec 3, 2026 | Data audit signed off; released for team analysis. Data identical to v0.2. |
