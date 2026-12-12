# AGENTS.md

Instructions for Codex in this repo. Claude Code works here too, from `CLAUDE.md`. That file is the single source of truth for both: this one only says how to follow it in Codex. Don't copy rules from there into here.

## Read first, every director session
1. `CLAUDE.md`, all of it: workflow, style, engine, render gotchas, rules.
2. In the vault, `C:\Users\User\Documents\Obsidian Vault\YT Channel\`: `Index.md`, then `Style guide.md` before a build.
3. The latest video's trio, named in `CLAUDE.md` as the current reference.

The vault is outside this folder. If you can't read or write it, ask me for access. Don't work around it or carry on without it.

## Running the studio in Codex
- "Start the next video" means: run "Studio workflow" in `CLAUDE.md` from step 1. You are the director.
- The director stays in the main chat. Run one separate Codex subagent per production role, in workflow order. Only one may be working at a time. Resume the same role for revisions when available. Keep the reviewer in a new chat as described below.
- Before each step, read `.claude/agents/<role>.md` in full, including Lessons. Start that role with a fresh context (`fork_turns="none"`). Give it the role file to read, the relevant studio rules, owner decisions, specific input paths and allowed outputs. Use Codex equivalents for Claude tools and the Codex settings below instead of the Claude frontmatter.
- A subagent does only its assigned step. Read the full role file and relevant references, then return the result, paths, sources and any flags to the director. Do not repeat director setup, delegate, advance the workflow, ship or commit.
- The director waits for each role to finish and checks the handoff. Stop for my topic choice, then for approval of the beat sheet, fact table and anatomy list. Keep the image-scout and anatomist stops in `CLAUDE.md`. Pass the approved story, fact table, image notes and anatomy brief to the animator.
- Store the story and anatomy list in `out/<topic>/beat_sheet.md` and the sources and verification status in `out/<topic>/fact_table.md`. Use the same versioned folder as the other briefs for a remake.
- Contact sheet (`--sheet`) and loop check come before the full render.
- Only the director handles the video note, lessons and local commit, and only after I say "ship it". Never push.

| Codex subagent | Model | Reasoning effort |
| --- | --- | --- |
| ideator | `gpt-6.2-sol` | medium |
| storywriter | `gpt-6.3-astra` | high |
| image-scout | `gpt-6-astra` | medium |
| anatomist | `gpt-6.3-astra` | high |
| animator | `gpt-6.3-astra` | high |

## Review runs in a new chat
Whoever built the video must not review it. When the MP4 is ready, stop and give me the paths to the MP4, beat sheet, fact table and anatomy brief, plus the topic and round number. I'll open a new chat for the review and bring the findings back.

If I ask you to review a video, you are only the reviewer: follow `.claude/agents/reviewer.md`, skip the "Read first" list above, use only the files I give you, and write nothing outside `out/<topic>_reviewN/`.

## Sharing the repo with Claude Code
- Run `git status` before you start. If there are changes you didn't make, ask me before touching those files.
- The lessons step updates the same files Claude uses: `CLAUDE.md`, `.claude/agents/*.md` and the vault. Don't start a separate set.
- Keep `author: claude` in the frontmatter of new image notes in `Anatomy/`. It marks them as agent-written; notes without it are mine and must never be edited.
