---
tags: [workflow, claude, yt-channel]
---
# Studio pipeline

6 roles, run by Claude as the "director" (agents in `pixel-studio/.claude/agents/`, order set in its CLAUDE.md):

1. **Ideator**: pitches 5 topics, checks overlap with @8bit_sciences, ranks them → *I pick one*
2. **Storywriter**: ~45 s beat sheet (avatar opening, one easy idea per beat) + fact table with sources + list of organs/cells on screen → *I approve*
3. **Image scout**: searches the web for reference images of every organ/cell in the beat sheet (front view + close-ups), saves them to `Attachments/refs/anatomy/` and writes an image note per category in `Anatomy/` with what each picture shows and its source/licence. New category → new note; if I already have a note for it, it makes `<Category> (images).md` next to mine instead of editing mine. Reference only, never in videos.
4. **Anatomist**: looks at the image scout's refs and reads my anatomy/biology notes in `YT Channel/Anatomy/` (then NIH/OpenStax if needed) and writes the anatomy brief for the animator:
   - what each organ or cell looks like (e.g. kidney = bean shape; glomerulus = a ball of capillaries in a cup)
   - where it sits and what's next to it (front view: my left = the viewer's right)
   - how it moves
   - how to explain it simply
   It also flags anatomy mistakes in the beat sheet. It can add new notes to `Anatomy/` but never edits mine.
5. **Animator**: builds + renders the MP4 from the beat sheet + anatomy brief
6. **Reviewer**: fresh agent, only sees the finished frames; finds blurry text, overlaps, typos, wrong facts, wrong anatomy, broken loop, captions too short, too many labels → animator fixes (max 2 rounds; I can say "ship it" to stop early)

Reviewer can't hear audio → I check sound myself.

**After every video: lessons.** Claude writes a "Learned on" section in [[Style guide]], turns repeated review catches into rules in the agents' files (mostly the animator's Lessons list), and moves the detail bar to the newest video. The animator also reports its detail upgrade over the last video and one technique to try next time, so quality keeps climbing. (Added 2026-12-09.)

## Where things live
- Notes: this vault (`YT Channel/`)
- Engine code: `Projects/pixel-studio/`: lib.py (shared helpers), kit.py (shared drawing helpers every video uses, moved out of the old scene files 2026-12-10), avatar.py (channel avatar), fonts/; one scenes/audio/render trio per video: protein (scenes.py…), gum (scenes_gum.py…), breath v1 (scenes_breath.py…), breath v2 (scenes_breath2.py…), brain freeze (scenes_brainfreeze.py…), stomach growl (scenes_stomachgrowl.py…), knuckles (scenes_knuckles.py…; scenes_knuckles_v2.py = smoother hands), bruise (scenes_bruise.py…), sweat (scenes_sweat.py…, **the current reference**), sunburn (scenes_sunburn.py…; scenes_sunburn_b.py… = the B version that won the A/B storywriter test, reference for the hook-caption loop). Each new video copies the latest trio. Newer scene files import helpers from older ones, so the old files stay.
- Briefs per video: `Projects/pixel-studio/out/<topic>/` (beat_sheet.md, anatomy_brief.md); a remake goes in `out/<topic>_vN/` (e.g. `out/breath_v2/`)
- Agents: `Projects/pixel-studio/.claude/agents/` (ideator, storywriter, image-scout, anatomist, animator, reviewer; `storywriter-b` was retired 2026-12-10 after its rules moved into the storywriter)
- Reference images: `Attachments/refs/anatomy/`, listed per body area in `Anatomy/`
- Start here: [[Index]]

## Plan
- [x] Skill saved in Claude
- [x] Install Git for Windows → open the **Code** tab in the Claude desktop app
- [x] Set up the 4 agents in Claude Code inside `Projects/pixel-studio`
- [x] Added a 5th agent: anatomist (2026-12-02)
- [x] Added a 6th agent: image scout, collects reference images into the vault for the anatomist (2026-12-03)
- [ ] Fill `Anatomy/` with study notes (one note per organ works best, e.g. `Stomach.md`, `Kidney.md`). The image scout adds a note per body area on each video (6 so far, see [[Index]]).
- [x] A/B test: sunburn A (normal storywriter) vs B (`storywriter-b`) → B's storytelling won (2026-12-10); its rules are now in the main storywriter
- [x] Reusable channel avatar `avatar.py` with expressions, x-ray mode and mini-map icon (2026-12-03)
- [ ] Later: reusable `body.py` (organs fitted to the avatar) so each video doesn't redraw the anatomy
- [ ] Later (optional): localhost "office" dashboard with 4 desks. Needs the Claude Code CLI + Node.js. Portfolio project.

## Usage tips (plan limits are shared between chat and Claude Code)
- One agent at a time
- Model + effort per agent (set 2026-12-10 in each agent file): ideator Haiku/medium; image scout Sonnet/medium; storywriter(-b), anatomist, reviewer Sonnet/high; animator Opus/high (xhigh only if a build keeps failing)
- Max 2 review rounds
- Decline extra usage credits → never pay beyond my plan
