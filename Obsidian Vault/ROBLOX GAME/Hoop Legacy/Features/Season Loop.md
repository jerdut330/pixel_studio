# Hoop Legacy season loop

[[ROBLOX GAME/Hoop Legacy/Index|Hoop Legacy]] · [[ROBLOX GAME/Hoop Legacy/Development Roadmap|Roadmap]] · [[ROBLOX GAME/Hoop Legacy/Decisions|Decisions]]

**15 December 2026.** The owner approved the five choices under [[ROBLOX GAME/Hoop Legacy/Features/Season Loop#Approved choices|Approved choices]]. Other rules and numbers are proposals. Nothing has been simulated, balanced or tested in Studio.

**Mockups** — [Team home](file:///D:/Projects/roblox%20studios/Design/mark-06b%20-%20Team%20Home.png) · [Roster](file:///D:/Projects/roblox%20studios/Design/mark-07b%20-%20Roster.png) · [Rookie report](file:///D:/Projects/roblox%20studios/Design/mark-08%20-%20Rookie%20Report.png). Use them for content only and rebuild the look with the [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|game UI skill]]. Extra bench players, ratings, records and statistics are illustrative.

**In one line:** pick a team, draft a rookie, give him a job, see what he does with it, read why he changed, then go again with the class you followed all year.

## The loop

| Phase | You see | You decide | Screen |
|---|---|---|---|
| 1. Choose team | 16 clubs with rosters, strengths and needs | Your club | Missing |
| 2. Draft | Full class, scouting reports | One private workout, two picks | Done |
| 3. Rookie plan | Coach's suggestion | Role, minutes, training | Done |
| 4. Summer League and camp | Draft estimate beside revealed skill | Keep or change the plan | Missing |
| 5. Games 1 to 41 | Game 1 report, then usage | Which 2027 prospect to follow | Game report done |
| 6. Halfway check-in | Planned and actual minutes, standings | Change the plan | Content in mark-06b and mark-07b |
| 7. Games 42 to 82 and playoffs | Standings, bracket | Last change before the playoffs | Missing |
| 8. Rookie report | Your choice, his chances, what changed | Nothing, it ends with a question about next year | Content in mark-08 |
| 9. Turnover | Ages go up, two departures | Approve or swap departures | Missing |

Year two starts when the 2027 draft board opens.

## Season rules

- **82 games.** Six against each of 7 conference opponents (42) and five against each of the other 8 (40). That is 41 home, 41 away and 656 league games.
- **Playoffs.** Top four in each conference, three best-of-seven rounds.
- **Draft.** Two rounds, 32 picks, a class of 40. Seattle keeps pick 4 in 2026. From 2027, the eight teams that miss the playoffs enter a weighted lottery for the first three picks.
- **Roster.** 14 players. Planned minutes always total 240.
- **Turnover.** Two players leave each club every summer, retirements first, then coach suggestions you can swap. First-year players cannot leave. This replaces contracts in the first version.
- **Growth.** Summer growth happens once, between the draft and the end of camp.

## When the game stops

Eight planned stops in year one: two picks, rookie plan, camp report, game 1 report, halfway check-in, before the playoffs, rookie report. Year two adds departures.

It also stops for a promotion review if you set the rule to "Ask me first". It stops for the rookie's first long absence. Ordinary games, streaks and other teams' news go to the inbox.

| Control | What it does |
|---|---|
| Continue | Runs to the next planned stop |
| Sim Phase | Runs to the end of the current phase |
| Sim To | Runs to an event you choose |
| Sim All | Runs to the rookie report without asking. It first shows your open decisions and what staff will do |

## The rookie report

It reads as choice, opportunity, change. Three things stay separate:

- **Skill growth.** Lasting change since camp.
- **Form.** The last 10 games against the whole season.
- **Scouting estimate.** What your staff now believes. A lower estimate does not mean he got worse.

It never claims what would have happened under another plan, because the game did not simulate one.

## First 16 teams

| West | Starting situation | East | Starting situation |
|---|---|---|---|
| Seattle Stormbreakers | Rebuilding, 29–53 (in League Universe) | Boston Royals | Contender |
| Portland Pines | Rebuilding | New York Empire | Contender |
| Denver Summit | Contender | Chicago Monarchs | Middling |
| Phoenix Firebirds | Contender | Miami Vipers | Middling |
| Los Angeles Stars | Middling | Toronto Hounds | Middling |
| San Francisco Waves | Middling | Atlanta Fire | Middling |
| Dallas Outlaws | Middling | Detroit Motors | Rebuilding |
| Memphis Blues | Rebuilding | Charlotte 704 | Rebuilding |

This includes the familiar opponents named in League Universe, plus Portland from the mockups. Charlotte is in because the owner chose the 704 name. Utah waits until its name is settled.

**Held for expansion:** Houston, Las Vegas, Minneapolis, Sacramento, San Antonio, Utah, Vancouver, Brooklyn, Cleveland, Indiana, Milwaukee, Orlando, Philadelphia, Washington.

## Changes to earlier plans

- The roadmap says to draft one prospect. This proposes two. You follow the first, and the coach plans for the second.
- The roadmap says to keep the roster into year two. This keeps 12 of 14, always including the rookies.
- Pratama went 48th in the paper test. With 32 picks he becomes a late second-round prospect.
- A sixth seed, like Seattle in paper season one, would miss these playoffs.

## Checks for the first build

- A double click on Draft gives one player and uses one pick.
- Every team plays 82 games, 41 at home. League wins and losses both total 656.
- Sim All and step-by-step play give the same results when decisions and random inputs match.
- Stopping mid-run never loses or repeats a game.
- Raising one player's minutes always shows who loses them, and the total stays 240.
- A rookie who barely plays gets practice growth but no game experience.
- Passing on Carter still lets you find him at his new club.
- **Success:** without help, you can name one choice, explain its effect and say whether you want another season.

## Approved choices

1. **82 games.** Matches the paper seasons. Fall back to 44 if the laptop is too slow.
2. **Two draft rounds.** Late finds like Pratama stay possible.
3. **Two departures per team each summer** until contracts are designed.
4. **Simple injuries** in the first version, as missed games only.
5. **The first 16 teams** listed above. Starting situations other than Seattle's record are proposals.

**Open** — Player growth, match formulas and simulation speed. These need a playable build to test.
