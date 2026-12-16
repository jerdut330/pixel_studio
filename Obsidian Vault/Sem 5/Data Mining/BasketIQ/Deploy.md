---
tags: [sem5, data-mining, basketiq, deploy]
date: 2026-12-10
---
# Deploy

Back to [[00 Overview]].

**Live:** https://jerdut.shinyapps.io/basketiq/ (public, no login)

## Setup
- Free shinyapps.io account `jerdut`. Free plan = 25 active hours a month, enough for graders.
- Token saved on my PC with `rsconnect::setAccountInfo(...)` (I pasted it myself; never share it).
- `rsconnect` 1.12.1 is in `.runtime/library`.

## What gets uploaded (~0.5 MB, 27 files)
`app.R`, `config/settings.R`, `config/branding.R`, `modules/*`, `www/*`, `results/published/**`.

Left out on purpose: `global.R` (would load all the mining code at startup), `data/` (raw dataset), `R/`, `scripts/`, `.runtime`, `renv.lock`.

## Redeploy
Rerun the same `rsconnect::deployApp()` call with that file list, `appName = 'basketiq'`, `account = 'jerdut'`, `forceUpdate = TRUE`. No deploy script was added to the repo.

## Docker removed
- The friend's old Docker setup (`deploy/` folder, Oracle VM + prepared ZIP) was for the old 16-tab app. Removed in commit `20f8ed6`.
- An untracked `rsconnect/` folder (deploy record) appeared in the repo after deploying.

Leftovers: see [[To-do]].
