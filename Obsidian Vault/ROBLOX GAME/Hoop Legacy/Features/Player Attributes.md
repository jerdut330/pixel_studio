# Player attributes and uncertainty

[[ROBLOX GAME/Hoop Legacy/Game Vision|Hoop Legacy]] · 13 December 2026 · Core choices approved, numbers proposed

## Rookie development screen

**15 December 2026.** Latest layouts are the mark-03c [plan](file:///D:/Projects/roblox%20studios/Design/mark-03c%20-%20Development%20Plan.png), [training split](file:///D:/Projects/roblox%20studios/Design/mark-03c%20-%20Training%20Split.png) and [promotion rule](file:///D:/Projects/roblox%20studios/Design/mark-03c%20-%20Promotion%20Rule.png). The owner found this style too much like a website, so use it for content only and rebuild the look in Studio with the [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|game UI skill]].

**Approved 14 December 2026.** Set one whole-number target in minutes per game for each player, whether the manager or the coach assigns the rotation. Use the same target in the plan, promotion preview and game report. Actual playing time can vary.

**13 December 2026 · mark-03.** The owner chose a simple overview with optional detail, preset and custom training, delegated or manual minutes and performance-based promotion rules. Initial layout for review. Polish and interaction testing come later in Roblox Studio.

- [Development plan · mark-03b](file:///D:/Projects/roblox%20studios/Design/mark-03b%20-%20Development%20Plan.png) — Apply the coach's recommendation or edit role, minutes, training program and intensity. Retain scouting estimates after draft night. The sample coach suggests a bench scoring role with 18 minutes per game.
- [Training split](file:///D:/Projects/roblox%20studios/Design/mark-03%20-%2002%20Training%20Split.png) — The [[ROBLOX GAME/Hoop Legacy/Playtests/Seattle Season 1 Paper Test|owner's Carter plan]] assigns 25% each to perimeter defense, strength and finishing, 15% to shooting and 10% to athleticism. The total is 100%. These five skills illustrate a custom plan. Allow other focuses for different players.
- [Promotion rule](file:///D:/Projects/roblox%20studios/Design/mark-03%20-%2003%20Promotion%20Rule.png) — The example asks for manager approval if the coach recommends sixth man after ten appearances. At a projected 18 minutes for Carter, giving him 24 moves Wells from 28 to 22. Both versions total 46 minutes across the two players. Review timing and minute assignments are illustrative.

**Proposed behavior.** Use this split and Use this rule return to the plan with edits pending. Apply plan commits them together. Cancel discards edits in the open detail view. At promotion time show the coach's evidence and recalculate the minutes affected from the current roster.

**Studio checks for later.** Verify layout at laptop window sizes, percentage bar lengths, controls, reset and cancel. Exercise a manual override, a missed game, a roster change before promotion and a skipped stretch with an approval pending. Check that the rotation balances and that a review triggers only once. [Built-in image generation prompts](file:///D:/Projects/roblox%20studios/Design/mark-03%20-%20Image%20prompts.md)

## Which guard would you put in?

The owner chose to give Pratama more minutes despite Webb's higher overall rating. Pratama created chances but opponents could attack his defense. See the [[ROBLOX GAME/Hoop Legacy/Playtests/Seattle Season 2 Paper Test|paper test]]. Preserve that decision when the game starts calculating outcomes.

## Approved scope

Single-player, PC. The manager compares athletes in the roster and draft, assigns roles and training, then reviews what actually happened. Keep the top-level view concise. Start with 18 core skills and expand toward 30–40 in the full game if the added detail creates distinct choices. The grouping below is a starting proposal.

| Group | Skills | What to watch |
| --- | --- | --- |
| Scoring | Finishing, midrange, three-point shooting, free throws | Attempts by location and makes |
| Creation | Ball handling, court vision, passing accuracy | Maintaining possession, seeing a teammate and completing the pass |
| Defense and rebounding | Perimeter defense, interior defense, stealing, shot blocking, offensive rebounding, defensive rebounding | Contests, turnovers and who gets another possession |
| Physical | Speed, strength, stamina | Separation, contact and performance over a shift |
| Decisions | Offensive judgment, defensive awareness | Shot selection, help and rotations |

1. Keep identity, age, height, role, preferences, health and personality separate from the skill list. A player can be an excellent shooter who rarely attempts a difficult shot.
2. Use the role and the opponent to shape opportunities. Resolve decisions with the relevant skills, teammates, fatigue and defense. Compute the summary rating from skills. Feeding it back into a possession would count those skills twice.
3. Record opportunities even when the final shot misses. A good pass can create an open shot without yielding an assist. Misses should never earn extra development points.
4. Track actual practice and game experience over time. Limit gains from repeated actions. Compare Pratama's heavy defense training with a passing focus while holding minutes constant. More practice in one area takes time from another.
5. Keep true skills and hidden development factors inside the simulation. Better scouting changes estimates and confidence. A changed estimate should look different from actual training progress. Show the four confidence labels in words.
6. Show one overall rating alongside role-specific suitability ratings. Explain each role rating in plain language. Changing a role should update the assessment immediately. The athlete's underlying skill changes only through simulated development.

## Balance check · illustrative arithmetic only

The owner wants a mix of realism and surprise. Propose stronger teams winning more often over time and wider variation across careers. Leave the exact mix open.

If ten independent shots each have a 40% chance, the expected count is four makes. The exact binomial probabilities rounded to one decimal place are 16.7% for two or fewer and 16.6% for six or more. This example holds shot quality constant. It does not map a shooting rating to a percentage. Avoid adding a second hot or cold roll until regular variation has been measured.

## What would convince us?

- Swap just the role for the same rookie across matched ten-game stretches. Check touches, chances created, turnovers and opponent opportunities. Ask the manager whether they understand the trade-off. Ten games cannot establish long-term growth.
- Replay identical decisions with identical randomness. Scores and player records should match. A duplicate advance should count once. A bench player with zero minutes gets no game experience but can still practice.
- Compare multiple seasons and career paths under the same rules for AI and human teams. Check stronger and weaker rosters, including Seattle's interior weakness. Measure the spread across repeated trials and record seeds and sample counts. If raw shot variance already produces plausible upsets, keep it.
- Compare court vision with passing accuracy. A player who spots openings but often mishandles the pass should play differently from a safe passer who seldom spots them. Merge redundant skills if the difference never matters.

## Role fit and rookie readiness

**Approved.** Keep familiar athletes recognizable across new saves. Vary hidden development traits slightly at save creation, then preserve them on reload. Keep differences in projected careers possible through coaching, roles, health and events. The size of the starting variation is open.

**Owner feedback.** Pratama was too effective immediately. Keep his story in the [[ROBLOX GAME/Hoop Legacy/Playtests/Seattle Season 2 Paper Test|paper test]]. Revisit the first-year profile before adopting it for the simulator.

### Evidence from the paper exercise

The first ten regular-season games gave Pratama 2.1 assists in 6 minutes per game, or 12.6 per 36. Mitchell had 9.6 in 34 minutes, or 10.2 per 36. Webb had 1.5 in 8 minutes, or 6.8 per 36. Multiply the displayed average by 36 and divide by average minutes. These approximate rates compare different roles and opponents over a short stretch. They cannot predict full-game output.

Pratama began with 88 vision, 82 passing and 79 handling. He reached 89 passing and earned a passing signature skill before opening night. His displayed overall rose from 61 to 71 by season end. Some updates mixed new scouting information with growth. No simulation has measured the effect of each factor.

### Proposed first comparison

Test the paper profile against a version that keeps 88 vision but tries 68 passing and 65 handling on the same 0–100 scale. These are trial inputs. Recompute overall and role fit from the eventual formulas. Keep defensive ability, personality, teammates and development outlook equal. Test handling alone, passing alone, then both. The player's draft slot and nationality give no bonus or penalty.

1. Count an opportunity when the guard actually handles the ball. Pressure can force a pickup, reset or turnover. A safe pass can keep the possession alive.
2. Vision helps spot a cutter. Judgment affects whether to take the risk. Passing accuracy affects whether the ball arrives in time. Track the chance even if the teammate misses. Only award an assist on an eligible made basket.
3. Keep signature bonuses off for the baseline. Compare with mentorship and signature skills separately. Favor a slower path to reliable execution over routinely awarding early badges. Track observed ratings separately from actual skill growth.
4. Compare matched ten-game samples at six minutes a game against ordinary and aggressive defenses. Use the same schedule, lineups and random seeds for each comparison. Check touches, quality chances, turnovers, actual assists and team scoring. Repeat with more minutes before extrapolating. Then compare full rookie seasons, including other late picks and AI teams. Report typical outcomes and exceptional runs separately.

**Target experience.** A rookie can spot a pass a veteran misses, yet the veteran can be the safer choice against pressure. If the rookie wins every matchup immediately, check opportunity allocation and double-counted bonuses. If the rookie has no useful role, ease the penalty. Keep rare breakouts possible.

**Balance status** — Concerns in the paper example. Insufficient evidence for final ratings, weights, career growth rates or save variation ranges. See [[ROBLOX GAME/Hoop Legacy/Development Roadmap|roadmap]] for scope.

## Career paths and draft depth

**Approved on 13 December 2026.** Individual development paths include early peaks, gradual improvement and late breakthroughs. Most draft classes should produce some future stars. Generational talent should be rare. Young athletes can stagnate or regress due to injuries, habits, opportunity, environment and occasional unpredictable setbacks.

**Proposed behavior.** Allow different skills to mature at different times. A rookie might see a pass well before he can consistently complete it. Practice directs improvement. Games give chances to apply it. A short cold streak affects results. Only longer-term development events should change lasting ability. Report what the staff observed and flag uncertain causes. Distinguish actual change, temporary form and new scouting information.

**Draft balance.** Start with variation in the profiles entering each draft and measure actual career outcomes. Avoid assigning guaranteed future stars. Check star frequency across completed careers for both 16 and 30 teams so expansion does not flood the league with elite players. Decide how to identify star seasons before tuning.

**First checks.** Compare Pratama with the same guard in a different role under matched competition. Track turnovers, successful passes under pressure, defensive opportunities and development over multiple seasons. Compare practice alone, a small rotation role and heavy minutes. Watch for guaranteed early dominance, stalled bench players and penalties that compound after a single bad game. Preserve the possibility of rare breakouts. Growth rates, reporting cadence and the reach of staff advice remain open.

## Development timing and feedback

**Approved 13 December 2026**

- Skills can change gradually during the season. The offseason offers more opportunity to develop, with no guarantee of improvement.
- Show coaching reports, historical graphs and trends. Managers can see past changes. Keep the size and timing of future gains uncertain and omit exact progress bars for the next attribute increase.
- Young players can grow taller as they mature. Weight and physical attributes can change throughout a career. Allow athletic decline with age.

**Proposed example.** Pratama's coach reports that he is finding the open roller earlier but still losing the ball when trapped. Compare opportunities, turnovers and playing time across similar stretches. A small sample should be flagged. If a recent increase in assists came from more minutes, show that context before crediting training.

**Checks for later.** Compare simulating a season in one jump with advancing it game by game under identical decisions and randomness. Count each development period once. Check that opening a report cannot trigger growth, height changes remain individual, and changes in body size alone never force a position switch. Exact growth rates and report frequency remain open.
