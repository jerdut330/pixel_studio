# Game UI research

[[ROBLOX GAME/Hoop Legacy/Index|Hoop Legacy]] · [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|Game UI skill]] · 15 December 2026

**Question.** Why did our screens feel like a website, and what should a basketball manager game do instead?

**Short answer.** Web design aims for familiar and quiet. Game design aims for a world, a mood and a response to every press. A manager game still needs its numbers, so the answer is game presentation around clear comparisons.

## What we learned

| Finding | What it means for Hoop Legacy | Source |
| --- | --- | --- |
| Web UI keeps motion low and relies on standard parts such as forms and dialogs. Game UI treats movement, sound and a distinct look as part of the experience, even in menus. | Our forms, cards and menu bar were web parts. | [DevelopersIO comparison](https://dev.classmethod.jp/en/articles/game-ui-vs-web-ui/), one developer's experience |
| The NBA 2K15 menu lead describes treating the menu as a place, with a camera moving through it. | Give each screen a location in the franchise. | [2K15 designer portfolio](https://herms.tv/project-2k15.html) |
| NBA 2K24 used one arena setting that changed mood by mode. MyNBA had a colder front-office feel. Wipes tied the modes together. | One shared world, with a mood for each place. | [2K24 designer portfolio](https://www.herms.tv/project-2k24.html) |
| Football Manager 26 moved to tiles and cards. Reviewers complained of extra clicks, hidden comparisons, layered windows and lists that lost their place. One compared it to a business dashboard. | Do not hide facts needed for a comparison. Restore the manager's place in a list. | [Digitec review](https://www.digitec.ch/en/page/football-manager-26-is-floundering-in-an-interface-labyrinth-40507) |
| Madden 25 put the draft on a stage, with the pick walking out to hold up a jersey. | The draft is our biggest moment. The pick reveal is the right direction. | [EA deep dive](https://ea.com/games/madden-nfl/madden-nfl-25/news/gridiron-notes-madden-25-franchise-and-presentation), read through a search summary |
| Persona 5 kept to one signature red so it stayed distinctive. Players have also raised concerns about constant motion in the studio's menus. | Let team color lead. Allow reduced motion later. | [Persona 5 talk coverage](https://www.siliconera.com/?p=668266) and [PC Gamer](https://pcgamer.com/games/rpg/persona-and-metaphor-refantazios-ui-designer-is-open-to-accessibility-options-for-players-who-find-the-stylish-menus-overstimulating-that-is-something-we-understand-well-need-to-work-on-and-provide-in-the-future), read through search summaries |
| A good reward answers on press, shows its value, signals its size and gets out of the way. One developer suggests 60 to 150 milliseconds between its layers. | Starting point for the pick reveal. Tune it in Studio. | [DEV essay](https://dev.to/patilrb/the-reward-moment-is-the-product-43h6), one developer's opinion |
| Roblox advises showing what matters now, using size, color, space and movement to guide the eye, making buttons look pressable, and staying consistent. Too much movement confuses. | Matches one star and one decision per screen. | [Roblox UI and UX design](https://create.roblox.com/docs/production/game-design/ui-ux-design) |
| Roblox staff advise sizing by scale and testing in the device emulator. | Use for every Studio screen. | [Roblox staff tips](https://devforum.roblox.com/t/3074034) |

## Limits

- Mostly designer portfolios, reviews and opinion. No player study.
- We read about these games and did not play them or study their screens side by side.
- Nothing useful turned up on the menus of popular Roblox sports games. Looking at a few in person is the best next research step.

## Questions to test in Studio

1. Does the pick reveal still feel big when it moves, and is it still fun on the tenth pick?
2. Can a lineup board with faces compare players as quickly as our table?
3. Does a home place with large destinations slow down an experienced manager?
