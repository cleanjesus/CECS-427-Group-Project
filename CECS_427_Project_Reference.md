# CECS 427 Team Project Reference

Reviewed December 2, 2026. Source: current Canvas screenshots and local lecture markdown in ../Lectures. The screenshots supersede the older December 1 due date in INSTRUCTIONS.md.

## Assignment requirements

Analyzing Real-Life Social Network Challenges, due Monday December 7, 2026 at 11:59 p.m. (Canvas shows 19 points possible and unlimited attempts). Teams of 6–7 must contribute equally, communicate regularly with the leader, and each member must contribute meaningfully.

Select a specific, significant real-world social-network problem, especially one involving social media. Examples include misinformation, harassment/hate speech, and trends/information cascades. Identify and use relevant data, conduct analysis using several course concepts, and propose practical, ethical solutions grounded in literature and supported by the data, considering feasibility and real-world impact.

Required deliverables:
- Formal four-page report: Abstract; Introduction (motivation and problem statement); Notation / Model; Proposed Solution; Conclusion and Future Work.
- Presentation of at most nine slides, with clear visuals. Recommended allocation: introduction (2), notation/model (1–2), proposed solution (2–3), conclusion/future work (1–2). Present during final week of classes.
- A document specifying every member's contributions. Group leader is responsible for submission and presentation delivery.

Assessment: significance of problem; depth and correctness of multiple course concepts; literature review; data collection and analysis; clarity and feasibility of solutions; report organization and writing; oral presentation effectiveness.

Rubric displayed out of 100: thesis 15 (12 excellent, 9 proficiency); use of distributed systems concepts 25 (20, 15); report 25 (20, 15); presentation 30 (25.5, 21); originality and creativity 5 (4, 3). No marks is 0 in each category. Canvas assignment shows 19 possible points; conversion is unspecified. Rubric labels the concept criterion “Use of Distributed Systems Concepts,” while the assignment explicitly asks for dynamic/social network course topics. Longer rubric descriptions are not expanded in screenshots.

## Course lecture reference

All 15 lecture Markdown files are available locally. Consult the corresponding deck for precise definitions, formulas, slide examples and assumptions when developing a project.

| Lecture file | Core material | Potential empirical application |
|---|---|---|
| Graph_converted.md | Directed/undirected graphs, degrees, paths, BFS, connected components, Erdős–Rényi random graphs | Build a network of accounts/posts and interactions; measure reachability, compare with a random baseline |
| strong-weak.md | Triadic closure, clustering coefficient, local bridges, strong/weak ties, neighborhood overlap, edge betweenness, partitioning | Identify communities, connectors and communication bottlenecks |
| networks.md | Homophily, cross-group edge test, affiliation networks, triadic/focal/membership closure | Evaluate whether connections are disproportionately within a group, compare observed cross-group edges to a null expectation such as 2p(1-p) under the deck's simple binary model |
| positive-negative.md | Signed relationships, structural and weak balance, balance in incomplete graphs, approximate balance | Measure polarization or antagonistic groups where defensible signed edges are available |
| small_world_phenomenon.md | Watts–Strogatz model, clustering and weak ties, decentralized/myopic search | Assess short paths and connectivity between communities |
| information_cascades.md | Herding, private signals and observed decisions, Bayes' rule, payoffs | Test whether public decision sequences exhibit behavior consistent with herding; distinguish observations from unobserved beliefs |
| cascading behavior.md | Diffusion, network coordination, adoption threshold q=b/(a+b), complete cascades, clusters and heterogeneous thresholds | Simulate adoption or intervention scenarios on a graph; compare reach and time under different thresholds |
| epidemics.md | Branching processes, R0, SIR, SIS and percolation | Model transmission/resharing and compare reductions in spread under interventions; justify state and parameter assumptions |
| the_structure_of_the_web.md | Directed information networks, degree distributions, power laws, bow-tie structure | Examine information sources, reachable regions and link concentration |
| link_analysis_and_web_search.md | HITS hubs and authorities, iterative score updates, PageRank, rank sinks and random jumps | Rank nodes in directed interaction/link networks; compare ranking approaches and use scores to prioritize review |
| cecs_427_game_theory.md | Payoffs, best responses, dominant strategies, Nash equilibrium, mixed strategies, Pareto/social optimality, dynamic games | Model platform/user incentives and compare possible rule changes using justified payoffs |
| cecs_427_modeling_network_traffic.md | Braess's paradox, best-response dynamics, congestion, potential energy, price of anarchy | Study congestion or conflicting individual/social incentives if the application supports a congestion model |
| cecs_427_markets_and_bipartite_matching.md | Bipartite graphs, Hall's theorem, perfect and weighted matching, valuations, market-clearing prices, alternating BFS | Allocate limited assistance/review resources or match buyers/sellers with explicit constraints and valuations |
| cecs_427_markets_with_intermediaries.md | Trading networks, order books, bids/asks, trader payoffs, monopoly and competition | Study platform intermediaries, competition and market access |
| cecs_427_auctions.md | English, Dutch, first-/second-price auctions, truthful bidding, equilibrium, winner's curse, revenue equivalence | Study auction and bidding incentives if suitable observations or justified models exist |

## Project planning principles derived from the assignment

- Begin with a consequential real-world problem and a focused research question. State who is affected, why the problem matters, and what decision or intervention the findings could inform. For Jesus's projects, prioritize relevance to students and the United States in 2026 when appropriate.
- Verify the actual dataset and usable fields before adopting a topic. Record the source, scope, sample size, missingness, and limitations. Check whether the data really supports the network edges, signs, time sequence, probabilities, payoffs, or other properties required by the model.
- Define G=(V,E) when appropriate, node and edge semantics, direction, weights and time window, and any model notation. Explain why each selected lecture concept answers a research question and compute or implement it correctly.
- The assignment specifies several concepts but gives no exact number. Three complementary substantive concepts are a reasonable planning target, with more only where useful.
- Show measurable findings (e.g., rankings, observed versus expected network statistics, cascade sizes, or comparison of interventions against a baseline). Keep observed results, model assumptions, and simulated outcomes clearly distinguishable. Avoid claiming causation from observational patterns alone.
- Link the proposed solution directly to findings and published research. Evaluate practical feasibility, ethical effects, limitations, and potential real-world impact.
- Include literature review, dataset/method, empirical results, and solution in the required report sections. Reserve space for citations and explanatory figures within the four-page constraint; exact citation style and treatment of references are unspecified.
- Use the presentation to tell a concise story from motivation through model, findings, intervention and conclusion, with at most nine slides. Ensure every member's actual work is documented separately.

Use this reference when assessing future project topics, datasets, analysis plans, reports, slides, and contribution records.
