---
tags: [sem5, data-mining, basketiq, index]
date: 2026-12-10
course: BINUS COMP6140001 Data Mining (UAS final project)
---
# BasketIQ: overview

Start here. BasketIQ is our final project for Data Mining: market basket analysis on the **Online Retail II** dataset, built in **R + Shiny**. It shows which products customers buy together, and compares five frequent-itemset algorithms.

My friend vibecoded the first version. My job was to fix everything: architecture, core features and deployment.

## Links
- Live demo: https://jerdut.shinyapps.io/basketiq/
- Original repo (friend): https://github.com/prominence26/basketiq
- My fork: https://github.com/jerdut330/basketiq (branch `fix-lab`)
- PR 1, fork → friend's `main`: https://github.com/prominence26/basketiq/pulls (open, waiting for the friend to merge)
- Dataset: Online Retail II, UCI, CC BY 4.0, https://doi.org/10.24432/C5CG6D (I used the Kaggle mirror `mashlyn/online-retail-ii-uci`)
- Local repo: `D:\Projects\DM\basketiq`
- Screenshots and backups: `D:\Projects\DM\basketiq-review`

## Assignment (UAS)
- Apply the full KDD process: selection, preprocessing, transformation, mining, evaluation.
- Compare at least 5 models. We use five exact algorithms: Apriori, ECLAT, FP-Growth, RElim, SaM.
- Choose evaluation metrics and justify them.
- Graded deliverable is a PDF report:
  - Ch1 Introduction (15)
  - Ch2 Theory (15)
  - Ch3 Methods (20)
  - Ch4 Implementation & Evaluation (20)
  - Ch5 Conclusion (15): limitation that the data is from 2009 to 2011; future work is live sales data and retraining on a schedule.
  - Ch6 Appendix (15): public, no-login links to slides, dataset and source code.
- Plus a hosted Shiny demo.

## Key numbers
- 1,067,371 raw invoice lines (Dec 2009 to Dec 2011), 43 countries.
- 39,734 cleaned baskets, 4,727 products (2,973 after the rare-item filter).
- Recommendations: 590 products, 8,482 rules (pairs at ≥ 0.5% support, 100% of the data).
- Hold-out: 883 rules found in 2009–10, **758 held up** in 2010–11 (86%).
- Benchmark: 5 algorithms × 4 data sizes × 4 support levels × 5 repeats. All five return identical itemsets.

## Notes
- [[Audit findings]]: what was wrong with the first version
- [[Architecture & fixes]]: the mining lab fix and the 4-page rebuild
- [[Design]]: skills, palettes, animation, page layouts
- [[Deploy]]: shinyapps.io
- [[To-do]]: what's left

## Timeline
| Date | What |
|---|---|
| 2026-11-30 | Friend's initial commit |
| 2026-12-09 | Audit, local setup, mining lab fixed, app rebuilt as 4 pages |
| 2026-12-10 | Redesign of all 4 pages, palette rounds, deployed to shinyapps.io, Docker files removed |

![[grey-overview-light.jpg]]
