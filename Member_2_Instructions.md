# CECS 427 — Member 2 Instructions

**Project:** The Bets You Never Hear About  
**Assigned to:** Jesus Santiago (@yusi)  
**Role:** Data Acquisition & Preprocessing  
**First checkpoint:** December 3, 2026  
**Final submission:** December 7, 2026, 11:59 p.m.

## Team assignments

| Member | Handle | Role |
|---|---|---|
| 1 | @Van_ish | Coordination & graph modeling |
| 2 | @yusi | Data acquisition & preprocessing |
| 3 | @kviruz27 | Official resource verification |
| 4 | @dave | Network metrics & clustering |
| 5 | @datonekiddo | Temporal analysis |
| 6 | @johongir | Solution & evaluation |
| 7 | @Kazuma | Literature, validation & robustness |

## Who starts?

Member 2 starts the data pipeline immediately. Member 3 can verify the source and inspect the original workbook in parallel, Member 7 can begin literature research, Member 1 can define the graph representation, and Member 6 can sketch the disclosure card and incentive model.

The combined, verified dataset is the dependency for the team's empirical analysis. Send the cleaned data first to Member 3 for auditing. After Member 3 verifies it, Members 1, 4, 5 and 7 can run their analyses on the same version.

## Your objective

Produce one reproducible, well-documented table of all betting recommendations in the original dataset. Preserve their outcomes and follow-up status so the team can compare the full set of settled bets with the subset of results explicitly reported to followers.

The team must be able to trace every cleaned record back to its original worksheet and Excel row.

## Step 1 — Obtain the source

- Download [SocialMediaBetTracker.xlsx](https://data.mendeley.com/public-files/datasets/jwwkwj9wpc/files/c8ce4741-27c6-42ee-8061-301e65b4c9dd/file_downloaded).
- Review the [dataset description](https://data.mendeley.com/datasets/jwwkwj9wpc/1).
- Save the original workbook unchanged as Data/raw/SocialMediaBetTracker.xlsx inside the Group Project folder.
- Record the source URL, download date, dataset version (if published), and workbook filename in the preprocessing notes.
- Inspect all worksheets, headers, row counts, and sample values. Confirm the expected five operators and five affiliates with Member 3 rather than guessing account types.

## Step 2 — Combine the worksheets

Use Python with pandas and openpyxl. Excel can be used to inspect the workbook and independently check counts.

Create a reproducible script named preprocess_bets.py. Read each qualifying account worksheet, map its actual headers to consistent column names, and append the records to one table. Document any skipped non-data rows or worksheets.

Count each original account-row that represents a distinct recommendation once. Multiple advertisements of the same listed pick are represented by the promotion-count field. Do not expand that row into repeated settled bets. Keep separate recommendations from different accounts even if they describe the same event. Investigate suspected duplicate rows with Member 3 before deciding whether they are duplicates.

## Step 3 — Standardize the data

These are the proposed output field names. Inspect the original workbook before finalizing their mapping.

| Column | Description |
|---|---|
| record_id | Stable unique ID derived from source worksheet and actual Excel row |
| account | Account name from worksheet |
| account_type | Operator or affiliate, verified against source |
| source_sheet | Original worksheet name |
| source_row | Original one-based Excel row number |
| bet_description | Original pick description |
| promotion_date_raw | Original date value |
| promotion_date | Standardized first advertisement date (YYYY-MM-DD), where valid |
| bet_type_raw | Original bet-type label |
| bet_type | Cleaned and standardized category |
| decimal_odds_raw | Original odds value |
| decimal_odds | Valid numeric decimal odds; otherwise missing |
| outcome_raw | Original outcome label |
| outcome | WIN, LOSS, VOID, UNRESOLVED, AMBIGUOUS or other documented category |
| update_raw | Original outcome-update field; preserve blank distinctly |
| update_status | YES, NO, PARTIAL, MISSING or UNKNOWN |
| promotion_count_raw | Original number of advertisements |
| promotion_count | Valid numeric promotion count, otherwise missing |
| eligible_settled | True only for unambiguous wins and losses |
| explicit_update | True only for YES; use with eligible_settled for main analysis |
| partial_or_explicit_update | True for YES or PARTIAL; use with eligible_settled for sensitivity |
| exclusion_reason | Explanation for exclusion from settled analysis, if applicable |

Keep the original values. Map spelling and formatting variants only when the source meaning is clear. Record the mapping in the data dictionary. Do not infer a missing outcome or assume a blank update means NO.

Flag invalid or missing odds separately. Only valid odds for eligible settled picks can support hypothetical return calculations. Missing odds, dates or promotion counts need not exclude otherwise valid settled picks from the primary win-rate analysis.

Do not interpret the first advertisement date as an outcome-update date.

## Step 4 — Create the analysis exports

Create the following files:

| File | Contents |
|---|---|
| Data/raw/SocialMediaBetTracker.xlsx | Unmodified source workbook |
| Data/preprocess_bets.py | Reproducible cleaning and export script |
| Data/cleaned/all_picks.csv | All genuine recommendation rows, including excluded and flagged records |
| Data/cleaned/settled_picks.csv | All eligible WIN/LOSS rows; includes both updated and other picks |
| Data/cleaned/explicit_updates.csv | Eligible settled records where update_status is YES |
| Data/cleaned/account_summary.csv | Row counts, settled wins/losses, explicit updated wins/losses, partial counts, exclusions and reporting rates by account |
| Data/preprocessing_notes.md | Source, data dictionary, cleaning decisions, label maps, exclusions, quality checks and instructions to run the script |

The primary analysis uses settled_picks.csv and explicit_updates.csv. The sensitivity analysis filters settled_picks.csv by partial_or_explicit_update. The graph team needs account, bet type, outcome, and update status. The temporal team also needs promotion date and valid odds.

## Step 5 — Validate before handoff

Reproduce the pilot results from the project plan:

| Check | Football Tips | FootyAccumulators |
|---|---:|---:|
| Settled wins | 29 | 11 |
| Settled losses | 96 | 86 |
| Settled total | 125 | 97 |
| Explicitly updated wins | 12 | 4 |
| Explicitly updated losses | 0 | 0 |
| Win rate across settled picks | 23.2% | 11.3% |
| Win rate among explicit updates | 100% | 100% |

These are previously reported pilot counts to verify. If your output disagrees, inspect source records, coding rules, and exclusions together with Member 3 before changing the data or reporting results.

Also check:

- Every record_id is unique and traceable to a real source row.
- All qualifying account worksheets are represented.
- Original recommendation row count equals eligible settled rows plus excluded recommendation rows.
- Explicit updates are a subset of settled picks in the explicit_updates export.
- Wins plus losses equal settled total for each account.
- Update counts cannot exceed the corresponding eligible outcome counts.
- Unknown or ambiguous labels are flagged and documented.
- Rates with no eligible denominator are marked undefined, not zero.
- Running the script again on the unchanged workbook reproduces the same output.

## Step 6 — Handoff

Send Member 3 (@kviruz27) the source workbook, script, cleaned CSVs, summary and notes. Ask them to independently verify the source, pilot counts, mappings, exclusions and odds.

After Member 3 confirms the dataset, share the verified version with Member 1 (@Van_ish), Member 4 (@dave), Member 5 (@datonekiddo) and Member 7 (@Kazuma). Member 6 (@johongir) will use their findings to evaluate the disclosure card and proposed solution.

Suggested team update:

> I have combined the account worksheets into a standardized dataset, preserved the original row references, and separated settled records from explicit updates. Member 3 can independently audit the pilot counts and exclusions. Once verified, the graph, network metrics, temporal and Bayesian analysis can all use the same dataset.

Only use that update after completing the described work.

## Step 7 — Your report and presentation responsibilities

Prepare the dataset and preprocessing section of the four-page report. Explain the source, historical scope, two account types, unit of analysis, inclusion criteria, update coding, and limitations. Include counts of retained and excluded recommendations once verified.

Prepare and present **Slide 3 — Dataset and Preprocessing**, with a concise visual showing the flow from the ten account worksheets to the standardized table, settled subset and explicit-update subset.

For your contribution document, log the actual work completed, dates, script or file versions, validation checks, and handoff to Member 3.

## Definition of done

- [ ] Original workbook obtained and preserved.
- [ ] All ten account worksheets inspected and combined.
- [ ] Source rows and raw labels retained.
- [ ] Cleaned data, subsets, account summary and reproducible script exported.
- [ ] Pilot counts and consistency checks completed.
- [ ] Preprocessing notes and data dictionary written.
- [ ] Files handed off to Member 3 and verification issues resolved.
- [ ] Verified dataset released for downstream analysis.
- [ ] Dataset report section and Slide 3 completed.
- [ ] Individual contribution recorded.

## Why your work matters

The team's graph comparisons, HITS rankings, Bayesian reporting probabilities, temporal results and disclosure evaluation all depend on consistent source data. Keeping the full settled record and explicit follow-up subset comparable makes it possible to reveal selective reporting without overstating what the historical data can establish.

Reference this document for future Member 2 work alongside The_Bets_You_Never_Hear_About_Final.md and CECS_427_Project_Reference.md.
