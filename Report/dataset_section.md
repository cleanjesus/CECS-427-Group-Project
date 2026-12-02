# Dataset Section: Report Text and Slide 3

Counts below come from dataset v0.1. If verification changes anything, update the numbers here and rerun `Data/make_slide3_figure.py` to refresh the figure.

## Report text (page 2, "Notation / Model": Dataset and preprocessing)

**Dataset and preprocessing.** We use Houghton's public SocialMediaBetTracker workbook (Mendeley Data, V1). It records bets advertised on Twitter by five UK gambling operators (SkyBet, PaddyPower, Bet365, Coral and William Hill) and five gambling affiliates (FootyAccumulators, FootySuperTips, Winners Enclosure, My Racing Tips and Football Tips), with bets first advertised between September 16 and 29, 2019.

We combined the ten account worksheets into one table using a reproducible Python script. The unit of analysis is one advertised recommendation: a pick promoted several times counts once, and its number of promotions is recorded separately. Every record keeps its source worksheet and Excel row so it can be traced back to the original.

The table contains 3,905 recommendations. Of these, 3,558 are settled, meaning an unambiguous win or loss: 715 wins and 2,843 losses. We excluded 347 records from win-rate calculations: 292 unresolved by the end of the window, 42 void, 7 with mixed per-leg results and 6 with no outcome recorded.

A pick counts as an explicit update when the workbook records "Yes" for "Update on Bet Success". There are 168 such picks, 140 wins and 28 losses. Blank update fields are coded as missing rather than "No", and the two "Partial" updates are used only in a sensitivity check.

The cleaned data independently reproduces the pilot counts. Football Tips has 29 wins and 96 losses among settled picks, and all 12 of its explicit updates are wins.

The data has limits. It is a historical UK sample of ten accounts. It contains no information about followers' exposure or decisions, and it records only the date a bet was first advertised, not when its outcome was posted.

*(About 270 words. Trim the account list or the limitations sentence if page 2 runs long.)*

## Slide 3: Dataset and Preprocessing

**Title:** Dataset and Preprocessing: from raw workbook to analysis-ready subsets

**Visual:** `Data/figures/slide3_pipeline.png`

![Slide 3 pipeline](../Data/figures/slide3_pipeline.png)

**On-slide bullets (optional, keep to three):**
- Houghton's SocialMediaBetTracker: 10 UK accounts (5 operators, 5 affiliates), September 2019
- One row per advertised pick, traceable to its worksheet and Excel row
- Primary comparison: 3,558 settled picks against the 168 with an explicit Yes update

**Speaker notes (about 45 seconds):**
> Our data is Scott Houghton's public SocialMediaBetTracker: the bets ten UK Twitter accounts advertised over two weeks in 2019, five bookmakers and five tipster accounts. We combined the ten worksheets into one standardized table of 3,905 recommendations. Each row keeps its original sheet and row number, so anyone can trace it back. 3,558 of those bets were clearly won or lost; we set aside unresolved, void and mixed results. Only 168 of the settled bets got an explicit outcome update, and 140 of those were wins. We treated a blank update field as unknown, not as "no update", and our cleaned data reproduces the pilot example exactly: Football Tips, 29 wins and 96 losses, with all 12 updates being wins. This one verified table is what every analysis after this slide uses.
