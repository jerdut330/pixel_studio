"""Render 04 Brain freeze (45 s).
  python render_brainfreeze.py --sheet          contact sheet of every beat -> out/brainfreeze_sheet.png (+ loop check)
  python render_brainfreeze.py                  render all scenes, concat, add audio -> out/brainfreeze.mp4
  python render_brainfreeze.py brain truth      re-render only these scenes, then concat + audio again
  python render_brainfreeze.py --audio          (re)build out/brainfreeze_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "brainfreeze_parts"; FRAMES = OUT / "brainfreeze_frames"
# frame 0, cone in, bite, wince + forehead hand, hand off, scan (skull / brain+palate), dive, flash, palate, dissolve,
# nerve endings sparks, route, deepest brain (signal + forehead), artery + "maybe", twist (probe), twist B,
# warm-up, zoom out, reverse scan, gag glance, settle, last frame
SHEET_T = [0.0, 0.7, 1.45, 2.4, 2.9, 3.35, 3.7, 4.15, 4.32, 5.3, 7.5, 9.25, 11.5, 13.25, 15.5, 18.0, 20.6, 22.8,
           24.0, 26.5, 29.0, 30.0, 33.5, 36.25, 38.5, 40.25, 41.0, 41.9, 43.5, 45.0 - 1 / 30]

def part_path(i, name): return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_brainfreeze import frame, SCN, FPS, W, H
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
    from scenes_brainfreeze import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_brainfreeze import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_brainfreeze import font, P, FPS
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
    sh.save(OUT / "brainfreeze_sheet.png")
    print("sheet ->", OUT / "brainfreeze_sheet.png")
    loop_check()

def loop_check_mp4():
    """decode the first and last frame of out/brainfreeze.mp4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / "brainfreeze.mp4"), "-vf", r"select='eq(n\,0)+eq(n\,1349)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    t0 = time.time()
    from scenes_brainfreeze import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    if todo and (sel or "--audio" not in args or not all(part_path(i, n).exists() for i, n in enumerate(names))):
        with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
            for n in ex.map(render_part, sorted(todo, key=lambda i: -(SCN[i][2] - SCN[i][1]))): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / "brainfreeze_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "brainfreeze_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_brainfreeze.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "brainfreeze.mp4")], check=True)
    print(f"done -> {OUT / 'brainfreeze.mp4'}  ({time.time() - t0:.0f} s)")
    loop_check_mp4()

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
