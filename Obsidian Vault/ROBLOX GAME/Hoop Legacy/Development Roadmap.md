# Development Roadmap

[[ROBLOX GAME/Hoop Legacy/Game Vision|Approved vision]] · [[ROBLOX GAME/Hoop Legacy/Current Progress|Current progress]] · [[ROBLOX GAME/Hoop Legacy/Decisions|Decisions]]

**Proposed 13 December 2026.** The owner approved the vision and first playable scope. This sequence is a recommendation. No implementation has started.

## 1 · Prove the draft decision

**First run completed.** The [[ROBLOX GAME/Hoop Legacy/Playtests/Seattle Season 1 Paper Test|Seattle paper test]] prompted a desire for season two and a concern about too many wins. Repeat with a different roster need.

**Exercise.** Give one example team a clear roster gap, one pick and three fictional scouting reports. Include a reliable specialist, an exciting project with a health concern and an overlooked athlete who fits the roster. Show evidence, confidence and a basketball trade-off for each.

Ask the manager to pick, explain the risk and name a role. Change the team's need and ask again. If the same overall rating answers every question, revise the reports and choices before building more screens.

## 2 · Make a rookie worth following

**Interface.** Build each screen with the [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|game UI skill]]. Start with the pick reveal, the one screen the owner likes, as a look and motion test with no game logic.

**Updated 15 December 2026.** The approved [[ROBLOX GAME/Hoop Legacy/Features/Season Loop|season loop]] uses two draft rounds and two departures per team each summer. It takes priority over the one-prospect draft and full roster carryover in the table below.

Build the first playable experience in small steps. Each step uses the previous result. Use existing staff and fixed facilities to isolate the effect of draft and training choices. Keep the first version in a single session, with a clear warning that closing it ends the test.

| Step | What becomes playable | How to check it |
| --- | --- | --- |
| 2a · Team selection | Pick an existing franchise in a 16-team league and inspect its roster. | Each club shows its own athletes, strengths and needs. Changing teams before confirmation leaves rosters untouched. |
| 2b · Draft | Compare [[ROBLOX GAME/Hoop Legacy/Features/Scouting and Draft|initial reports]], investigate one prospect and review the four confidence tiers. Draft one prospect while AI teams complete their selections. | Each pick belongs to one team. A repeated click cannot duplicate an athlete. Hidden projections stay hidden. |
| 2c · Development | Assign a role and training focus. Reveal current skills in stages through Summer League and camp. Simulate a game with instant results and a short usage report. | A ball handler gets chances to create. A wing gets different opportunities. A role label alone grants no progress. |
| 2d · Season | Track the next class and mock draft as the schedule advances. Update standings, resolve a simplified postseason and show a rookie report. | Team wins and losses reconcile. Stats follow actual game participation. The report explains progress, missed opportunities and uncertainty. |
| 2e · Next year | Retain the roster and results, age the athletes and continue with the class tracked during the season. | Start another season without losing the rookie or duplicating the draft. Compare his two seasons. |

**First Studio playtest.** Have the owner play without coaching. Ask what influenced the pick, what changed because of the player's role and what they want to do next. If they cannot explain the outcome, improve the feedback. If they understand it but feel indifferent, revisit the trade-off before adding features.

**Reality check.** Run the [[ROBLOX GAME/Hoop Legacy/Playtests/Seattle Season 1 Paper Test#Balance check for the first playable version|Seattle team strength comparison]]. Compare repeated careers from the same starting conditions with different training and usage. Look for different skill profiles, uncertainty within each path and any dominant strategy such as extreme minutes. Use the [[ROBLOX GAME/Hoop Legacy/Basketball Simulation Research|research note]] for comparison ideas.

## 3 · Make a franchise worth keeping

- Preserve the league, athletes, picks, history and season phase between sessions. Test closing and reopening after a draft and at season turnover. A failed load must leave the existing save intact. Test manual reload in Standard and interruption recovery without voluntary rewind in Ironman.
- Add early franchise creation, player and pick trades, AI valuation, a soft cap, eligible renewals, luxury tax and free agency. Add [[ROBLOX GAME/Hoop Legacy/Features/Contracts and Finances|contract clauses and franchise finances]] once the renewal comparison is clear. Test a contender and a rebuilding team evaluating the same offer. Invalid deals must leave both teams unchanged.
- Add [[ROBLOX GAME/Hoop Legacy/Features/Trade Finder|Trade Finder]] so managers can seek offers as well as receive them. First compare two-team offers for a veteran guard. Follow with competing bids and rumors, then pick protections, swaps, conditional assets and three-team packages.
- Add [[ROBLOX GAME/Hoop Legacy/Features/Staff and Facilities|staff careers, specialized construction and owner approvals]]. Check ongoing costs and completion dates. Add scouting hires, regional assignments, budgets and late or undrafted discoveries. Test customizable draft rules with a weighted lottery as the default. Add workloads, medical decisions, coaching, personality and individual staff delegation. Show why someone is unhappy or unavailable and what the manager can do. Test [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Automation, saves and difficulty|automation rules and difficulty presets]] against protected assets, spending limits and mandatory decisions.
- Preserve records, awards, retirements and past rosters. Follow a traded athlete across clubs and verify his history survives retirement. Expand toward retired jerseys and the Hall of Fame.

## 4 · Coach the same games in 2D

Use one set of possession results for instant simulation and live 2D. Start with a readable court, scoreboard and pause controls. Add rotations, substitutions, timeouts, matchups and play calls. Give major moments a broadcast presentation and introduce distinctive blocky player portraits.

**Check in Studio.** With identical decisions and random inputs, both viewing modes should agree on scores, minutes, injuries and development. Watch a game, change tactics, then skip ahead. Verify that the new instructions persist.

## 5 · Prepare a PC release

- Test the 16-team league over many seasons before expanding to 30. Check roster sizes, talent inflation, AI finances, records and save size. Test simplified financial controls before adding more categories.
- Time a delegated season on the owner's laptop. For the five-minute target, propose timing [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Season controls|Sim All]] from the opening of one offseason to the opening of the next, including Summer League. Record time by phase to locate bottlenecks. Exclude voluntary pauses.
- Invite casual players and experienced managers to try the opening draft. Watch where they hesitate and whether they return for another year. Test keyboard and mouse use, text readability and confidence indicators without color.
- Before public release, verify save recovery, cross-player isolation, duplicate requests, customization safety and rights to all content. Review any proposed paid options separately. Keep spending at Rp0.

## 6 · Expand after the core works

Consider a finite managerial career, mobile controls, shared leagues and 3D match viewing as separate projects. Choose the next one based on playtest evidence, demand and cost. Each has different needs, especially job progression, touch controls, league scheduling and rendering.

## Dependencies and risks

| System and stage | Responsibility and dependency | Risk and fallback |
| --- | --- | --- |
| League and calendar · first playable | The simulation owns stable team and athlete identities, rosters and season phase. Draft, games and history use those records. | If 16 teams make iteration slow, test a single matchup while diagnosing the cost. |
| Scouting and growth · first playable | Reports use permitted observations. The simulation applies role, usage and training after games. Updated abilities affect future games. | If growth looks random, compare controlled careers and expose the reasons in the report. |
| Results and history · first playable onward | The simulation records each result once. Standings, progress reports and later 2D playback read the same events. | Keep summaries for skipped games if detailed playback is costly. |
| Saves and transactions · franchise | Multi-session leagues require owned saves. The server validates ownership, phase, eligibility and repeated requests. Menus display confirmed results. | Keep playtesting in disposable sessions until interrupted saves and recovery work. |
| Presentation and release · all stages | The interface shows actionable information from the current league. Add detail only after the basic choices are readable. | If the dashboard overwhelms newcomers, put roster needs and the next decision first. |

**Working rhythm.** In a short session, explain one concept, make one change, check the behavior and record what happened in [[ROBLOX GAME/Hoop Legacy/Current Progress|Current Progress]]. No calendar deadlines are assumed.
