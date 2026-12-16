# Basketball Simulation Research

[[ROBLOX GAME/Hoop Legacy/Current Progress|Current Progress]] · 2026-12-13 · Interview record and research. See the [[ROBLOX GAME/Hoop Legacy/Game Vision|approved vision]] for scope and [[ROBLOX GAME/Hoop Legacy/Development Roadmap|roadmap]] for proposed tests.

## Interview record

Build a dream squad and dominate a basketball league on Roblox. A player's career should reflect how the manager trains, plays and looks after them. Start with a single-player league against AI, with an existing team or a custom franchise. Consider a shared league later. Aim for accessible management with optional depth.

- PC first, mobile later. Serve casual basketball fans and experienced managers. Aim for a commercial public game with regular updates. Monetization and launch scope remain open.
- Start with Rp0. Consider reinvesting only if the game earns money. The owner is a beginner who wants to learn by developing together, tentatively 1–2 hours per day. Development laptop per Task Manager screenshot — Core i7-1255U, 15.7 GB usable RAM, Intel Iris Xe and NVMe SSD. This exceeds the [Studio RAM recommendation](https://create.roblox.com/docs/studio/setup) of 8 GB. Actual performance and season speed still need testing.

- Instant results and live 2D first. Consider 3D later. Managers can substitute, take timeouts, adjust matchups and call individual plays on offense and defense.
- Advance from a possession up to a season. A manager who delegates should be able to finish a season in about five minutes. Scope and timing remain untested.
- Hidden, changing potential, four confidence tiers, distinct development paths and learning through actual game usage. Medical facilities should matter to an injury-prone prospect's career.
- Start with morale, loyalty, ambition, work ethic and playing time expectations. Defer more elaborate relationships.
- The owner would enjoy an all-fictional launch as a test of GM skill and would take a chance on a famous prospect with an uncertain career. Approved — a shared fictional starting roster and new generated draft classes in later seasons.
- NBA-style league with 16 teams during development and a goal of 30 for the full experience. New saves start in the offseason with the draft, free agency, contract negotiations and roster construction.
- Franchise Mode continues indefinitely with one team. Career Mode includes job offers, dismissal, reputation and eventual retirement. Career length and release order remain open.
- Ranked interests, highest first — scouting and developing hidden gems, trading and assembling dream teams, watching league history unfold, chasing records and dynasties, tactics, finances.
- Deep league history is the preferred direction, with room for a smaller initial scope. Include career statistics, awards and records, with interest in a Hall of Fame, retired jerseys, milestones, all-time player debates and team rankings.
- Managers choose which tasks to delegate to AI staff. The owner selected [[ROBLOX GAME/Hoop Legacy/Features/Contracts and Finances|a soft cap, detailed negotiations and a dynamic franchise economy]].
- Football Manager-style management screens and NBA 2K-style sports broadcast presentation with blocky Roblox athletes. Start with dashboard navigation. Optional 3D spaces remain an idea.

## What the references actually do

| Source | Relevant finding |
| --- | --- |
| [Basketball GM manual](https://basketball-gm.com/manual/) | Potential estimates the 75th percentile of simulated career peaks. It doesn't drive growth. Current ratings, age and coaching matter. |
| [Football Manager scouting](https://community.sports-interactive.com/sigames-manual/football-manager-2024/transfers-recruitment-and-scouting-r4962/) | Repeat observations improve reports on strengths, weaknesses and team fit. Waiting for more evidence costs time. |
| [Football Manager youth development](https://www.footballmanager.com/the-dugout/top-tips-youth-development-fm26) and [fatigue management](https://www.footballmanager.com/the-dugout/mastering-end-season-run-fm26) | Training priorities change with development. Managers can use fatigue and risk reports to plan rotations. |
| [BuzzerBeater training](https://www.buzzerbeater.com/manual/training) | Drills and minutes in relevant positions work together. The training benefit from minutes reaches a maximum. |
| [Basketball GM player mood](https://basketball-gm.com/manual/player-mood/) | Preferences change how an athlete values playing time and team success when negotiating. |
| [NBA 2K21 MyNBA](https://newsroom.2k.com/news/everything-is-game-the-next-generation-of-nbar-2k21-now-available-worldwide) and [2K26 simulation options](https://newsroom-uk.2k.com/news/endless-possibilities-await-as-mynba-levels-up-in-nbar-2k26) | MyNBA introduced variable career outcomes. Later simulation settings trade off processing time and depth of front-office decisions. |
| [Basketball GM match simulator](https://github.com/zengm-games/zengm/blob/master/src/worker/core/GameSim.basketball/index.ts) | The simulation tracks possessions and can turn play-by-play logging on or off. |
| [Roblox onboarding](https://create.roblox.com/docs/production/game-design/onboarding) and [platform design](https://create.roblox.com/docs/production/game-design/design-for-roblox) | Teach the recurring decision early and make it usable on small screens. |

## Recommendations to test

### Scouting

Forecast likely future roles from current skills, age, observed learning, health and projected opportunities. Revisit the forecast when circumstances change. A scout can know an athlete well and still see several plausible futures. Keep a poor report on a brilliant athlete possible. Scouting spending improves information only.

| Proposed confidence | Evidence | Example report on the same forward |
| --- | --- | --- |
| Low | Limited footage | Quick first step. Passing unclear. |
| Moderate | Several games | Creates separation but usually gives up the ball against pressure. |
| High | Different opponents and roles | Finds cutters against slower defenses. Struggles against traps. |
| Very high | Repeated observation and individual evaluation | Likely a secondary creator. Handling traps is the main obstacle to running the offense. |

An unscouted player has no report yet. Show the most useful next observation. For example, watch a game against an aggressive defense. Give managers a reason to scout a second prospect instead of always finishing every report.

### Growth, health and personality

- Practice directs growth. Actual responsibilities supply additional experience. Credit reading a double team even when the teammate misses. Reward defensive assignments and screen setting too. A listed position alone earns nothing.
- Limit extra gains from repeated actions over a stretch of games. Fatigue costs persist after learning slows. Let bench players improve through training. Give AI teams the same rules.
- Example trade-off. A rookie initiates the second unit's offense and learns to pass under pressure, but may cost turnovers now. Starting at the wing alongside a star offers different practice in spacing and perimeter defense.
- Show workload, availability, a return window and a suggested minutes limit. Better facilities could improve recovery consistency and staff guidance. Injuries remain possible. Avoid automatic permanent penalties for every setback.
- Compare expected and actual roles over several games. Ambition and loyalty affect how players respond. Work ethic influences practice. Explain morale in plain language and start with consequences for renewal decisions. Avoid stacking penalties that make unhappy prospects impossible to develop.

### Coaching and simulation speed

Use the same possession rules when watching and skipping. A play creates an opportunity. The defense, lineup, execution and fatigue determine the result. For example, a trap forces the ball handler to find a release pass. Show this in 2D and record the same decision for development during quick simulation.

Delegate routine rotations, rest and play calls within manager-defined limits. Save detailed playback only when needed. Summarize important changes at the end of a skip. Decide whether to stop for major injuries, trade deadlines and the draft. Avoid silently making irreversible roster moves.

### What would make the idea convincing?

- After the draft, choose who runs the second unit, watch or skip a short stretch, then see who actually created chances. Show opportunities immediately. Lasting skill gains take longer.
- Compare many careers starting with the same rookie. Different usage should produce different skill profiles, with variation within each path. Check whether overplaying or spamming one action always wins.
- Compare scout reports against eventual outcomes across many careers. Better evidence should improve assessments on average. Test whether managers understand the difference between confidence and upside.
- Repeat the same match with identical decisions and randomness in instant and 2D modes. Scores, minutes, health and skill experience should agree. Compare pace and per-possession results using the [NBA stats glossary](https://www.nba.com/stats/help/glossary) for definitions.
- Time a full AI league on the intended devices once league size is known. Measure simulation time, menus and mandatory stops separately. A five-minute season is a target.

## Questions still open

See [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Season controls|season controls]] for the full calendar. Exact dashboard layout, monetization, schedule length and staff permissions remain open. Research examples are hypotheses for playtesting.
