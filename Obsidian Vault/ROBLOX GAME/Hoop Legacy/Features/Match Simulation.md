# Match Simulation

[[ROBLOX GAME/Hoop Legacy/Game Vision|Hoop Legacy]] · [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes|Player attributes]] · 13 December 2026

## Approved direction

- Players can improvise or occasionally disregard a call. Judgment, personality, confidence, tendencies and game circumstances all matter.
- Tendencies describe what players prefer to do. They evolve through coaching, experience and personality. Skill describes how well a player performs an action.
- Composure, experience, fatigue, recent form, home crowds, rivalries and playoff or late-game pressure can influence play.

## Instant game report

**15 December 2026.** Latest layout is the [mark-04e report](file:///D:/Projects/roblox%20studios/Design/mark-04e%20-%20Game%20Report.png) with the approved logos. The owner found this style too much like a website, so use it for content only and rebuild the look in Studio with the [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|game UI skill]].

**14 December 2026 · mark-04d** · [Game report](file:///D:/Projects/roblox%20studios/Design/mark-04d%20-%20Game%20Report.png) · [Image prompts](file:///D:/Projects/roblox%20studios/Design/mark-03b%20and%20mark-04d%20-%20Image%20prompts.md)

Display actual minutes and the [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Rookie development screen|whole-minute target]] separately. Carter shows 18 played / 18 planned. Use the plan in effect for that game so later changes preserve historical reports.

**14 December 2026 · mark-04c** · [Game report](file:///D:/Projects/roblox%20studios/Design/mark-04c%20-%20Game%20Report.png) · [Image prompt](file:///D:/Projects/roblox%20studios/Design/mark-04c%20-%20Image%20prompt.md)

The owner prefers the mark-04b layout and wants a compact box score alongside the selected player. Show FG and 3PT as makes-attempts, FG% to one decimal place, plus BLK, TOV and STL. The mockup retains FT and adds personal fouls (PF) to complete the second row. Keep planned and actual minutes visible.

Carter's sample line shows 4-9 FG (44.4%), 3-6 3PT and 1-2 FT. The three made threes are included in his four field goals. His total is 12 points. The 1 BLK, 2 TOV, 1 STL and 2 PF are illustrative. In Studio, test changing players, double-digit attempts and zero attempts. For 0-0 FG use a dash for FG%.

**14 December 2026 · mark-04b · For review.** [Revised game report](file:///D:/Projects/roblox%20studios/Design/mark-04b%20-%20Game%20Report.png) · [Image prompt](file:///D:/Projects/roblox%20studios/Design/mark-04b%20-%20Image%20prompt.md)

Design Taste guided the arena scoreboard and comeback headline. Unslop guided the quieter tabs, aligned numbers and selected player row. UI UX Pro Max informed the directly labeled quarter comparison and short written summary. The lead changed from 78–81 to 108–104 after Seattle won the fourth 30–23. The revised example shows Carter making one of two free throws alongside his three triples and one two-point basket. All 12 points are now visible. In Studio, check that switching players moves the selection indicator and updates the report together. Keep keyboard focus distinct from selection.

**14 December 2026 · mark-04 · Proposed layout.** [Game report overview](file:///D:/Projects/roblox%20studios/Design/mark-04%20-%20Game%20Report.png) · [Image prompt](file:///D:/Projects/roblox%20studios/Design/mark-04%20-%20Image%20prompt.md)

The scoreboard and quarter totals show the outcome. The selected player's role, planned minutes, actual minutes and shot opportunities let the manager judge how the [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Rookie development screen|development plan]] played out. Use the selector to inspect another player. Continue advances the schedule. Edit rotation opens the lineup. The tabs suggest deeper views for box score, team stats and play-by-play.

**Illustrative game.** Seattle trailed by three through the third quarter and won 108–104. Carter played his planned 18 minutes. His three catch-and-shoot threes and one basket at the rim account for 11 points. The sample includes a made free throw for 12 total. The overview shows selected shooting categories. Include the complete scoring line in the box score.

**Checks for later.** Quarter sums reconcile. Use actual possession records for shot context, assists and coach observations. Keep a single game's evidence separate from skill growth. Test selection, zero-minute players, overtime, navigation and layout in Studio. The static example supplies no balance evidence.

## First possession to test

Proposal for a single-player PC test with instant results. Isolate the choice and its consequences before layering in every mental factor. The same decisions should eventually drive live 2D viewing.

1. Call a Pratama and Johnson pick-and-roll. Set Carter in the corner. Use only eligible players on the floor.
2. Resolve the coverage. If the corner defender helps on Johnson, Carter can become available. If the defense stays home and the lane opens, Johnson can roll to the basket.
3. Use vision to determine which options Pratama spots. Weigh the play call, his usual decisions and the clock when choosing among those options. A contested pass may be rational if time is expiring.
4. Resolve the chosen action separately. A trap can force a reset or a turnover. An accurate pass can create a quality shot that still misses. Credit an assist only on an eligible make.
5. Record the call, coverage, visible options, choice and outcome once. Update play-by-play, box score and development evidence from that record. Let a manager examine a key possession without exposing hidden ratings or inventing a motive.

A pass to an open Carter can be a good adjustment even if he misses. A forced lob can be a poor decision even if Johnson scores. Judge the opportunity at the moment of choice.

## Proposed balance checks

- Replay the same situation with the corner defended and with the defender helping. Check where the ball goes, chances created and turnovers. Compare Pratama with Webb under pressure using the [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Role fit and rookie readiness|rookie balance test]].
- Change only the play call. Over many matched possessions it should shift choices while leaving room to adapt. Keep substitutions and medical limits outside player improvisation.
- Test pressure on decisions first. Treat the crowd, stakes and rivalry as context for one pressure response. Avoid repeatedly penalizing a single event through judgment, passing and finishing. Compare identical shots with and without the context.
- Track habits across a run of meaningful opportunities. One successful forced shot should not permanently reshape a player. Verify that repeating possessions or reopening a report cannot grant duplicate experience.

## Coaching and chemistry

**Approved long-term direction**

- Managers can set team-wide freedom, individual instructions and situational exceptions such as giving Carter more freedom late in a close game.
- AI coaches adapt during games and use earlier encounters to prepare for a playoff series. They can observe plays, lineups and results. They cannot read private instructions, future substitutions or hidden player attributes.
- Chemistry develops between teammates, across five-player lineups and across the team. Shared experience, personality compatibility and tactical familiarity all matter.

**Proposed first test.** Isolate one choice before building all three systems. Give Pratama a structured pick-and-roll or permission to improvise. In both cases he can make a safe pass when trapped. Compare fixed coverage with the same defender helping off Carter, holding the other inputs constant. Record chances for Johnson, open shots for Carter, resets and turnovers. Examine the guard's choices separately from whether a shot goes in. If one instruction wins in every matchup or barely changes decisions, revisit the rule.

**Later checks.** Test AI with two indistinguishable possession histories but different private next calls. With identical randomness it should prepare the same defense until it can observe a difference. Give a familiar pairing a concrete benefit such as better timing on a lob. Check that pair, lineup and team familiarity never award the same benefit three times.

**Still open** — How quickly tendencies and chemistry change, how conflicting instructions resolve, and when fast simulation should pause. No formulas or tuning values approved. No match engine or Studio test yet.

## Season controls

**Confirmed.** A full season includes offseason activities such as Summer League. Managers can play a phase, simulate it, or immediately simulate everything remaining. They can mix these choices within a save.

**Proposed behavior.** Offer Sim Phase, Sim To and Sim All from the calendar. Sim Phase completes the current phase. Sim To stops before the chosen event. Sim All finishes the current cycle and returns control before the next offseason begins. Include a stop button and a brief summary of important changes. Run skipped events under the same rules as watched events. Keep Summer League stats separate from regular-season totals.

**Example.** Draft Pratama, set his role, skip Summer League and resume at training camp. His playing time, development opportunities and health should reflect what happened while the manager was away. Johnson's minute limit still applies.

**Checks.** Compare a fully delegated year against advancing phase by phase with the same instructions and random inputs. Results, player history and roster transactions should agree. Stop and resume without duplicating a game or draft pick. A fully automated run with valid fallback choices should finish without prompts.

## Automation, saves and difficulty

**Approved direction.** Managers can protect players and picks, restrict trades, set spending limits and specify training priorities for staff. Offer Standard saves with manual save and reload, and Ironman with automatic saving and no voluntary rewind. Offer difficulty presets with individually adjustable simulation settings. Use playable defaults.

**Proposed rule order.** Apply league eligibility and availability first. Then enforce the manager's hard limits, then try to satisfy preferences. For example, a request for a center cannot override a protected pick. Ignore a deal that violates a limit and include the reason in the recap. For a mandatory draft pick, use the next available name on the manager's list, then the chosen fallback. Where a mandatory decision has no allowed option, pause and explain the conflict. Offer a check for known conflicts before starting Sim All.

**Proposed tests.** Protect Carter and a first-round pick. Verify that neither moves under Sim All, even with aggressive trade settings. A protected player may still reject a contract. Trade protection alone cannot force a renewal. Recovering an interrupted Ironman save should retain completed events exactly once. Check that an AI negotiation difficulty change leaves a match with identical players, tactics and randomness unchanged.
