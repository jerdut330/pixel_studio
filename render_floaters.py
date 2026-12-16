"""Render 10 Eye floaters (45 s). Copied from render_sweat.py (1 worker by default: low free RAM).
  python render_floaters.py --sheet          contact sheet of every beat -> out/floaters_sheet.png (+ loop check)
  python render_floaters.py                  render all scenes, concat, add audio -> out/floaters.mp4
  python render_floaters.py light shadow          re-render only these scenes, then concat + audio again
  python render_floaters.py --audio          (re)build out/floaters_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "floaters_parts"; FRAMES = OUT / "floaters_frames"
SHEET_T = [0,.7,1.4,2.4,2.7,2.93,3.2,3.4,3.6,3.8,3.97,4.07,
           4.1,4.4,4.7,5.13,5.37,5.9,6.37,6.8,7.2,7.9,8.45,8.85,
           9.7,10.5,11.2,12.2,13.3,14.2,14.7,15.45,16.35,17.15,18.4,19.6,
           20.8,21.5,21.63,22.6,23.33,23.9,25.3,26.7,27.4,28.4,29.5,30.5,
           31.4,32.3,33.1,33.7,34.45,34.85,35.2,35.65,35.95,36.4,36.57,36.6,
           36.87,37,37.27,37.47,37.67,37.87,38.03,38.3,38.55,38.7,38.8,38.93,
           39.07,39.25,39.45,39.6,39.8,40,41.4,41.85,42.65,43.3,43.7,45-1/30]
WORKERS = int(os.environ.get("FLOATERS_WORKERS", "1"))     # 1 by default (this machine is low on free RAM)

def part_path(i, name):
    return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_floaters import frame, SCN, FPS, W, H
    name, a, b = SCN[i]
    fn, tmp = part_path(i, name), PARTS / f"tmp_{os.getpid()}_{i:02d}_{name}.mp4"
    f0, f1 = round(a * FPS), round(b * FPS)
    # loop seam: frame 0 (first I-frame of "hook") and the last frame (forced I-frame of "settle") use the same constant QP,
    # so identical source frames decode to identical pixels
    rc = ["-crf", "18"]
    if name == "hook": rc = ["-qp", "15"]
    if name == "settle": rc = ["-qp", "15", "-force_key_frames", f"expr:eq(n,{f1 - f0 - 1})"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-threads", "4", *rc,
                          "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for k in range(f0, f1): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"ffmpeg failed on {name}")
    os.replace(tmp, fn)
    return name

def loop_check():
    import numpy as np
    from scenes_floaters import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_floaters import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_floaters import font, P, FPS
    tw, th, cols = 432, 768, 6
    ts = [round(t * FPS) / FPS for t in SHEET_T]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(_one, ts))
    rows = (len(ts) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for k, t in enumerate(ts):
        im = Image.open(FRAMES / f"t{t:06.2f}.png")
        x, y = (k % cols) * tw, (k // cols) * th
        sh.paste(im.resize((tw, th), Image.BILINEAR), (x, y))
        d.text((x + 6, y + th - 26), f"{t:.2f}s", font=font(16), fill=P['amber'])
    sh.save(OUT / "floaters_sheet.png")
    print("sheet ->", OUT / "floaters_sheet.png")
    loop_check()

def loop_check_mp4(name="floaters.mp4"):
    """decode the first and last frame of the MP4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / name), "-vf", r"select='eq(n\,0)+eq(n\,1349)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    assert len(fr) == 2, "missing loop frame"
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

    if d.any(): raise RuntimeError("Decoded loop mismatch")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    out = "floaters.mp4"
    t0 = time.time()
    from scenes_floaters import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    if todo and (sel or "--audio" not in args or not all(part_path(i, n).exists() for i, n in enumerate(names))):
        with ProcessPoolExecutor(max_workers=min(WORKERS, len(todo))) as ex:
            for n in ex.map(render_part, sorted(todo, key=lambda i: -(SCN[i][2] - SCN[i][1]))): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / out.replace(".mp4", "_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "floaters_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_floaters.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / out)], check=True)
    print(f"done -> {OUT / out}  ({time.time() - t0:.0f} s)")
    loop_check_mp4(out)

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
