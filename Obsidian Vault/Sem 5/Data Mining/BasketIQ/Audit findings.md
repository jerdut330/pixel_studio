---
tags: [sem5, data-mining, basketiq, audit]
date: 2026-12-09
---
# Audit findings

Back to [[00 Overview]]. Audit done on 2026-12-09, before any code was changed. Full report: [BasketIQ audit](https://claude.ai/artifact/RQUJdKfAZQjD3SYjSdM49V).

## What was already good
- Data cleaning matches the brief.
- All five algorithms run through `fim4r` with the same settings, and their results are checked against Apriori.
- The hold-out design (train on 2009–10, test on 2010–11) is sound.

## Problems found
1. **Speed and memory results didn't hold up.**
   - Every run took under 1.5 s, and the timer included setup work that is the same for every algorithm, which hid the real differences.
   - The memory number was the whole R process (~240 MB), so algorithms differed by less than 1%.
   - The "1.44× faster" claim was the best single run. By medians, Apriori actually won most comparisons.
2. **The committed report didn't follow the brief.**
   - Only 25% and 100% of the data were tested; the brief asks for 25/50/75/100%.
   - Raw results weren't in the repo, so the numbers couldn't be checked.
   - The "drop very rare products" filter removed nothing.
3. **The app was too big.**
   - 16 tabs, where the brief asks for a simple "pick a product" demo.
   - All visitors shared one global state: one person's upload replaced the dataset for everyone.
   - Security bug: a file path sent by the browser wasn't checked, so the server could be made to read other files.
4. **Deployment depended on a ZIP the friend built.** It wasn't in the repo; built from the repo alone, the app started with no data.

## Bugs found while running it locally
- `benchmark_summary` in `R/benchmarking.R` crashed (integer/double mismatch in `itemset_count`).
- With no saved benchmark, `iq_benchmark_choices` in `modules/research_lab.R` errored and froze the whole UI.
- Dataset download from UCI was very slow (~13 KB/s) and left a 0-byte file on failure.
- Random "could not start R" worker crashes (2 of 60 pilot runs).

## The dataset
- Online Retail II (UCI, CC BY 4.0): one workbook, sheets "Year 2009-2010" and "Year 2010-2011". Each row is one product on one invoice.
- Not in the repo (`data/` is gitignored); the scripts download and prepare it.
- Cleaning: drop cancelled invoices (C…), zero/negative quantity, non-product codes (POST, DOT, M, BANK CHARGES, AMAZONFEE), blank descriptions, duplicate lines. Rows with no customer ID are kept, since the basket is the invoice.
- The sheets overlap on 1–9 Dec 2010; the cut at 1 Dec 2010 avoids double counting and gives a clean train/hold-out split.

Fixes: see [[Architecture & fixes]].

![[1-before-laptop.jpg]]
*The app before the rebuild.*
