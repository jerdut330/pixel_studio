"""Render 05 Stomach growl (45 s).
  python render_stomachgrowl.py --sheet          contact sheet of every beat -> out/stomachgrowl_sheet.png (+ loop check)
  python render_stomachgrowl.py                  render all scenes, concat, add audio -> out/stomachgrowl.mp4
  python render_stomachgrowl.py wall truth       re-render only these scenes, then concat + audio again
  python render_stomachgrowl.py --audio          (re)build out/stomachgrowl_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "stomachgrowl_parts"; FRAMES = OUT / "stomachgrowl_frames"
# frame 0, rumble, hands on belly + glance, look down, hands off, scan (ribs / gut), dive, flash, fed gut, time skip,
# empty gut + squeeze, cleaning wave (antrum / duodenum / coils), deepest wall close-up, sound rings, twist A + B,
# eating, zoom out, reverse scan, pat gag, settle, last frame
SHEET_T = [0.0, 1.1, 1.8, 2.5, 2.95, 3.35, 3.75, 4.2, 4.33, 5.6, 7.5, 9.2, 10.4, 12.0, 13.8, 14.6, 15.8, 16.4, 18.2, 20.5,
           22.8, 24.4, 26.8, 29.4, 31.2, 33.6, 35.6, 36.8, 37.6, 39.0, 40.6, 41.6, 42.4, 42.8, 43.04, 43.8, 45.0 - 1 / 30]

def part_path(i, name): return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_stomachgrowl import frame, SCN, FPS, W, H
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
    from scenes_stomachgrowl import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_stomachgrowl import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_stomachgrowl import font, P, FPS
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
    sh.save(OUT / "stomachgrowl_sheet.png")
    print("sheet ->", OUT / "stomachgrowl_sheet.png")
    loop_check()

def loop_check_mp4():
    """decode the first and last frame of out/stomachgrowl.mp4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / "stomachgrowl.mp4"), "-vf", r"select='eq(n\,0)+eq(n\,1349)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    t0 = time.time()
    from scenes_stomachgrowl import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    if todo and (sel or "--audio" not in args or not all(part_path(i, n).exists() for i, n in enumerate(names))):
        with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
            for n in ex.map(render_part, sorted(todo, key=lambda i: -(SCN[i][2] - SCN[i][1]))): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / "stomachgrowl_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "stomachgrowl_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_stomachgrowl.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "stomachgrowl.mp4")], check=True)
    print(f"done -> {OUT / 'stomachgrowl.mp4'}  ({time.time() - t0:.0f} s)")
    loop_check_mp4()

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
