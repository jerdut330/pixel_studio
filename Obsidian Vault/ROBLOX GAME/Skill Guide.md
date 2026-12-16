# Roblox skill guide

[[ROBLOX GAME/Index|Index]] · [[ROBLOX GAME/Hoop Legacy/Current Progress|Current Progress]] · [[ROBLOX GAME/Lessons|Lessons]]

## How to ask

In Codex, open the Roblox project and describe the outcome. Codex can choose matching skills automatically. To request a specific skill, type its exact name with `$` in your message. Add the scope and what you want back.

> Use $roblox-game-design to compare two ways a five-minute season could work. Show what the manager decides each minute and what the game handles automatically. Keep it in chat and stop before coding.

To request a second opinion, add “Have a subagent independently check the timing assumptions and report where the plan breaks.” One focused question usually needs only one agent.

## Choose a skill

The examples below are prompts you can copy. They illustrate possible tasks and leave game decisions open.

| Goal | Prompt |
| --- | --- |
| Decide what the player does | Use `$roblox-game-design` to sketch the first minute as a team manager. List the choices I still need to make. |
| Check an engine detail | Use `$roblox-docs` to check how Roblox handles safe areas on phones. Link the official guide. |
| Test one idea cheaply | Use `$roblox-prototyping` to plan a small test of whether players can follow a fast season. Define success before building. |
| Tune numbers | Use `$roblox-game-balance` to compare two player growth curves over ten seasons. Show assumptions and outliers. |
| Decide where code belongs | Use `$roblox-architecture` to explain which roster decisions belong on the server and what the client should display. |
| Write or fix a script | Use `$roblox-luau` to fix a type error in the standings module. Keep the ranking rules unchanged. |
| Build a gameplay feature | Use `$roblox-game-systems` to implement the approved reward rules and prevent a duplicate payout. |
| Build an interface | Use `$roblox-ui` to adapt the roster screen for phones while keeping player names readable. |
| Design a screen that feels like a game | Use `$hoop-legacy-game-ui` to design the Hoop Legacy team select screen as a place. The live copy is the [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|game UI skill]] in this vault and it learns from owner feedback. |
| Verify a change | Use `$roblox-testing` to test ties, late joins and disconnects. Separate local results from checks still needed in Studio. |
| Set up development tools | Use `$roblox-tooling` to compare Script Sync and Rojo for this project. Explain the tradeoffs without changing the setup. |
| Create or revise franchise logos | Read the vault skill [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-logos/SKILL|hoop-legacy-logos]] for logo direction, scoreboard checks, and exports. |

## Working efficiently

- Start with the skill that answers the current question. Open its `SKILL.md` and only the references needed. Add a second skill for a distinct question, such as using balance to check a design's timing.
- Follow the owner's scope and [[ROBLOX GAME/Hoop Legacy/Game Vision|confirmed decisions]]. During an interview, keep proposals separate from approvals. Confirm the brief before building.
- Check the installed list above when a guide mentions another skill. If it is missing, use the closest available guidance and state any gap. Check changing platform details against official Roblox documentation.
- Studio MCP is connected to Claude Code for `D:\Projects\DM` since 15 December 2026. Connect other folders separately. The docs skill can use official web sources. Without a connection, Studio checks are manual. Label simulations, local tests and Studio observations separately. Cloud uploads, publishing and tool installs in the examples are separate actions.

## Carry findings into future work

1. **Before work** — For direct work and subagent work, read the index and current progress, then check [[ROBLOX GAME/Lessons|Lessons]] and the relevant feature note. Apply earlier findings and reuse checks for known failures. Treat unverified ideas as test hypotheses.
2. **When splitting a task** — The lead gives each specialist one question, the relevant files, what may change, the skill to start with and how to check the result. Include the relevant prior findings, failed approaches and checks in the handoff. Keep edit areas separate. For example, one person can model season timing while another independently checks the math.
3. **After the work** — Record what changed, what was tested and what still needs Studio. Ask subagents to report the same evidence. If a step failed or saved effort, include the old approach, the change and evidence. Skip routine diary entries.
4. **After verification** — Keep detailed results in the feature note. The lead verifies subagent evidence, merges overlapping findings and records each reusable lesson once. Link the feature note for details. If the result shows a better way to choose or combine skills, update the relevant line here. Correct or retire advice when later tests contradict it.

Use this short format in [[ROBLOX GAME/Lessons|Lessons]] when a finding will help again.

> **Date and skill** — When does this apply?  
> **Observation** — What failed or cost time?  
> **Better approach** — What should the next agent do first?  
> **Evidence** — Which check proved it, and what remains unverified?

Keep project improvements in the vault so a later update can replace the GitHub files without losing them. This process runs during project work. It does not train the model or run in the background.

See [[ROBLOX GAME/Hoop Legacy/Design Tools|Hoop Legacy design tools]] for project-specific visual guidance.

## Installation record

Installed for this project on 2026-12-13 under `D:\Projects\roblox studios\.agents\skills`. Each folder contains its own instructions. Both MIT license files are in the skills directory.

- [emiliancristea/roblox-dev-skills at 835e42c](https://github.com/emiliancristea/roblox-dev-skills/tree/835e42c92e1ee1dacab6dd77a6a12140e6291873/.agents/skills) provided design, docs, prototyping and balance.
- [EL4CTEO/roblox-skills at 726361b](https://github.com/EL4CTEO/roblox-skills/tree/726361be30971bc58076b9fc0d3b71b089c1e54c/skills) provided architecture, Luau, game systems, UI, testing and tooling.
