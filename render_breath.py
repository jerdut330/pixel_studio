"""Render the breath-hold Short.
  python render_breath.py --sheet          contact sheet of the busiest frames -> out/breath_sheet.png (+ loop check)
  python render_breath.py                  render all scenes, concat, add audio -> out/breath.mp4
  python render_breath.py sensor twitch    re-render only these scenes, then concat + audio again
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "breath_parts"; FRAMES = OUT / "breath_frames"
# every beat covered: hook (rest, full, dive, flash), alveolus, acid, sensor (+insets), rhythm (cutaway + brake),
# twitch (pulse + twitch), gasp (stamp), loop (zoom-out, last frame)
SHEET_T = [0.0, 1.5, 2.4, 2.6, 5.5, 7.9, 10.0, 12.8, 15.0, 17.6, 17.8, 19.0, 21.5, 21.9, 24.55, 25.95, 26.6, 27.6,
           28.9, 29.0 + 29 / 30]

def part_path(i, name): return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_breath import frame, SCN, FPS, W, H
    name, a, b = SCN[i]
    fn, tmp = part_path(i, name), PARTS / f"tmp_{i:02d}_{name}.mp4"
    f0, f1 = round(a * FPS), round(b * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for k in range(f0, f1): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"ffmpeg failed on {name}")
    os.replace(tmp, fn)
    return name

def sheet():
    import numpy as np
    from PIL import Image, ImageDraw
    from scenes_breath import frame, font, P
    tw, th, cols = 540, 960, 5
    rows = (len(SHEET_T) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for k, t in enumerate(SHEET_T):
        im = frame(t)
        im.save(FRAMES / f"t{t:06.2f}.png")
        x, y = (k % cols) * tw, (k // cols) * th
        sh.paste(im.resize((tw, th), Image.BILINEAR), (x, y))
        d.text((x + 6, y + th - 26), f"{t:.2f}s", font=font(16), fill=P['amber'])
    sh.save(OUT / "breath_sheet.png")
    first, last = np.asarray(frame(0.0)), np.asarray(frame(29 / 30 + 29.0))
    print("sheet ok; loop first==last:", bool((first == last).all()), "diff px:", int((first != last).any(axis=2).sum()))

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    t0 = time.time()
    from scenes_breath import SCN
    names = [n for n, _, _ in SCN]
    todo = [i for i, n in enumerate(names) if not args or n in args]
    with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
        for n in ex.map(render_part, todo): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / "breath_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "breath_audio.wav"
    if not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_breath.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "breath.mp4")], check=True)
    print(f"done -> {OUT / 'breath.mp4'}  ({time.time() - t0:.0f} s)")

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
