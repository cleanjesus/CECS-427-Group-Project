# Member 2: Report Section, Slide 3 and Contribution Log

Counts below come from dataset v0.1. Update them if Member 3's verification changes anything; rerunning `Data/make_slide3_figure.py` refreshes the figure automatically.

## Report section (page 2, "Notation / Model": Dataset and preprocessing)

**Dataset and preprocessing.** We use Houghton's public SocialMediaBetTracker workbook (Mendeley Data, V1). It records bets advertised on Twitter by five UK gambling operators (SkyBet, PaddyPower, Bet365, Coral and William Hill) and five gambling affiliates (FootyAccumulators, FootySuperTips, Winners Enclosure, My Racing Tips and Football Tips), with bets first advertised between September 16 and 29, 2019.

We combined the ten account worksheets into one table using a reproducible Python script. The unit of analysis is one advertised recommendation: a pick promoted several times counts once, and its number of promotions is recorded separately. Every record keeps its source worksheet and Excel row so it can be traced back to the original.

The table contains 3,905 recommendations. Of these, 3,558 are settled, meaning an unambiguous win or loss: 715 wins and 2,843 losses. We excluded 347 records from win-rate calculations: 292 unresolved by the end of the window, 42 void, 7 with mixed per-leg results and 6 with no outcome recorded.

A pick counts as an explicit update when the workbook records "Yes" for "Update on Bet Success". There are 168 such picks, 140 wins and 28 losses. Blank update fields are coded as missing rather than "No", and the two "Partial" updates are used only in a sensitivity check.

The cleaned data independently reproduces the pilot counts. Football Tips has 29 wins and 96 losses among settled picks, and all 12 of its explicit updates are wins.

The data has limits. It is a historical UK sample of ten accounts. It contains no information about followers' exposure or decisions, and it records only the date a bet was first advertised, not when its outcome was posted.

*(About 270 words. Trim the account list or the limitations sentence if page 2 runs long.)*

## Slide 3: Dataset and Preprocessing (Member 2 presents)

**Title:** Dataset and Preprocessing: from raw workbook to analysis-ready subsets

**Visual:** `Data/figures/slide3_pipeline.png`

![Slide 3 pipeline](Data/figures/slide3_pipeline.png)

**On-slide bullets (optional, keep to three):**
- Houghton's SocialMediaBetTracker: 10 UK accounts (5 operators, 5 affiliates), September 2019
- One row per advertised pick, traceable to its worksheet and Excel row
- Primary comparison: 3,558 settled picks against the 168 with an explicit Yes update

**Speaker notes (about 45 seconds):**
> Our data is Scott Houghton's public SocialMediaBetTracker: the bets ten UK Twitter accounts advertised over two weeks in 2019, five bookmakers and five tipster accounts. I combined the ten worksheets into one standardized table of 3,905 recommendations. Each row keeps its original sheet and row number, so anyone can trace it back. 3,558 of those bets were clearly won or lost; we set aside unresolved, void and mixed results. Only 168 of the settled bets got an explicit outcome update, and 140 of those were wins. We treated a blank update field as unknown, not as "no update", and our cleaned data reproduces the pilot example exactly: Football Tips, 29 wins and 96 losses, with all 12 updates being wins. This one verified table is what every analysis after this slide uses.

## Contribution log (for the group's member contribution document)

**Member 2: Jesus Santiago (@yusi), Data Acquisition & Preprocessing**

| Date | Work completed | Files / version |
|---|---|---|
| Dec 2, 2026 | Downloaded the source workbook from Mendeley Data; recorded its URL, version and SHA-256; stored it unmodified and read-only | `Data/raw/SocialMediaBetTracker.xlsx` |
| Dec 2, 2026 | Inspected all 12 worksheets, headers, row ranges and raw labels; confirmed account types against the authors' `Summaries` sheet | `Data/preprocessing_notes.md` sections 2 and 5 |
| Dec 2, 2026 | Wrote the reproducible cleaning script: combined the 10 account sheets, standardized labels, kept raw values and source rows, flagged quality issues and exported the subsets | `Data/preprocess_bets.py`, `Data/cleaned/*.csv` (v0.1) |
| Dec 2, 2026 | Built 13 validation checks. All pass, including exact reproduction of both pilot accounts, and reruns produce byte-identical outputs. | `Data/cleaned/MANIFEST.sha256` |
| Dec 2, 2026 | Wrote the preprocessing notes: data dictionary, label maps, exclusions, cross-check against the authors' totals, limitations and open items | `Data/preprocessing_notes.md` |
| Dec 2, 2026 | Drafted the report dataset section, the Slide 3 figure and speaker notes | `Member_2_Report_and_Slide.md`, `Data/make_slide3_figure.py` |
| _date_ | Sent the files to Member 3 (@kviruz27) for verification | `Member_2_Handoff.md` |
| _date_ | Resolved Member 3 feedback; tagged the verified version | v1.0 |
| _date_ | Released the verified dataset to Members 1, 4, 5 and 7 | |
| _date_ | Presented Slide 3 | |
