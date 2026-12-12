"""Render 09 Sweat has no smell (45 s). Copied from render_bruise.py (1 worker by default: low free RAM).
  python render_sweat.py --sheet          contact sheet of every beat -> out/sweat_sheet.png (+ loop check)
  python render_sweat.py                  render all scenes, concat, add audio -> out/sweat.mp4
  python render_sweat.py gate snip          re-render only these scenes, then concat + audio again
  python render_sweat.py --audio          (re)build out/sweat_audio.wav before muxing
  python render_sweat.py --alt             render only the unused first `wrapped` caption and mux out/sweat_alt.mp4 (shares all other parts)
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "sweat_parts"; FRAMES = OUT / "sweat_frames"
# frame 0 (H1), sweat drop + sun pulse, arm up, sniff, recoil + curls, grimace, scan, bare hollow, organs, throb, dive, flash,
# skin macro, cool wipe, coil + label, column rising, pore + bead, second bead, thick wipe, coil + label, duct, funnel,
# cream at the rim, crowd wipe, dim, flicker, lights + labels, cream slides, flooded, droplet, molecule + label, empty meter,
# wall looms, dither dive, whole cell + label, gate open out, shut, open in, free, snip wipe, approach, grab, snip, bead drops,
# struggle, lyase looms, free wipe, knock, free, through the wall, dither out, pull-out, neighbours pop + label, twist wipe,
# chip 1, chips + label, peak, drift up, end wipe, zoom-out, reverse scan x2, relieved, sniff, shrug, wave x2, puff + lean,
# yuck, arm lowers, neutral, H1 pop-in, last frame
SHEET_T = [0.0, 0.6, 0.9, 1.45, 1.9, 2.3, 2.8, 3.2, 3.5, 3.75, 4.05, 4.23, 4.45, 4.75, 5.6, 6.5, 7.6, 8.35, 8.75, 9.5, 10.3,
           11.2, 12.2, 12.75, 13.1, 13.4, 14.8, 15.4, 16.3, 17.0, 18.0, 19.2, 20.2, 20.75, 21.4, 22.5, 22.9, 23.3, 24.1, 24.75,
           25.2, 25.7, 26.23, 26.6, 27.6, 28.3, 28.75, 29.3, 29.8, 30.5, 30.8, 31.05, 31.35, 32.1, 32.75, 33.4, 34.5, 35.2, 35.9,
           36.55, 36.9, 37.5, 38.2, 39.0, 39.7, 40.2, 40.7, 41.0, 41.75, 42.2, 42.75, 43.3, 43.75, 45.0 - 1 / 30]

WORKERS = int(os.environ.get("SWEAT_WORKERS", "1"))     # 1 by default (this machine is low on free RAM)

def alt_on(): return os.environ.get("SWEAT_ALT") == "1"
def part_path(i, name):
    """--alt: only the `wrapped` part differs (its own file); every other part is shared with the main video"""
    return PARTS / f"scene_{i:02d}_{name}{'_alt' if alt_on() and name == 'wrapped' else ''}.mp4"

def render_part(i):
    from scenes_sweat import frame, SCN, FPS, W, H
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
    from scenes_sweat import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_sweat import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_sweat import font, P, FPS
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
    sh.save(OUT / "sweat_sheet.png")
    print("sheet ->", OUT / "sweat_sheet.png")
    loop_check()

def loop_check_mp4(name="sweat.mp4"):
    """decode the first and last frame of the MP4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / name), "-vf", r"select='eq(n\,0)+eq(n\,1349)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    out = "sweat.mp4"
    if "--alt" in args:                                                   # unused first caption for `wrapped` only -> out/sweat_alt.mp4
        os.environ["SWEAT_ALT"] = "1"; out = "sweat_alt.mp4"; args = [a for a in args if a not in ("--audio",)] + ["wrapped"]
    t0 = time.time()
    from scenes_sweat import SCN
    names = [n for n, _, _ in SCN]
    sel = [a for a in args if not a.startswith("--")]
    todo = [i for i, n in enumerate(names) if not sel or n in sel]
    if todo and (sel or "--audio" not in args or not all(part_path(i, n).exists() for i, n in enumerate(names))):
        with ProcessPoolExecutor(max_workers=min(WORKERS, len(todo))) as ex:
            for n in ex.map(render_part, sorted(todo, key=lambda i: -(SCN[i][2] - SCN[i][1]))): print("rendered", n, flush=True)
    lst = PARTS / ("list_alt.txt" if alt_on() else "list.txt")
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / out.replace(".mp4", "_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "sweat_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_sweat.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / out)], check=True)
    print(f"done -> {OUT / out}  ({time.time() - t0:.0f} s)")
    loop_check_mp4(out)

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
