# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# pixel-studio

Makes ~45 s pixel-art "what happens to your body if…" YouTube Shorts (9:16, 1080x1920, 30 fps, loops; keep under 60 s).
Owner: Jericho.

## Obsidian vault (access granted — read and write)
`C:\Users\User\Documents\Obsidian Vault\YT Channel\` (added as an extra directory in `.claude/settings.json`).
- `Index.md` — **start here**: one table of all videos (status, file, body area) and an anatomy-coverage table (which note covers which structures). Read it first and open only the notes you need; pass agents the specific note paths instead of "read the vault".
- `Style guide.md`, `Studio pipeline.md`, `Channel idea.md`, `Tools & licences.md` — channel-level notes; read the style guide before a new build.
- `Anatomy/` — owner's anatomy/biology study notes (one note per organ/system, e.g. `Breathing.md`). The anatomist reads these first. Agents may **add** new notes here but never edit the owner's. The image-scout's notes have `author: claude` in their frontmatter; when a category already has an owner note, its images go in `Anatomy/<Category> (images).md`. Reference images live in `Attachments/refs/anatomy/` (reference only, never in videos).
- `Videos/NN <topic>.md` — one note per video (frontmatter `status`, hook, twist, final beat sheet, sources, file/code paths, what review caught). Check existing numbers before picking the next `NN`; a video may already have a `research` note — update it rather than creating a new one.
- `Attachments/` — frame strips / contact sheets embedded in notes (`![[name.png]]`). Copy the final contact sheet here as `<topic>-vN-frames.png`.
- Use Obsidian wikilinks (`[[Breathing]]`) between notes.

## Studio workflow (you are the director)
Run the 6 subagents (`.claude/agents/`) in order, one at a time. This overrides the 4-role pixel-shorts-studio skill.
1. `ideator` → 5 ranked topics. **Stop and let me pick.**
2. `storywriter` → beat sheet + fact table with sources + "anatomy to brief" list. **Stop and let me approve.**
3. `image-scout` → searches the web for reference images of every structure in the "anatomy to brief" list, saves them to `Attachments/refs/anatomy/` and writes the category image note in `Anatomy/` (front view + close-ups, source and licence per image). Then go straight on to the anatomist (trial review ended 2026-12-07); stop only if it reports nothing usable for a structure the beat sheet needs.
4. `anatomist` → anatomy brief from the vault and the image-scout's refs (then trusted sources): what each organ/cell looks like, where it sits (front view: person's left = viewer's right) inside the avatar's body, its neighbours, motion, how to explain it. Flags anatomy mistakes in the beat sheet (e.g. a route that can't happen, a loop pose that can't match). Show me any flags; otherwise go on.
5. `animator` → builds and renders the MP4 from the beat sheet + anatomy brief with the engine in this folder.
6. `reviewer` → checks the finished video frames (fresh context, only gets the MP4 + beat sheet + fact table + anatomy brief). It can't hear audio — I check sound myself.
   Send blockers/should-fixes back to `animator`. **Max 2 review rounds.** If I say ship it, stop the review and deliver.
Finish with: MP4 path, what the reviewer caught, remaining nits, sources. Write/update `Videos/NN <topic>.md` in the vault.
7. **Lessons (director, every video, no agent):** so the studio keeps improving —
   - Add a `## Learned on [[NN <topic>]]` section to the vault `Style guide.md`: what went well, what went badly → new rule.
   - Anything the reviewer or anatomist caught that had already come up before (or the animator's "Lessons proposed") → add a one-line rule to the **Lessons** section of the agent that should have prevented it (mostly `animator.md`; also `reviewer.md` repeat-offender checks, `storywriter.md`, `image-scout.md`). Merge with existing lines; keep each list short.
   - Record the animator's "Detail upgrade" and "Next upgrade" in the video note, and pass "Next upgrade" to the next animator brief.
   - Move the minimum bar below (and in `animator.md`) to the new video, tick it off in `Channel idea.md`, update `Index.md` (videos table, anatomy coverage, latest = minimum bar), and tell me in one line what changed in the agents.
8. **Commit (director, every video):** once the lessons are in, commit the video's work in this repo (local git on `main`, set up 2026-12-10): `git add -A` then `git commit -m "NN <topic>: shipped"` That covers the new trio, the briefs in `out/<topic>/` and the agent lesson edits. Renders in `out/` are ignored, and the vault is not in this repo. Check `git status` first, and don't push: there is no remote.

**A/B storywriter test (done).** 07 sunburn A (`out/sunburn.mp4`) vs B (`out/sunburn_b.mp4`): on 2026-12-10 I chose B's storytelling. Its Shorts retention rules are now part of `storywriter.md` (hook caption on frame 0, muted-first, open loops and numbered steps, a change every 2–4 s, last caption leading into the hook), and `storywriter-b` was retired (it's in git history). B's tank top and visible sun were topic visuals, not house look. The `_b` files stay as the reference for the caption and loop code.

## Style ("clean cross-section" + channel avatar)
Dark grid bg (#0e1219 / grid #161c27). Zoom levels outside → inside → outside. Particles (cells, molecules) do the storytelling. Colour change over time + time-skip/stage HUD ("▶▶ HOUR 3", "▶▶ STRUGGLE PHASE"). Small labels with leader lines. Slice-wipe transitions. Loop back to the first frame. Font Silkscreen (fonts/). Draw 270x480, scale x4 nearest. Captions 1–2 short lines at top until there's a voiceover. Audio: soft lo-fi + gentle SFX synthesized in numpy. Blood is dark red → bright red, never blue.

**Channel avatar.** `avatar.py` is the channel's reusable character (variant A "teal hoodie" is the default, variant B "amber tee + curls" is kept for later). It is the only character: no other mascots, no faces on organs, no speech bubbles or dialog boxes. Its expressions carry the emotion (hold/strain, surprised, gasp, relieved, smile); x-ray mode shows the organs inside it.

House look (put it in the animator brief from the first build):
- **Grand opening (~4–5 s):** frame 0 is the neutral, clothed avatar with the hook caption already on screen (readable with the sound off; since 2026-12-10). It does the hook action (e.g. inhale → hold face), a scanner line peels clothes → ribs → organs, a heartbeat or tension builds, then flash + bass drop + dive into the organ.
- **Story, not a lesson (owner, 2026-12-09):** tell it like a teacher who hooks the class with a story, not one reading the textbook. The avatar has a problem in the first 2 s, the hook is a mystery question, beats link with "but/so" (never "and then"), tension builds to a struggle, the answer is held back until the twist reveal, captions are present tense to "you", and it ends on a feeling or gag, not a summary. Cells act by what they do, never with faces or speech. On top of that, B's retention craft (2026-12-10): captions alone carry the story with the sound off, open loops tease the reveal (numbered steps when there are several), the picture changes every 2–4 s, and every line earns the next. Details in `.claude/agents/storywriter.md`.
- **Easy explanation:** one idea per beat; each caption block on screen ≥3.5 s (~3 words/s); max 2 labels per scene; plain word first with the science word small ("voice box (glottis)"); one everyday comparison per idea where it helps (e.g. "a smoke alarm that rings with air left"); cut side facts.
- **Detail builds up inside each video:** simple at the start, richer as the camera zooms in, densest in the deepest inside scenes (3–4 tone shading, textures, sub-structures), lighter again on the way out.
- **Each new video is more detailed than the last.** The latest video is the minimum bar; currently `scenes_floaters.py` (10, rotating globe in a fixed socket, layered retina with branching relay cells, rods and cones, pigment tiles and two red-cell streams, one curve shared across three views). Previous detail in `scenes_sweat.py` (09: armpit skin cutaway with working sweat glands, skin surface with hair cuticle, cocci and rods; deepest scene one whole bacterium edge to edge via `kit.cell_interior`: mesh wall, two-layer membrane, rocking gate, ribosomes, DNA tangle, enzymes). Earlier steps: 08 `scenes_bruise.py` (shin cutaway with fat lobules, periosteum and osteon-ringed tibia drawn with the any-zoom `kit.Cells`; deepest scene inside one macrophage, edge to edge, with nucleus pores, rough ER with ribosomes, Golgi, mitochondria, lysosomes, digesting vesicles, ferritin; molecule-level haem → biliverdin → bilirubin), 07 skin cutaway with four epidermal strata and DNA helix, 06 finger-joint cutaway with cartilage zones, 05 gut wall layers, 04 head section with meninges, 03 v2 `scenes_breath2.py`.
- **Inside scenes:** packed with neighbouring organs, vessels with flowing cells, and tissue. Very little bare grid, but always dimmer than the subject and the text.
- **Avatar cameo:** while the full avatar is off screen in inside scenes, a small avatar portrait top-right shows its expression building with the story (breath2: 5.5–32 s, calm → tense → sweat → strain), so the character never disappears. Keep it inside the safe zone (above y 900).
- **Mini-map:** a "you are here" mini-map top-left during inside scenes (`avatar.mini_icon` + `mini_xy`). The time HUD stays on until the last beat, then fades so the loop frame has no HUD.
- **From references (2026-12-03):** big bold 2-line captions with a yellow key word; one named meter top-left through the inside scenes; colour-coded stage HUD with progress dots; optional climbing counter; blurred foreground particles for depth; deepest scene bright and filled edge to edge with layered tissue; dither dissolve as an alternative transition; everyday relatable hook, optional gag payoff. Details in `.claude/agents/animator.md` and the vault Style guide.
- **Ending:** zoom back out, reverse scan (organs → ribs → clothes), relieved/smile, settle into exactly frame 0. The last caption leads into the hook caption, which is back on screen before the last frame (07 B: "Skin alarms are slow. / Hats aren't." → hook at 43.7 s).
- **Anatomy:** front view (person's left = viewer's right), following the anatomy brief.
- **Shorts safe zone + text size from the first build:** nothing important below y 1620 or right of x 950 (in y 900–1600) at 1080x1920; label cap height ≥ ~24 px (font size ≥40, key labels 48).

## Engine
Python + Pillow + numpy + scipy (stomachgrowl onwards use `scipy.ndimage`), ffmpeg on PATH (`pip install pillow numpy scipy`, `winget install ffmpeg`). No tests or build step; the contact sheet is the check.

```
python render_floaters.py --sheet         # contact sheet -> out/floaters_sheet.png, frames -> out/floaters_frames/, prints loop check
python render_floaters.py                 # render all scenes (FLOATERS_WORKERS defaults to 1), concat, add audio -> out/floaters.mp4
python render_floaters.py light shadow    # re-render only these scenes, then concat + audio again
python render_floaters.py --audio         # rebuild out/floaters_audio.wav
python avatar_sheet.py [A|B]              # avatar design sheet -> out/avatar_sheet.png
```
Every `render_<topic>.py` from breath2 on takes the same arguments. (`render_gum.py` / `render_breath.py` have no `--audio` flag. `render.py` (01) takes no arguments: it renders everything into the repo root.)

**Shared helpers live in `kit.py`** (since 2026-12-10): backdrop/`compose`, `YY`/`XX`, Bayer dither (`BAY`, `BAYER4`, `BAYF`), `floaters`, `cam`/`cam_inv`, `erode`, `fade_top`, `put_inset`, `lab`, `grid_world`, `_masked`, `View`, `shade4`/`tint`/`dimm`/`dith`/`vor`/`cell_col`/`hsh`/`pl2`, `LBIG`/`LSM`, `_keys`, `fg_particles`, and since 09 `cell_interior(view, spec)` (inside of any cell from a parameter list). New scene files import them from `kit`, never from an older `scenes_*.py`. They were moved unchanged and the old files re-import them, so every video from 02 on renders through `kit.py`: don't change a helper's behaviour there. If a video needs it different, copy it into the new scene file. Organ drawing is still imported from older files (`scenes_stomachgrowl` as `GR`: `gut_section`, `ribs_layer`, `spine_bone`, `fed_state`; `scenes_gum`: `bd_body`, `BODY_FILL`, `BODY_LINE`) until `body.py` exists. Per-video widgets (`draw_cameo`, `draw_mini`, `draw_hud`, `draw_meter`, `draw_captions`, `label_set`, `body_view`) depend on each video's tables and get tweaked every time, so they stay in the scene file and are copied from the latest video.

How a video script is structured (see `scenes_floaters.py`; `scenes_breath2.py` is the simplest example):
- `SCN = [(name, t0, t1), ...]` is the timeline; captions, highlight words and which scenes open with a slice wipe are tables next to it.
- `frame(t)` returns the full 1080x1920 PIL image for absolute time `t`; each scene function draws at local time on the 270x480 canvas, which is then scaled x4.
- The body is the avatar (`avatar.draw_avatar(..., organs=callback, xray=, breath=, expr=)`): the avatar draws its back layer, calls the scene's organ callback, then draws its front layer. Organs are polygon constants in avatar world coords (anchor `BODY_C` (135,240)); `anchor_from_cam` keeps the avatar in step with the scene camera. Expensive static backgrounds are pre-rendered once at import.
- Per-video colours live in a local dict next to the shared palette `P` from `lib.py`.
- Loop: the last frame must equal frame 0 pixel for pixel — `--sheet` reports the diff. Keep the avatar's blink and any time-varying effect out of frame 0.
- Audio scripts write a WAV of exactly the video length and wrap SFX tails to the start so the audio loops too.

Files:
- `lib.py` shared helpers (palette `P`, `font`, easing/`mix`, sprites, `smooth_path`/`densify`/`tube`, `label`, `caption`, `hud`, `meter`) — reuse, don't rewrite.
- `kit.py` shared drawing helpers moved out of the older scene files (see "Shared helpers live in `kit.py`" above).
- `avatar.py` the reusable channel avatar (`draw_avatar`, `avatar_layers`, `anchor_from_cam`, `world_to_screen`, `ANCHORS`, `EXPRESSIONS`, `idle_blink`, `mini_icon`, `mini_xy`; deterministic, cached). `avatar_sheet.py` builds its design sheet.
- `scenes_floaters.py` (10) is the current reference for the DRIFT meter, layered retina, gaze, scan and loop. `scenes_sweat.py` (09) retains the posed-arm code (story rules plus B's hook-on-frame-0 caption and loop code, WMI patch and 1-worker default built in; `SWEAT_WORKERS`; posed arms, head tilt and a navy-free scan at runtime). `scenes_bruise.py` (08) predates both. `scenes_sunburn.py` (07) was the first one built on the story rules. `scenes_breath2.py` + `audio_breath2.py` + `render_breath2.py` = 03 v2, the original template for the avatar opening, scanner reveal, easy captions and detail build-up. `scenes_breath.py` (03 v1) holds the detailed organ drawing and shading helpers v2 imports. `scenes_gum.py` (02) and `scenes.py` (01, older flat layout writing to the repo root) are earlier references.
- New video → copy the latest video's trio (currently `scenes_floaters.py` / `audio_floaters.py` / `render_floaters.py`; breath2 is the original template) as `scenes_<topic>.py` / `audio_<topic>.py` / `render_<topic>.py`, outputs under `out/<topic>*`, briefs (`beat_sheet.md`, `fact_table.md`, `anatomy_brief.md`) under `out/<topic>/` (a remake: `out/<topic>_vN/`, e.g. breath v2 → `out/breath_v2/`). Review frames go in `out/<topic>_reviewN/`.
- Render pipeline: one MP4 per scene (raw RGB piped to ffmpeg, libx264 crf 18), concat with `-c copy`, add audio with `-c:v copy`. Check a contact sheet before the full render.
- Render gotchas (from `render_sunburn.py`; `render_bruise.py`, `render_sweat.py` and `render_floaters.py` use the same loop design, last scene `settle`):
  - Loop seam: the first scene (`hook`) and the last scene are encoded at constant `-qp 15`, and the last scene's final frame is forced to a keyframe, so frame 0 and the last frame decode to the same pixels. The last scene is called `end` in breath2–knuckles but `settle` in sunburn: the name in `render_part` must match the last entry of `SCN`. After a full render, `loop_check_mp4` compares the decoded first and last frames.
  - When copying the trio, update the hard-coded values: `SHEET_T` (contact-sheet timestamps), the last-frame index in `loop_check_mp4` (`1349` = 45 s × 30 − 1), and the `floaters` paths/imports.
  - This machine: importing scipy can hang on a Windows WMI query, and free RAM is low. `scenes_sunburn_b.py` patches `platform._wmi_query` before importing scipy, and `render_sunburn_b.py` runs 1 worker by default (`SUNBURN_B_WORKERS`). Copy both if a render hangs or runs out of memory.
  - The WAV is rebuilt only with `--audio` or when it is missing. After editing `audio_<topic>.py`, pass `--audio`.
  - A partial re-render (`render_x.py scene1 scene2`) still concatenates every part, so the other scenes' parts must already be in `out/<topic>_parts/`. Up to 4 scenes render in parallel.
- Planned: move the organ constants out of the scene files into a shared `body.py` that fits `avatar.py`, so each video doesn't redraw the anatomy.

## Rules
- Health claims need a review paper, PubMed/NIH or major clinic source. Twist/myth-bust > scare. No treatment advice.
- NCBI Bookshelf/StatPearls and PubMed block automated fetching (captcha). For full text use Europe PMC (`https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML`) or OpenStax; mark anything only seen in a search summary as unverified.
- Competitor @8bit_sciences: never copy their topics' framing or visuals.
- Save my plan usage: one agent at a time, don't loop beyond 2 review rounds. Models and effort are set in each agent's frontmatter (2026-12-10): ideator haiku/medium; image-scout sonnet/medium; storywriter, anatomist, reviewer sonnet/high; animator opus/high (try `xhigh` only when a build keeps failing). Don't move the reviewer, anatomist or image-scout to haiku: they judge pictures and anatomy.

## Agent skills

### Issue tracker

Issues and specs are local markdown files under `.scratch/<feature>/` (no git remote). See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root, created lazily. See `docs/agents/domain.md`.
