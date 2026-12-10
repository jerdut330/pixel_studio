"""Render the gum Short.
  python render_gum.py --sheet          contact sheet of the busiest frames -> out/gum_sheet.png (+ loop check)
  python render_gum.py                  render all scenes, concat, add audio -> out/gum.mp4
  python render_gum.py acid twist       re-render only these scenes, then concat + audio again
"""
import subprocess, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "gum_parts"
SHEET_T = [0.4, 5.0, 8.0, 10.6, 11.0, 11.5, 12.3, 12.9, 13.25, 25.6, 26.5, 29.0 + 29 / 30]

def part_path(i, name): return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_gum import frame, SCN, FPS, W, H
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
    from scenes_gum import frame, font, P
    tw, th, cols = 540, 960, 4
    rows = (len(SHEET_T) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for k, t in enumerate(SHEET_T):
        im = frame(t)
        im.save(OUT / "gum_frames" / f"t{t:06.2f}.png")
        x, y = (k % cols) * tw, (k // cols) * th
        sh.paste(im.resize((tw, th), Image.BILINEAR), (x, y))
        d.text((x + 6, y + th - 26), f"{t:.2f}s", font=font(16), fill=P['amber'])
    sh.save(OUT / "gum_sheet.png")
    first, last = np.asarray(frame(0.0)), np.asarray(frame(29 / 30 + 29.0))
    print("sheet ok; loop first==last:", bool((first == last).all()), "diff px:", int((first != last).any(axis=2).sum()))

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); (OUT / "gum_frames").mkdir(exist_ok=True)
    if "--sheet" in args: return sheet()
    from scenes_gum import SCN
    names = [n for n, _, _ in SCN]
    todo = [i for i, n in enumerate(names) if not args or n in args]
    with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
        for n in ex.map(render_part, todo): print("rendered", n, flush=True)
    lst = PARTS / "list.txt"
    lst.write_text("".join(f"file '{part_path(i, n).name}'\n" for i, n in enumerate(names)))
    vid = OUT / "gum_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)], check=True)
    wav = OUT / "gum_audio.wav"
    if not wav.exists(): subprocess.run([sys.executable, str(ROOT / "audio_gum.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "gum.mp4")], check=True)
    print("done ->", OUT / "gum.mp4")

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
