---
tags: [video, yt-channel]
status: review passed
length: 46s
made: 2026-12-15
reviewed: 2026-12-16
review_round: 2
---
# 12 Raisin fingers

[Watch the MP4](file:///D:/Projects/pixel-studio/out/wrinkles.mp4) · [Phone preview](file:///D:/Projects/pixel-studio/out/wrinkles_phone.png) · [[Fingertips and water wrinkles|Anatomy references]]

**Why do your fingers turn into raisins in water?**

You finish the last mug and notice deep grooves in your fingertips. The sponge soaks up water and so does the surface of your skin. But a wet finger can stay smooth without the usual nerve signals. What are the nerves doing?

A signal tightens muscle around a tiny blood vessel. Less blood flows through the fingertip. How that produces a wrinkle is still debated. The **ONE IDEA** sequence shows how damp skin might bunch over a less plump pad. A fold in the teal sleeve makes the comparison visible. Just when you can dry your hands, another mug surfaces.

## Review and release

**Round 2 passed on 16 December 2026.** The reviewer checked the picture and listened to the full soundtrack and loop. No required fixes remain. The first and last decoded frames match pixel for pixel. Owner release and posting are unconfirmed.

- [Round 1](file:///D:/Projects/pixel-studio/out/wrinkles_review1/review.md) caught the early punchline and a thumb flip. The revised caption leaves the joke to the mug and chime. The hand now turns edge-on before the thumb changes sides.
- [Round 2](file:///D:/Projects/pixel-studio/out/wrinkles_review2/review.md) confirmed both fixes, a softer scan, a clear view of the moving pad and a sleeve highlight that survives the cut. [See the changes](file:///D:/Projects/pixel-studio/out/wrinkles_fixes.png).
- **Optional polish** — At 1.00 s and 43.80–43.90 s the palm briefly looks narrow. Widen its heel and taper it into the wrist if revisiting the [edge-on pose](file:///D:/Projects/pixel-studio/out/wrinkles_review2/edge.png).

## Final beat sheet

| Seconds | Caption | Picture |
|---|---|---|
| 0–4.0 | Why do your fingers turn into **raisins** in water? | Scrub, double take, hand-only scan and dive into the left index pad. |
| 5.2–8.8 | You've been washing for ages. **One mug** left. | Rewind through the dishes. |
| 8.9–12.7 | Your **sponge** soaks up water. So does your skin's top layer. | Match a wet sponge pore to the skin surface. |
| 12.9–16.7 | But without nerve signals, wet fingers can stay **smooth**. | Compare two wet pads under the same waterline. |
| 16.9–20.7 | Follow a **nerve signal** to a tiny blood vessel. | The gold trace stops outside the vessel wall. |
| 20.9–24.7 | It tells the muscle in the vessel wall to **tighten**. | Watch the muscle shorten against fixed marks. |
| 24.9–28.7 | The vessel **narrows**. Less blood gets through. | Fewer red cells pass the mark. Blood keeps flowing. |
| 28.9–32.7 | How does that make wrinkles? That's **still debated**. | Pull back to the same fingertip section. |
| 32.9–36.7 | One idea? With less blood, the pad gets **less plump**. | Compare the pad to its earlier outline. |
| 36.9–40.7 | Your damp skin may bunch up like a **loose sleeve**. | Match the crease to a fold in the cuff. |
| 40.8–44.4 | Last mug done! Time to dry your **hands**. | A second dirty mug appears in the suds. |
| 44.4–46 | Opening question returns | Grip the handle and settle into the first frame. |

![[wrinkles-v1-frames.png]]

## Evidence and limits

[Wilder-Smith and Chow](https://doi.org/10.1002/mus.10323) measured reduced blood flow velocity during wrinkling. [Fustes and colleagues](https://doi.org/10.1055/s-0046-1827046) describe the nerve response. [Wilder-Smith’s review](https://pubmed.ncbi.nlm.nih.gov/25216595/) and the [Sáez and Zöllner simulation](https://pubmed.ncbi.nlm.nih.gov/27913950/) inform the proposed fold. The video leaves out the precise trigger and any grip advantage.

[Production beats](file:///D:/Projects/pixel-studio/out/wrinkles/beat_sheet.md) · [Fact table and verification status](file:///D:/Projects/pixel-studio/out/wrinkles/fact_table.md) · [Anatomy brief](file:///D:/Projects/pixel-studio/out/wrinkles/anatomy_brief.md)

## Build

1080 × 1920 · 30 fps · 1,380 frames · H.264 · stereo AAC · original music and effects · no voiceover

[Scenes](file:///D:/Projects/pixel-studio/scenes_wrinkles.py) · [Audio](file:///D:/Projects/pixel-studio/audio_wrinkles.py) · [Renderer](file:///D:/Projects/pixel-studio/render_wrinkles.py)

From `D:\Projects\pixel-studio` run `python render_wrinkles.py --sheet --check` before `python render_wrinkles.py`. Use `--audio` to rebuild the soundtrack after an audio edit.

**Detail upgrade** — Eleven tapered muscle cells close around a passage that stays open. Both vessel views and the width meter use the same radius. The bone stays fixed as the layered pad settles.

**Next upgrade** — Build a reusable jointed hand that tracks the handle and controls which fingers pass behind it. Generate a strip of frames around each contact and release.

[[Index]] · [[Style guide|Production lessons]] · [[Hand and finger joints]]
