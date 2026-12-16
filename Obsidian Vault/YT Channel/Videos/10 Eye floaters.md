---
tags: [video, yt-channel]
status: shipped locally, independent review skipped, audio check pending
length: 45s
made: 2026-12-12
---
# 10 Eye floaters

**Hook** — Why does that **squiggle** / dart away when you look?

You try to catch a thread against a bright sky. You hold still, but it drifts on. Follow the same bend through the clear gel inside the eye, across the light-sensitive lining and back to the sky. You take one more shot at catching it.

**Twist** — In this example you see the shadow a clump of fibres casts on the retina. Glancing at it moves the clump, too. See [NEI on floaters](https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/floaters) and [Mayo Clinic on vitreous changes](https://www.mayoclinic.org/diseases-conditions/eye-floaters/symptoms-causes/syc-20372346).

## v1 · 2026-12-12

- [Video](file:///D:/Projects/pixel-studio/out/floaters.mp4) · 1080 × 1920 · 30 fps · 45 s · 1,350 frames
- From `D:\Projects\pixel-studio`, run `python render_floaters.py --sheet` for the contact sheet or `python render_floaters.py` for the full render. Use `--audio` to rebuild the score. `FLOATERS_WORKERS` defaults to 1.
- Code in `scenes_floaters.py`, `audio_floaters.py`, `render_floaters.py`.
- [Beat sheet](file:///D:/Projects/pixel-studio/out/floaters/beat_sheet.md) · [Fact table](file:///D:/Projects/pixel-studio/out/floaters/fact_table.md) · [Anatomy brief](file:///D:/Projects/pixel-studio/out/floaters/anatomy_brief.md)
- [[Eye and floaters]] has 15 new images and 4 reused references. See also [[Breathing]], [[Mouth and palate]] and [[Blood, bruises and clean-up cells]].

![[floaters-v1-frames.png]]

## Final beat sheet

| Seconds | Picture | Caption |
|---|---|---|
| 0–4.6 | Eyes chase the curl. The scan dives into the avatar’s left eye. | Why does that **squiggle** / dart away when you look? |
| 4.6–8.6 | Front view holds while the curl coasts. | You hold your eyes still. / It keeps **drifting**. |
| 8.6–12.6 | Cut through the eye past the lens. | Inside your eye, **clear gel** / sits behind the lens. |
| 12.6–16.6 | Focus on a bent bundle within the mesh. | Tiny threads in that gel / can **clump together**. |
| 16.6–20.6 | The globe turns in its socket. | You glance at the squiggle. / That **stirs the gel**. |
| 20.6–24.6 | The lens stops as the bundle slides past a landmark. | Your eye stops. / The **clump** keeps drifting. |
| 24.6–28.6 | Daylight enters the pupil. | But how can you **see** / what's behind your lens? |
| 28.6–32.6 | The paths through the bundle dim. | The clump blocks **some** / of the light coming in. |
| 32.6–36.6 | Match the dim patch on the retina to the sky curl. | That squiggle is its **shadow** / on the back of your eye. |
| 36.6–40.1 | Replay the glance and reverse the scan. | So when you look at it, / you **move** the shadow too. |
| 40.1–43.7 | One final miss. | One more try. / **Almost...** |
| 43.7–45 | Restore the opening pose and sky. | Hook returns. |

## Checks and remaining limits

- The anatomist found no story errors. The section looks down on the left eye so the sideways turn is visible. The mini-map uses the visible eye pixel.
- The 60-frame contact sheet exposed a cameo overlap, a premature glimpse of the back wall and distracting vessel contrast. All three were adjusted before rendering. Transition checks ran at 0.1 s intervals. Source and decoded frames 0 and 1349 matched with zero differing pixels.
- The owner requested shipping before review. Zero independent review rounds. Audio listening and posting remain with the owner. No independent verdict.
- DRIFT is qualitative. The replay slows the movement for clarity. The trajectory, speed, blur and proportions are illustrative. This example does not address every cause of floaters.
- Public searches turned up no matching @8bit_sciences post. Direct Instagram coverage remains unverified.

## Detail upgrade over 09

The retinal cutaway connects bands of tissue with branching relay cells, individual rods and cones, tiled pigment and two streams of red cells. One curve supplies the bend of the bundle, the shadow and the sky curl. The new drawing code stays in the scene file.

## Next upgrade for 11

Try a reusable camera helper that follows a structure inside a moving organ, tracks fixed landmarks and checks the screen positions of the subject and overlays during zooms.

## Lessons

See [[Style guide]] and the updated animator instructions.

## Sources

- [National Eye Institute, Floaters](https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/floaters) covers the shape, escape, continued drift and shadow.
- [Mayo Clinic, Eye floaters](https://www.mayoclinic.org/diseases-conditions/eye-floaters/symptoms-causes/syc-20372346) describes clumped collagen and the light it intercepts.
- [Cleveland Clinic, Eyes](https://my.clevelandclinic.org/health/body/21823-eyes) and [NEI, How the Eyes Work](https://www.nei.nih.gov/eye-health-information/healthy-vision/how-eyes-work) cover the anatomy and light path.
- [Bonfiglio et al., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4660830/) studied gel motion relative to a rotating laboratory model.
- [Kolb, Webvision](https://www.webvision.pitt.edu/book/part-i-foundations/simple-anatomy-of-the-retina/) shows retinal layers. [Stanford Neuro-Ophthalmology](https://neuro-ophthalmology.stanford.edu/2018/12/neuro-ophthalmology-illustrated-chapter-3-visual-fields/) covers the mapping between the retina and visual field.

[[09 Sweat has no smell]] · [[Style guide]] · [[Index]]
