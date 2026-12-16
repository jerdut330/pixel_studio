"""Render 11 Spinning v2 (46 s). Adapted from render_floaters.py (1 worker by default: low free RAM).
  python render_spinning_v2.py --sheet          contact sheet of every beat -> out/spinning_v2_sheet.png (+ loop check)
  python render_spinning_v2.py                  render all scenes, concat, add audio -> out/spinning_v2.mp4
  python render_spinning_v2.py tilt twist          re-render only these scenes, then concat + audio again
  python render_spinning_v2.py --audio          (re)build out/spinning_v2_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "spinning_v2_parts"; FRAMES = OUT / "spinning_v2_frames"
SHEET_T = [0,.4,.7,1.1,1.53,2.16, 2.57,3.1,3.6,4.16,4.23,4.6,
           5,5.8,6.6,7.33,8.3,9.1, 9.57,10.4,11.7,12.47,13.6,14.73,
           15.53,16.6,17.8,18.8,19.8,20.7, 21.1,22.2,23.6,24.7,25.5,26.7,
           27.3,28.7,29.43,29.67,31.5,32.6, 33.17,33.6,34.17,34.9,35.7,36.6,
           37,37.4,37.87,38.3,39.2,40.77, 41.24,41.7,42.4,43.2,44.8,46-1/30]
WORKERS = int(os.environ.get("SPINNING_V2_WORKERS", "1"))     # 1 by default (this machine is low on free RAM)

def part_path(i, name):
    return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_spinning_v2 import frame, SCN, FPS, W, H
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
    from scenes_spinning_v2 import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_spinning_v2 import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_spinning_v2 import font, P, FPS
    tw, th, cols = 432, 768, 6
    ts = [round(t * FPS) / FPS for t in SHEET_T]
    if WORKERS==1:
        for t in ts: _one(t)
    else:
        with ProcessPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(_one, ts))
    rows = (len(ts) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for k, t in enumerate(ts):
        im = Image.open(FRAMES / f"t{t:06.2f}.png")
        x, y = (k % cols) * tw, (k // cols) * th
        sh.paste(im.resize((tw, th), Image.BILINEAR), (x, y))
        d.text((x + 6, y + th - 26), f"{t:.2f}s", font=font(16), fill=P['amber'])
    sh.save(OUT / "spinning_v2_sheet.png")
    print("sheet ->", OUT / "spinning_v2_sheet.png")
    loop_check()

def loop_check_mp4(name="spinning_v2.mp4"):
    """decode the first and last frame of the MP4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / name), "-vf", r"select='eq(n\,0)+eq(n\,1379)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    assert len(fr) == 2, "missing loop frame"
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

    if d.any(): raise RuntimeError("Decoded loop mismatch")

def transitions():
    from scenes_spinning_v2 import frame
    clashes=[]
    for n in range(460):
        frame(n/10,audit=clashes)
        if n%100==0: print("checked through",n/10,flush=True)
    print("460 samples, through 45.9 seconds. Overlay issues:",len(clashes))
    for issue in clashes[:40]: print(issue)
    if clashes: raise RuntimeError('overlay clearance')

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args:
        sheet()
        if "--check" not in args: return
    if "--check" in args: return transitions()
    out = "spinning_v2.mp4"
    t0 = time.time()
    from scenes_spinning_v2 import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    if todo and (sel or "--audio" not in args or not all(part_path(i, n).exists() for i, n in enumerate(names))):
        if WORKERS==1:
            for i in todo: print("rendered",render_part(i),flush=True)
        else:
            with ProcessPoolExecutor(max_workers=min(WORKERS,len(todo))) as ex:
                for n in ex.map(render_part,todo):print("rendered",n,flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / out.replace(".mp4", "_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "spinning_v2_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, "-B", str(ROOT / "audio_spinning_v2.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / out)], check=True)
    print(f"done -> {OUT / out}  ({time.time() - t0:.0f} s)")
    loop_check_mp4(out)

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
