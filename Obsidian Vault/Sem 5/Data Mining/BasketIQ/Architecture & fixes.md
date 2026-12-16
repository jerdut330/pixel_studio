---
tags: [sem5, data-mining, basketiq, architecture]
date: 2026-12-09
---
# Architecture & fixes

Back to [[00 Overview]]. Problems these fix: [[Audit findings]].

## The big decision: lab vs demo
The project is split in two:
- **Lab** (runs on my PC): mining, benchmarks and the hold-out test. Saves small result files to `results/published/`, which are committed.
- **Demo app** (hosted): only reads those files. No mining, uploads or writes on the server.

Stack stays **R + Shiny**. Hosting on shinyapps.io (see [[Deploy]]).

## Step 1: fix the mining lab (commit `c7cd7f9`)
- **Worker crashes:** the "could not start R" errors were really `fim4r` 1.8 access violations (exit -1073741819) when given integer item codes (~4% of runs). Fixed by passing text labels, plus one automatic retry. 400/400 runs clean after.
- **`benchmark_summary` crash** fixed (stats now return doubles).
- **Timing** now covers only the `fim4r` mining call.
- **Memory** is now *memory added* per algorithm (`added_mib`, `median_added_mib`) over the pre-mining RSS, not the whole R process. Old `peak_mib` kept.
- **Rare-item filter** works: auto = lossless cut-off (50 baskets for the full grid), 4,727 → 2,973 products.
- **Dataset loading** is robust: broken/0-byte downloads are removed, and the Kaggle CSV (`data/raw/online_retail_II.csv`) is read directly.
- **Full benchmark** run: 4 data sizes (25/50/75/100%) × 4 supports (5%, 2%, 1%, 0.5%) × 5 algorithms × 5 repeats, medians reported. Published with `scripts/publish_results.R`.

### Benchmark result (100% data, median seconds)
| Support | Apriori | ECLAT | FP-Growth | RElim | SaM | Itemsets |
|---|---|---|---|---|---|---|
| 5% | 0.042 | 0.040 | 0.042 | 0.041 | 0.042 | 29 |
| 2% | 0.066 | 0.063 | 0.094 | 0.074 | 0.253 | 323 |
| 1% | 0.098 | 0.098 | 0.192 | 0.129 | 0.829 | 1,337 |
| 0.5% | 0.193 | 0.170 | 0.343 | 0.238 | 1.835 | 7,395 |

- ECLAT and Apriori are fastest; SaM is by far the slowest at low support.
- Memory added at 0.5%: FP-Growth ~35 MiB, Apriori/ECLAT ~13 MiB, RElim/SaM ~5.5 MiB.
- All five always return the same itemsets.
- Machine: i7-1255U, 16 GB RAM, 1 mining thread, R 4.6.0. Source: `results/published/benchmark/summary.csv`.

### Hold-out (rule validation)
- Train on Dec 2009 – Nov 2010, test on Dec 2010 – Dec 2011.
- 883 rules (support ≥ 1%, confidence ≥ 30%, lift > 1) → **758 held up** (lift still > 1). 86%.
- Rerun on the fixed lab code gave the same 758/883.

## Step 2: rebuild the app as 4 pages (commit `66dbf5a`)
From 16 tabs to 4:
1. **Overview**
2. **Product Recommendations** (main feature): pick a product, see what's bought with it
3. **Algorithm Benchmark**
4. **Rule Validation** (hold-out stability)

Also:
- Per-session state instead of shared global state.
- Uploads and the unchecked file-path read removed.
- Product names shown instead of StockCodes.
- Jargon explained where it appears (support, confidence, lift, memory added, held up).
- No Settings page; light/dark toggle in the header.
- Old mining/upload/history modules deleted; `R/` mining code kept for the lab.
- Modules: `overview`, `recommendations`, `benchmark`, `validation`, `shell`, `shared`.
- Tests: `scripts/run_tests.R`, including `shiny::testServer` render checks per page.

Then the redesign: see [[Design]].

## Commits on `fix-lab`
- `c7cd7f9` Fix mining lab
- `66dbf5a` Rebuild demo app as 4 pages reading published results
- `437af87` Redesign all 4 pages
- `74481bc` Change colors and highlight some parts
- `219de3a` White, black and grey palette with a lime accent
- `20f8ed6` Remove outdated Docker deploy files

## Local setup
- R 4.6.0 at `C:\Program Files\R\R-4.6.0` (not on PATH), Rtools 4.5 at `D:\rtools45`. Packages in `.runtime/library`.
- Big installs go on D:, C: is low on space.
- Start the app: double-click `start_app.bat` (port 3838).
