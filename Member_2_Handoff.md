# Member 2 Handoff Messages

## 1. To Member 3 (@kviruz27): send now

> Hi @kviruz27, the combined dataset (v0.1) is ready for your independent verification. Files are in `Group Project/Data/`:
>
> - `raw/SocialMediaBetTracker.xlsx`: the unmodified Mendeley workbook (SHA-256 `2b2e81ca…0a83`, downloaded Dec 2)
> - `preprocess_bets.py`: the reproducible cleaning script. Run it with `.venv/bin/python Data/preprocess_bets.py` from the Group Project folder.
> - `cleaned/all_picks.csv` (3,905 rows), `settled_picks.csv` (3,558), `explicit_updates.csv` (168), `account_summary.csv` (10)
> - `preprocessing_notes.md`: source, data dictionary, label maps, exclusions, validation and limitations
>
> Both pilot accounts reproduce exactly: Football Tips 29/96 with 12/0 updated, and FootyAccumulators 11/86 with 4/0 updated. All consistency checks pass, and reruns produce identical files.
>
> Could you independently verify the source metadata, account types, pilot counts, label mappings, exclusions and odds? I listed six open items in section 11 of the notes:
> 1. Account types
> 2. 44 possible duplicate "Draw" rows
> 3. Mapping "Same game multibet" to Single game multibet
> 4. William Hill "N/A" and PaddyPower "Price boost" in the update column
> 5. FootyAccumulators not matching the authors' Summaries sheet (10/87 vs our 11/86)
> 6. Spot-checks of odds and exclusions
>
> Once you confirm, I'll tag the version as verified and release it to the team.

## 2. Release to the team: send only after Member 3 confirms

> I have combined the account worksheets into a standardized dataset, preserved the original row references, and separated settled records from explicit updates. Member 3 has independently audited the pilot counts and exclusions, and the verified version is v1.0. @Van_ish, @dave, @datonekiddo and @Kazuma, the graph, network metrics, temporal and Bayesian analyses can all use the same files in `Group Project/Data/cleaned/`:
> - **Primary analysis:** `settled_picks.csv` and `explicit_updates.csv`.
> - **Partial-update sensitivity:** filter `settled_picks.csv` on `partial_or_explicit_update`.
> - **Per-account counts and rates:** `account_summary.csv`, which @johongir can also use for the disclosure card.
>
> Column definitions are in `Data/preprocessing_notes.md`.

## 3. After Member 3 feedback (checklist)

- [ ] Apply any agreed changes in `preprocess_bets.py`, rerun it and confirm all checks still PASS.
- [ ] Update the open items and version log in `preprocessing_notes.md` (v1.0, verified by Member 3, date).
- [ ] Update the counts in `Member_2_Report_and_Slide.md` if anything changed.
- [ ] Send the release message above.
