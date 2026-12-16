---
date: 2026-12-13
status: experiment
tags: [roblox, prompt-testing, lessons]
---

# Dungeon Divers — Unclear prompt test

> [!important] Next time, ask before building
> When a game prompt leaves the direction open, the AI should ask me what I have in mind, summarize my answers in a short brief, and wait for me to confirm it before starting a prototype.

## What happened

**Original prompt**

> make me  a  simple rpg dungeon divers game

The AI chose an offline browser game with top-down pixel art, turn-based combat, three floors and a boss. It worked, but the design missed what I had in mind. I’m planning a Roblox game. The camera, art style, combat, and player count are still open.

[Open the browser experiment](file:///D:/Projects/pixel-studio/out/Dungeon%20Divers.html) · [Source folder](file:///D:/Projects/pixel-studio/dungeon-divers/)

**Lesson for the AI** — “Simple” describes scope. It leaves the player experience open. Don’t carry choices from this experiment into the Roblox project without asking me.

## Questions to ask me first

1. What should a player do in the first minute, and what should make them want another run?
2. What games or images come close? Which parts should we keep or avoid?
3. What camera, visual style, and pace do I picture? How should combat feel, if there is combat?
4. Who plays together, and which devices should we design for first?
5. What’s the smallest playable example that would let me judge the idea?

Ask only what’s still unclear. If I’m unsure, offer two or three short concepts with different gameplay. Let me choose before writing code.

## Suggested Roblox workflow

Keep the director in the main chat. Bring in one specialist at a time as needed.

| Role | Handoff |
| --- | --- |
| Director | Ask the questions above. Summarize the vision, open decisions, and what to leave out. Get my approval. |
| Game designer | Describe one minute of play, including one meaningful choice, a consequence, and a way to try again. |
| Roblox gameplay developer | Build the smallest playable version in Studio with Luau and simple shapes. Keep rewards and shared game state on the server. |
| Level and UI designer | After I play and approve the feel, polish one room, its controls, and feedback as a visual reference. |
| Independent playtester | Compare the build with the brief. Test the target devices, failure and retry, and two clients if multiplayer matters. Record what happened and how to repeat each issue. |

**Decision after the first playtest** — Would I willingly play that minute again? If the answer is no, revise the main interaction before adding more rooms, progression, or a shop.

Roblox Creator Hub · [Client-server runtime](https://create.roblox.com/docs/projects/client-server) · [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)

## One feature at a time

A prompt can cover a prototype, one feature, a small adjustment, or a bug fix. Stop at the requested scope. Use the full concept questions above only when planning a new game.

1. **Director** — Read the existing project and design decisions. Identify what should change and what should stay the same. Ask only about missing choices that would materially change the result.
2. **Developer** — Describe how to tell when the feature works. Implement the smallest playable version in the existing project. Involve a designer only if the feature needs one.
3. **Playtester** — Check the new behavior and related existing mechanics. Report what was tested and what still needs a Studio playtest.
4. **Owner** — Try it and give feedback. The next prompt can refine this same feature. Wait for a request before expanding the scope.

### Example across three prompts

- “Add a dash to the current movement system.” If the direction is unclear, ask whether it follows movement input or the camera.
- “Make the dash shorter and give it a two-second cooldown.”
- “Add a mobile dash button and show when it’s ready.”

Each prompt has its own stopping point. For the second prompt, check that an immediate second dash fails, another dash works after two seconds, and normal walking and jumping still work.
