# AGENTS.md

Instructions for Codex in this repo. Claude Code works here too, from `CLAUDE.md`. That file is the single source of truth for both: this one only says how to follow it in Codex. Don't copy rules from there into here.

## Read first, every session
1. `CLAUDE.md`, all of it: workflow, style, engine, render gotchas, rules.
2. In the vault, `C:\Users\User\Documents\Obsidian Vault\YT Channel\`: `Index.md`, then `Style guide.md` before a build.
3. The latest video's trio, named in `CLAUDE.md` as the current reference.

The vault is outside this folder. If you can't read or write it, ask me for access. Don't work around it or carry on without it.

## Running the studio in Codex
- "Start the next video" means: run "Studio workflow" in `CLAUDE.md` from step 1. You are the director.
- The "subagents" are role files: `.claude/agents/<role>.md`. Before each step read that file in full, including its Lessons, and do the role yourself, one at a time.
- Ignore `tools`, `model` and `effort` at the top of those files. Where they name a Claude tool (WebSearch, WebFetch, Read, Bash), use your own equivalent.
- Stop and wait for me where the workflow says so: after the 5 topics, after the beat sheet, and when the anatomist flags a mistake.
- Contact sheet (`--sheet`) and loop check come before the full render.

## Review runs in a new chat
Whoever built the video must not review it. When the MP4 is ready, stop and give me the paths to the MP4, beat sheet, fact table and anatomy brief, plus the topic and round number. I'll open a new chat for the review and bring the findings back.

If I ask you to review a video, you are only the reviewer: follow `.claude/agents/reviewer.md`, skip the "Read first" list above, use only the files I give you, and write nothing outside `out/<topic>_reviewN/`.

## Sharing the repo with Claude Code
- Run `git status` before you start. If there are changes you didn't make, ask me before touching those files.
- The lessons step updates the same files Claude uses: `CLAUDE.md`, `.claude/agents/*.md` and the vault. Don't start a separate set.
- Keep `author: claude` in the frontmatter of new image notes in `Anatomy/`. It marks them as agent-written; notes without it are mine and must never be edited.
