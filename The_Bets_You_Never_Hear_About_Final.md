# The Bets You Never Hear About

**CECS 427 · Final team project plan**  
**Investigating selective reporting in online sports betting communities**

## 1. Our pitch

Imagine following a sports betting account that posts twelve winning results. How reliable would you think its recommendations are?

In our dataset, Football Tips explicitly updated followers about twelve settled bets. All twelve won. Across its complete record of 125 settled picks, however, only 29 won and 96 lost.

| Football Tips | Result |
|---|---:|
| Complete record | 29 wins, 96 losses |
| Explicitly updated results | 12 wins, 0 losses |
| Complete-record win rate | 23.2% |
| Update-only win rate | 100% |
| Difference | 76.8 percentage points |

Both views come from the same account and study period. The difference illustrates how individually accurate success stories can give an incomplete impression when losing outcomes receive less attention.

We want to understand how widespread this pattern is across the observed betting accounts, how it changes the information represented in their promotion network, and how a complete performance disclosure could address it.

## 2. Why this problem matters

Social media accounts can advertise betting recommendations to audiences and decide whether to follow up on their outcomes. When wins are disproportionately reported, people who see those results have an incomplete basis for making financial decisions. This matters to college-age audiences in the United States, including our peers at CSULB, because gambling-related financial harm is a serious concern.

Our team will use recent, credible U.S. research to establish the contemporary relevance of online sports betting and gambling harms. The historical UK dataset provides an observable case study of selective reporting. It does not establish the prevalence of this behavior in the United States in 2026 or show how individual followers acted.

**Thesis:** Selective outcome reporting can systematically distort the apparent performance of sports betting accounts. Comparing the complete promotion network with its disclosed outcomes can quantify that distortion and inform a practical transparency intervention.

## 3. Research questions

1. How much do accounts' reported win rates differ from their complete settled records?
2. Which accounts and betting categories become disproportionately prominent when only explicitly disclosed outcomes are represented?
3. How could a standardized complete-record disclosure and reporting incentives reduce this information distortion?

## 4. Dataset and evidence

Use Scott Houghton's public SocialMediaBetTracker workbook covering five UK gambling operators and five gambling affiliates over two weeks in September 2019.

- [Download the workbook](https://data.mendeley.com/public-files/datasets/jwwkwj9wpc/files/c8ce4741-27c6-42ee-8061-301e65b4c9dd/file_downloaded)
- [Dataset description](https://data.mendeley.com/datasets/jwwkwj9wpc/1)
- [Published observational study by Houghton and McNeil](https://nrl.northumbria.ac.uk/id/eprint/49952/8/Assessing%20the%20bets%20advertised%20on%20Twitter%20by%20gambling%20operators%20and%20gambling%20affiliates%20an%20observational%20study%20incorporating%20simulation%20data%20to.pdf)
- [WHO overview of gambling harms](https://www.who.int/news-room/fact-sheets/detail/gambling)

Available fields include account worksheet, bet description, first promotion date, bet type, decimal odds, outcome, number of promotions and whether followers received an outcome update.

The earlier pilot analysis recorded the following counts. Independently reproduce them before proceeding.

| Measure | Football Tips | FootyAccumulators |
|---|---:|---:|
| Wins / losses | 29 / 96 | 11 / 86 |
| Complete-record win rate | 23.2% | 11.3% |
| Explicitly updated wins / losses | 12 / 0 | 4 / 0 |
| Update-only win rate | 100% (12/12) | 100% (4/4) |

The published study already identifies selective reporting. Our contribution is to quantify account-level reporting distortion, investigate its network-wide representation using course methods, and demonstrate a complete-record disclosure.

## 5. Course concepts and what each contributes

### A. Graph theory and affiliation networks

**Question:** Which information is promoted, and which information is subsequently disclosed?

Create two weighted bipartite graphs using the same node sets:

- Accounts are one group of nodes.
- Shared categories, defined by cleaned bet type and outcome (win or loss), are the other group.
- An edge connects an account with a category when it has qualifying picks in that category. Its weight is the number of distinct qualifying account-rows.
- The complete-record graph includes all eligible settled picks. The follow-up graph includes only explicitly updated settled picks.

Use the graph representation, degree calculations and visualization methods from Graph Analysis and the affiliation networks lecture. Compute weighted degree by account and category, and the proportion of each original edge weight retained in the follow-up graph. Preserve isolated nodes for comparison. Repeat with promotion counts as weights as a sensitivity check if valid.

**Deliverable:** Two comparable network visualizations and a table of reporting coverage by account and category.

**Why it matters:** The graphs show which parts of the original information network become underrepresented when results are selectively disclosed. Shared category nodes allow comparisons across accounts.

### B. HITS (hubs and authorities)

**Question:** Does selective reporting change which categories are prominent across the network?

Adapt the iterative HITS process already implemented in Web Link Analysis (web.py). Accounts serve as hubs and bet-type/outcome categories as authorities. With edge weight w(i,j), calculate:

- Authority(j) = sum over accounts i of w(i,j) × Hub(i).
- Hub(i) = sum over categories j of w(i,j) × Authority(j).

Initialize scores equally, update authority scores, normalize by their sum, update hub scores, normalize again, and repeat until scores stabilize or a common iteration limit is reached. Apply identical settings to both graphs. Compare authority scores and ranks on the same category set. Record zero-weight or isolated nodes and skip HITS if the follow-up graph has no edges.

Compare the results with ordinary weighted-degree rankings. If HITS adds a distinct finding, explain which category ranks differently and why shared connections contribute to that result. If it provides essentially the same information, report that finding briefly and prioritize the simpler metrics.

**Deliverable:** A before/after authority score comparison, with the count-based baseline.

**Why it matters:** HITS tests whether selective reporting changes network-level prominence beyond the raw number of reported picks. Scores describe the observed affiliation network, whose nodes are accounts and categories. Actual follower reach and influence require additional data.

### C. Bayes' rule and public signals

**Question:** How does selective reporting change the apparent probability of success?

From the Information Cascades lecture, apply conditional probability and Bayes' rule to real outcomes. Let W = win, L = loss and U = explicit update.

- P(W) = wins / settled picks
- P(U | W) = updated wins / wins
- P(U | L) = updated losses / losses
- P(U) = updated settled picks / settled picks
- P(W | U) = P(U | W) × P(W) / P(U)

Football Tips example:

- P(W) = 29/125 = 23.2%.
- P(U | W) = 12/29 = 41.4%.
- P(U | L) = 0/96 = 0%.
- P(U) = 12/125 = 9.6%.
- P(W | U) = (12/29 × 29/125) / (12/125) = 100%.

Calculate the same measures for all ten accounts, including the difference P(W | U) − P(W) in percentage points. Report denominators and mark undefined probabilities where no eligible records or updates exist.

**Deliverable:** An account-level comparison chart, conditional probability table and one worked example showing the lecture's Bayes calculation.

**Why it matters:** This quantifies how selective public signals change the distribution of outcomes represented in follow-up messages. The dataset does not measure follower beliefs, actual exposure or sequential decisions. We can discuss information cascades as motivation and future work.

### D. Game theory and reporting incentives

**Question:** Under what incentive conditions might a platform encourage complete reporting?

Use a two-player game from the Game Theory lecture. The betting promoter chooses selective or complete reporting. The platform chooses voluntary disclosure or enforced complete disclosure.

Define illustrative incremental payoffs:

- G = promoter's assumed net gain from selective reporting relative to complete reporting.
- F = expected cost of violating an enforced disclosure rule (probability of detection × consequence).
- H = platform's assumed benefit from complete reporting.
- D = platform's assumed cost of selective reporting when it goes unaddressed.
- B = platform's assumed benefit from detecting and addressing selective reporting.
- C = platform's expected enforcement cost.

Use a simple payoff matrix, writing promoter payoff first and platform payoff second. Baseline promoter payoff for complete reporting is zero.

| Promoter strategy | Voluntary disclosure | Enforced disclosure |
|---|---|---|
| Selective | (G, −D) | (G − F, −D + B − C) |
| Complete | (0, H) | (0, H − C) |

Under enforcement, complete reporting is a best response when F ≥ G. If a promoter reports selectively, enforcement is a platform best response when B ≥ C. Calculate both players' best responses and any pure-strategy Nash equilibria for an illustrative example (G=2, F=3, H=3, D=2, B=2, C=1). Then vary the enforcement cost and expected consequence. Also use the dynamic-game lecture to let the platform commit to a disclosure rule first, then calculate the promoter's best response. Compare the platform payoff under voluntary disclosure (−D when G > 0) with its payoff under effective committed enforcement (H − C when F > G). This addresses why a credible commitment to reporting could be valuable even when ongoing enforcement has a cost.

**Deliverable:** One payoff matrix and a best-response analysis with a sensitivity comparison.

**Why it matters:** It connects the transparency proposal to strategic incentives. The parameters are assumptions for a course model, not estimated financial payoffs or evidence of actual platform motives.

## 6. Analysis workflow

1. **Clean the workbook.** Combine ten worksheets into one table, preserving account type, source worksheet and row ID. Standardize unambiguous labels. Count each account-row once. Exclude ambiguous mixed, void or unresolved outcomes and document all exclusions.
2. **Audit the data.** Reproduce the two pilot examples. Use explicit Yes as the primary follow-up definition. Preserve No, blank and Partial separately. Repeat with partial updates included.
3. **Compute the core results.** Calculate settled counts, win rates, win/loss follow-up probabilities, overall coverage and percentage-point distortion for every account. With only ten accounts, describe operator versus affiliate patterns without generalizing to all accounts.
4. **Build and analyze the graphs.** Produce the complete and follow-up weighted affiliation graphs. Compare coverage and category prominence using weighted degree and HITS.
5. **Examine time patterns.** Group bets by their first advertised date and compare complete with updated records across those dates. Actual follow-up timestamps are unavailable.
6. **Add financial context.** Where decimal odds are valid and outcomes unambiguous, calculate hypothetical one-unit returns. A win returns odds minus one unit in net profit, while a loss costs one unit. Compare aggregate net return and sample counts for all eligible picks and explicitly updated picks. These are hypothetical returns under equal stakes, not observed follower losses.
7. **Evaluate the solution.** Reconstruct complete-record disclosure cards for the accounts. Compare how many settled outcomes and losses become visible relative to update-only reporting, and show the difference in apparent win rate and financial context where calculable. Use the game theory model to discuss implementation incentives.

## 7. Proposed solution

A standardized performance disclosure card accompanying betting promotions could give followers access to the complete settled record and its reporting period.

**Illustrative card — Football Tips**

| Measure | Value |
|---|---:|
| Settled picks | 125 |
| Wins / losses | 29 / 96 |
| Complete-record win rate | 23.2% |
| Explicit updates | 12 (9.6% of settled picks) |
| Update-only win rate | 100% |
| Difference | +76.8 percentage points |

Include equal-stake return information if the odds support a reliable calculation. A platform or independent archive would need reliable capture of all original promotions and outcome verification. In practice, the card should disclose data coverage, protect user privacy and avoid encouraging people to gamble.

**Evaluation:** Compare update-only and complete-disclosure views for every account. Quantify recovered outcomes, recovered losses and the reduction in the difference between the displayed and complete-record win rate. This evaluates completeness of information; observing changes in trust, gambling decisions or financial harm would require later user research.

## 8. Team responsibilities

Keep the seven member numbers and roles the team already agreed upon. Each member owns their analysis, written contribution, supporting visual or table, and presentation contribution.

| Member and existing role | Responsibilities and handoff |
|---|---|
| **1 — Coordination & graph modeling** | Coordinate integration and submission. Build both weighted affiliation graphs from the verified table and provide their definitions and graph files to Members 4 and 6. |
| **2 — Data acquisition & preprocessing** | Combine the ten worksheets, clean labels, retain row IDs, dates and odds; provide the combined table to Member 3. |
| **3 — Official resource verification** | Validate source metadata and data dictionary, audit the pilot counts, verify exclusions and odds, and release the verified table to Members 1, 4, 5 and 7. |
| **4 — Network metrics & clustering** | Compute weighted degrees and coverage, implement HITS using the course assignment, compare authority rankings against counts, and provide results and graphics to Members 1 and 6. |
| **5 — Temporal analysis** | Analyze the promotion-date cohorts and calculate equal-stake return comparisons where feasible. Produce an appropriately labeled chart and provide findings to Member 6. |
| **6 — Solution & evaluation** | Design the disclosure card, evaluate recovered information across accounts, and complete the game theory payoff and best-response analysis using explicitly assumed parameters. |
| **7 — Literature, validation & robustness** | Establish contemporary U.S. and college-age relevance with credible literature, summarize prior work, perform the Bayesian analysis, reproduce pilot results independently and test sensitivity to partial updates. |

## 9. Deliverables and milestones

**Four-page written report**

- Page 1 — Abstract, motivation, problem statement and literature.
- Page 2 — Dataset, notation, affiliation graph, HITS, Bayes and game theory models.
- Page 3 — Main empirical findings, visual comparison and proposed disclosure.
- Page 4 — Solution evaluation, limitations, conclusion, future work and references.

**Presentation — maximum nine slides**

| Slide | Topic | Presenter(s) |
|---|---|---|
| 1 | Opening example and why this problem matters | 7 |
| 2 | Research question, thesis and scope | 1 |
| 3 | Dataset and preprocessing | 2 |
| 4 | Coding verification and affiliation network model | 3, 1 |
| 5 | Graph metrics and HITS comparison | 4 |
| 6 | Bayesian findings, promotion-date patterns and financial context | 5 |
| 7 | Proposed disclosure card and incentive model | 6 |
| 8 | Evaluation of complete disclosure | 6 |
| 9 | Conclusions, limitations and future work | 7 |

**Schedule**

- Dec 3 — Data validation and core calculations.
- Dec 4 — Individual analysis, writing and visuals.
- Dec 5 — Assemble the report and presentation.
- Dec 6 — Review results, rehearse and finalize the member contribution document.
- Dec 7 — Submit final deliverables by 11:59 p.m. and deliver the presentation during the assigned class session.

## 10. How we sell the final results

Open with the twelve winning updates and reveal the complete record. Use the actual network graphs to show how reporting changes the representation of outcomes across accounts. Demonstrate the mathematical mechanism with Bayes' rule. End by showing what a complete disclosure would reveal, quantifying its effect on information completeness, and explaining the incentives behind implementing it.

The professor should leave with three clear takeaways. truthful individual posts can still produce a misleading collective picture; course algorithms can quantify that selective representation; and a practical transparency mechanism can provide a more complete basis for evaluating betting promotions.

Our first checkpoint is to reproduce the pilot results and agree on the coding rules before applying the models to all ten accounts.
