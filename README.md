# pixel-studio

Engine for the pixel-art "what happens to your body if…" Shorts (clean cross-section style with the channel avatar).
Notes, style guide and video plans live in the Obsidian vault: `Documents/Obsidian Vault/YT Channel/` (start at `Index.md`).

## Files
- `lib.py`: palette, font, easing, sprites, paths, tubes, labels, captions, HUD, meters
- `avatar.py`: the reusable channel avatar (variants A/B, expressions, x-ray mode, breathing chest, mini-map icon); `avatar_sheet.py` draws its design sheet
- Videos (each = `scenes_*.py` timeline + drawing, `audio_*.py` lo-fi + SFX in numpy, `render_*.py` per-scene render + concat + audio):
  - 01 Too much protein: `scenes.py`, `audio.py`, `render.py` (older layout, writes to the repo root)
  - 02 Swallowing gum: `scenes_gum.py`, `audio_gum.py`, `render_gum.py` → `out/gum.mp4`
  - 03 Holding your breath v1: `scenes_breath.py`, `audio_breath.py`, `render_breath.py` → `out/breath.mp4`
  - 03 Holding your breath v2 (avatar, 45 s): `scenes_breath2.py`, `audio_breath2.py`, `render_breath2.py` → `out/breath2.mp4`
  - 04 Brain freeze: `scenes_brainfreeze.py`, `audio_brainfreeze.py`, `render_brainfreeze.py` → `out/brainfreeze.mp4`
  - 05 Stomach growling: `scenes_stomachgrowl.py`, `audio_stomachgrowl.py`, `render_stomachgrowl.py` → `out/stomachgrowl.mp4`
  - 06 Cracking knuckles: `scenes_knuckles.py`, `audio_knuckles.py`, `render_knuckles.py` → `out/knuckles.mp4`; v2 with smoother hands: `scenes_knuckles_v2.py`, `render_knuckles_v2.py` → `out/knuckles_v2.mp4`
  - 07 Sunburn (current reference): `scenes_sunburn.py`, `audio_sunburn.py`, `render_sunburn.py` → `out/sunburn.mp4`; B version (won the A/B storywriter test; reference for caption and loop code): `scenes_sunburn_b.py`, `audio_sunburn_b.py`, `render_sunburn_b.py` → `out/sunburn_b.mp4`
- `kit.py`: shared drawing helpers (backdrop, dither, camera, labels, shading, particles) used by every video; new scene files import from here. Organ drawing still comes from the older scene files, so leave them in place.
- `fonts/`: Silkscreen + Press Start 2P (OFL licence)

## Run
```
pip install pillow numpy scipy
# ffmpeg must be on PATH (winget install ffmpeg)
python render_sunburn.py --sheet     # contact sheet + loop check
python render_sunburn.py             # full render -> out/sunburn.mp4
python render_sunburn.py alarm       # re-render one scene
python render_sunburn.py --audio     # rebuild the audio, then mux
```

## Making a new video
Copy the latest trio (currently sunburn) to `scenes_<topic>.py` / `audio_<topic>.py` / `render_<topic>.py`, keep `lib.py` and `avatar.py` shared, change the scenes and the timeline.
Style rules are in `CLAUDE.md` and the vault's `Style guide.md`.
