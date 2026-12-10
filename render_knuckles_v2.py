"""Render 06 v2 (detailed hands) Knuckle cracking (What is that pop?) (45 s).
  python render_knuckles_v2.py --sheet          contact sheet of every beat -> out/knuckles_v2_sheet.png (+ loop check)
  python render_knuckles_v2.py                  render all scenes, concat, add audio -> out/knuckles_v2.mp4
  python render_knuckles_v2.py pop truth        re-render only these scenes, then concat + audio again
  python render_knuckles_v2.py --audio          (re)build out/knuckles_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "knuckles_v2_parts"; FRAMES = OUT / "knuckles_v2_frames"
# frame 0, grip, pull + pop, look at hand, hands down, scan (ribs / organs / arm bones), dive, flash, hand x-ray, MCP label,
# zoom to the knuckle, dissolve, cutaway, capsule + fluid, the pull, dither, film holds, SNAP, pocket, debate, wait,
# twist (truth) A + B, zoom out, reverse scan, gag grip, silent pull, shrug, hands down, last frame
SHEET_T = [0.0, 0.9, 1.2, 1.6, 2.5, 3.0, 3.45, 3.8, 4.2, 4.33, 5.0, 5.9, 6.7, 7.2, 8.2, 10.0, 12.0, 14.2, 16.6, 17.65,
           18.8, 19.53, 19.8, 21.5, 23.0, 24.2, 25.6, 27.2, 29.0, 30.6, 32.0, 33.8, 36.0, 38.2, 38.7, 39.6, 41.0, 41.9,
           42.15, 42.7, 43.3, 45.0 - 1 / 30]

def part_path(i, name): return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_knuckles_v2 import frame, SCN, FPS, W, H
    name, a, b = SCN[i]
    fn, tmp = part_path(i, name), PARTS / f"tmp_{i:02d}_{name}.mp4"
    f0, f1 = round(a * FPS), round(b * FPS)
    # loop seam: frame 0 (first I-frame of "hook") and the last frame (forced I-frame of "end") use the same constant QP,
    # so identical source frames decode to identical pixels
    rc = ["-crf", "18"]
    if name == "hook": rc = ["-qp", "15"]
    if name == "end": rc = ["-qp", "15", "-force_key_frames", f"expr:eq(n,{f1 - f0 - 1})"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", *rc,
                          "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for k in range(f0, f1): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"ffmpeg failed on {name}")
    os.replace(tmp, fn)
    return name

def loop_check():
    import numpy as np
    from scenes_knuckles_v2 import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_knuckles_v2 import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_knuckles_v2 import font, P, FPS
    tw, th, cols = 432, 768, 6
    ts = [round(t * FPS) / FPS for t in SHEET_T]
    with ProcessPoolExecutor(max_workers=4) as ex: list(ex.map(_one, ts))
    rows = (len(ts) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for k, t in enumerate(ts):
        im = Image.open(FRAMES / f"t{t:06.2f}.png")
        x, y = (k % cols) * tw, (k // cols) * th
        sh.paste(im.resize((tw, th), Image.BILINEAR), (x, y))
        d.text((x + 6, y + th - 26), f"{t:.2f}s", font=font(16), fill=P['amber'])
    sh.save(OUT / "knuckles_v2_sheet.png")
    print("sheet ->", OUT / "knuckles_v2_sheet.png")
    loop_check()

def loop_check_mp4():
    """decode the first and last frame of out/knuckles_v2.mp4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / "knuckles_v2.mp4"), "-vf", r"select='eq(n\,0)+eq(n\,1349)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    t0 = time.time()
    from scenes_knuckles_v2 import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    if todo and (sel or "--audio" not in args or not all(part_path(i, n).exists() for i, n in enumerate(names))):
        with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
            for n in ex.map(render_part, sorted(todo, key=lambda i: -(SCN[i][2] - SCN[i][1]))): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / "knuckles_v2_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "knuckles_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_knuckles.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "knuckles_v2.mp4")], check=True)
    print(f"done -> {OUT / 'knuckles_v2.mp4'}  ({time.time() - t0:.0f} s)")
    loop_check_mp4()

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
