# 06 v2: detailed hands (hook + gag)

Owner asked (2026-12-08) for more detailed hands in a separate copy. v1 (`scenes_knuckles.py`, `out/knuckles.mp4`) is untouched.

## Files
- `scenes_knuckles_v2.py` (copy of `scenes_knuckles.py`, + `hands_v2`, `held_hand`, `grip_fist`, `relaxed_hand`)
- `render_knuckles_v2.py` → `out/knuckles_v2.mp4`, `out/knuckles_v2_sheet.png`, parts in `out/knuckles_v2_parts/` (copied from v1, only `hook` and `out` re-rendered). Audio reused: `out/knuckles_audio.wav`.

## Surface anatomy used (drawing references, rough guides, not measured data)
- Palm (wrist to knuckles) about as long as the middle finger; finger segments shorten tip-ward in roughly 3:2 steps.
- Knuckles (MCP) form an arc with the middle knuckle furthest out; fingers lean toward the middle finger.
- The finger web reaches about the middle of the first finger segment, so the knuckle sits inside the "palm" outline seen from the back.
- Thumb tip reaches about halfway along the index finger's first segment; the nail covers about the distal half of the last segment.
- Sources: [Tuts+ hand anatomy fundamentals](https://design.tutsplus.com/tutorials/human-anatomy-fundamentals-how-to-draw-hands--cms-21440), [Proko hand bones](https://proko.com/course-lesson/how-to-draw-hand-bones-anatomy-for-artists/notes), [Chest of Books: the fingers](https://chestofbooks.com/arts/drawing/Anatomy/The-Fingers-Anatomy-Masses-Movements-Fingers-Creases.html), [anatomy4sculptors](https://anatomy4sculptors.com/?p=38936), plus the vault note [[Hand and finger joints]] (OpenStax hand bones).

## How the hands are drawn (revision 2, after owner feedback "too rough, show all the fingers")
- **Drawn at full output resolution** (1080x1920, 4x finer than the 270x480 canvas) after the x4 upscale, with 6-tone banded cylinder shading, 2-3 px outline, nails with shadow and white free edge, joint creases and knuckle highlights. The canvas pass only removes the old hand blobs (sleeves kept).
- **New pose: the fist holds only the index finger** (as in the Kawchuk MRI, one finger pulled), so all fingers show:
  - Held hand = person's left (viewer's right), back of the hand to the viewer: index finger straight into the fist (crease at the middle joint), middle / ring / little fingers relaxed and slightly curled with nails showing, knuckle arc (middle furthest out), extensor tendons, thumb along the top with nail.
  - Gripping fist = person's right (viewer's left): four curled fingers side by side over the index finger, bent middle knuckles on top, nails on the tucked tips, thumb across the top, back of the hand running to the wrist.
- Pull shortened (fist moves ~0.6 world px) so the index finger never looks stretched; pop star at the held index knuckle.
- Hands in transit (0.4-0.8 s, 41.45-41.85 s, 42.9-43.55 s): back of the hand, fingers together and slightly curled, thumb on top.
- Camera: hook push-in z 1.3 -> 1.5 (centre y 196, hair stays below the caption); gag push-in to z 1.45 (41.35-43.6 s, exactly z 1.0 again by 43.6 s). Frame 0 unchanged (0 px vs v1).
- Style note: the hands are smoother than the pixel-art avatar around them (owner's request).
