"""Render the breath-hold Short v2 (45 s).
  python render_breath2.py --sheet          contact sheet of the busiest frames -> out/breath2_sheet.png (+ loop check)
  python render_breath2.py                  render all scenes, concat, add audio -> out/breath2.mp4
  python render_breath2.py sensor twitch    re-render only these scenes, then concat + audio again
  python render_breath2.py --audio          (re)build out/breath2_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "breath2_parts"; FRAMES = OUT / "breath2_frames"
# every beat: frame 0, blink, inhale/hold, scan (ribs/lungs/heart), dive, flash, alveolus, acid, brainstem, sensors+bell,
# cutaway, hold block, twitch, gasp + stamp, reverse scan, smile, last frame
SHEET_T = [0.0, 0.07, 0.8, 2.3, 3.0, 3.7, 3.95, 4.2, 4.4, 7.5, 10.25, 13.0, 16.0, 18.5, 22.5, 24.6, 26.5, 30.0, 32.25,
           33.6, 35.6, 36.5, 38.5, 40.25, 40.9, 41.9, 42.7, 43.6, 44.3, 45.0 - 1 / 30]

def part_path(i, name): return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_breath2 import frame, SCN, FPS, W, H
    name, a, b = SCN[i]
    fn, tmp = part_path(i, name), PARTS / f"tmp_{i:02d}_{name}.mp4"
    f0, f1 = round(a * FPS), round(b * FPS)
    # loop seam: frame 0 (first I-frame of "hook") and the last frame (forced I-frame of "end") are encoded with the same
    # constant QP, so identical source frames decode to identical pixels (CRF/mbtree would treat them differently)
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
    from scenes_breath2 import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def sheet():
    from PIL import Image, ImageDraw
    from scenes_breath2 import frame, font, P, FPS
    tw, th, cols = 432, 768, 6
    rows = (len(SHEET_T) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for k, t in enumerate(SHEET_T):
        t = round(t * FPS) / FPS
        im = frame(t)
        im.save(FRAMES / f"t{t:06.2f}.png")
        x, y = (k % cols) * tw, (k // cols) * th
        sh.paste(im.resize((tw, th), Image.BILINEAR), (x, y))
        d.text((x + 6, y + th - 26), f"{t:.2f}s", font=font(16), fill=P['amber'])
    sh.save(OUT / "breath2_sheet.png")
    print("sheet ->", OUT / "breath2_sheet.png")
    loop_check()

def loop_check_mp4():
    """decode the first and last frame of out/breath2.mp4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / "breath2.mp4"), "-vf", r"select='eq(n\,0)+eq(n\,1349)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    t0 = time.time()
    from scenes_breath2 import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
        for n in ex.map(render_part, todo): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / "breath2_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "breath2_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_breath2.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "breath2.mp4")], check=True)
    print(f"done -> {OUT / 'breath2.mp4'}  ({time.time() - t0:.0f} s)")
    loop_check_mp4()

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
