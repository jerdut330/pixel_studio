---
name: hoop-legacy-game-ui
description: Design, build or review any Hoop Legacy screen, menu, HUD or UI motion so it feels like a game. Also use when the owner gives feedback on a screen, so the skill learns from it.
---

# Hoop Legacy game UI

**Version 1 · 15 December 2026.** Built from the owner's feedback and [[ROBLOX GAME/Hoop Legacy/Design/Game UI Research|game UI research]]. The first Studio test is the [[ROBLOX GAME/Hoop Legacy/Playtests/Pick Reveal Studio Test|pick reveal]], which also holds build tips. The owner called it "decent", so the direction holds with room to improve.

**A screen is a place, not a page.** The manager is somewhere in the franchise, with someone, about to decide something. The [mark-02e pick reveal](file:///D:/Projects/roblox%20studios/Design/mark-02e%20-%20Pick%20Reveal.png) is the benchmark.

## Run

1. **Read the [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/Verdicts|verdicts]]** and look at the benchmark image. Done when you can name which verdicts touch this screen.
2. **Write the moment** in four lines: where are we, who or what is the star, what does the manager decide, what should they feel. Done when the lines could not describe another screen.
3. **Compose the star and the decision first**, then add only the facts that decision needs. Done when every remaining fact changes the choice.
4. **Plan the beat**: what enters first, what answers a press, how the screen leaves. Done when each has a time and a sound.
5. **Run the checks** below on a picture at full size and at thumbnail size. Fix every failure before showing the owner.
6. **Show the owner and learn.** Follow the learning loop. The run is finished only when the verdict is logged.

## Rules

Each rule carries its evidence: **Owner** (they said it), **Studio** (we saw it work in a playtest), **Research** (a source supports it) or **Guess** (ours to test).

| Rule | Evidence |
| --- | --- |
| One star per screen. A character, crest or scoreboard fills at least a third of it. | Owner liked it on the pick reveal. The size is a Guess |
| Team color fills the stage, edge to edge. | Owner, from the pick reveal |
| Names and key numbers are oversized, heavy and slanted, like a broadcast. | Owner, from the pick reveal |
| One decision in front, with one to three big buttons. | Owner for few controls. The count is a Guess |
| Say it once. A number stands alone without a bar repeating it. | Owner |
| Keep the full draft class and the compact box score easy to reach. | Owner |
| Facts needed for one comparison stay on one screen. Returning to a list restores the manager's place. | Research, from Football Manager 26 complaints |
| A press answers at once with movement and sound. | Research |
| Big moments get a sequence. Routine actions stay quick, and every sequence can be skipped. | Research |
| Screens change with a sports wipe or a hard cut. | Research, from NBA 2K. Untested here |
| Text stays readable and meaning never depends on color alone. | Research |

## Turn web parts into game parts

These swaps are Guesses until the owner reacts to one.

| When you reach for | Build this |
| --- | --- |
| A top menu bar | A home place with a few large destinations, then one Back button |
| A grid of cards | One star, with the others waiting in line behind it |
| A dropdown | Large left and right arrows around the current choice |
| A form | One question at a time, answered by the coach or the player |
| A thin table | A lineup board or a draft board with faces, big numbers and few columns |
| A paragraph | One line of speech from the coach, scout or player |

## Places

Proposals for the first version. Facility art is paused, so start with flat color, light and one prop.

| Screen | Place | Star |
| --- | --- | --- |
| Team select | Arena tunnel | The club crest |
| Draft board and scouting | Draft stage | The prospect being considered |
| Pick reveal | Draft stage | The pick, done as the benchmark |
| Development plan | Practice court | The player, with the coach speaking |
| Home | Coach's office | The next decision |
| Roster | Locker room | The five starters |
| Game report and standings | Arena | The scoreboard |
| Rookie report | Empty arena after the season | The rookie and his year |

## Checks

- **Logo test.** Cover the game name. A stranger still says "that's a game".
- **Thumbnail test.** At phone size you can still see who it is about and what to press.
- **Three-second test.** A new player can say what they are deciding.
- **Squint test.** The star is the first thing you see.
- **Truth test.** Names, ratings and minutes match the notes.

## In Roblox

Use the project's `roblox-ui` skill for layout, safe areas, scaling, input and tweens, and ask the connected Studio for its current best practices before writing code. PC comes first. Test presses, motion and reading speed in Studio. A picture cannot prove any of them. Uploading images to the owner's Roblox account needs their yes.

Unslop, Impeccable, UI UX Pro Max and Design Taste may review spacing, contrast and wording. This skill decides the look.

## Learning loop

Run this whenever the owner reacts to a screen, or a Studio playtest shows something.

1. **Log it** in [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/Verdicts|Verdicts]]: date, screen, their words or what happened, the likely cause, and which rule it touches. Mark the cause as a guess unless they explained it.
2. **Change a rule only with evidence.**
   - The owner states a preference: add or change the rule now and mark it Owner.
   - A Studio playtest confirms a rule: mark it Studio.
   - Two verdicts point to the same unstated pattern: add it as a Guess and ask the owner.
   - A verdict contradicts a rule: rewrite or delete that rule. Keep the story in Verdicts.
3. **Prune.** Keep at most 15 rules. Merge overlaps, then drop the weakest Guess.
4. **Move the benchmark** when the owner prefers a newer screen.
5. **Raise the version** and add one line to the history in Verdicts saying what changed and why.

Silence is not approval. Log it as no verdict and leave the rules alone.
