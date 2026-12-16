"""Render 12 Raisin fingers (46 s). Adapted from render_floaters.py (1 worker by default: low free RAM).
  python render_wrinkles.py --sheet          contact sheet, phone preview and source loop check
  python render_wrinkles.py --check          test caption size, label placement and reach every 0.1 s
  python render_wrinkles.py                  render all scenes, concat, add audio -> out/wrinkles.mp4
  python render_wrinkles.py signal squeeze          re-render only these scenes, then concat + audio again
  python render_wrinkles.py --audio          (re)build out/wrinkles_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "wrinkles_parts"; FRAMES = OUT / "wrinkles_frames"
SHEET_T = [0,.27,.53,.8,.96,1.1, 1.4,1.77,2.5,2.97,3.23,3.8,
           4.07,4.2,4.63,5,5.43,6.1, 6.6,7.2,8.1,8.95,9.5,9.93,
           10.2,10.9,11.8,12.5,13.4,14.9, 15.6,16.5,17.1,17.8,18.63,19.2,
           19.7,20.6,21.15,22.57,23.3,24.2, 25.3,26.5,27.67,28.6,29.3,30,
           30.7,32.4,33.5,34.8,36.1,37.2, 37.7,38.4,38.83,39.3,39.8,40.4,
           40.97,41.16,41.47,41.9,42.4,42.9, 43.33,44.1,44.53,44.93,45.3,46-1/30]
WORKERS = int(os.environ.get("WRINKLES_WORKERS", "1"))     # 1 by default (this machine is low on free RAM)

def part_path(i, name):
    return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_wrinkles import frame, SCN, FPS, W, H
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
    from scenes_wrinkles import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_wrinkles import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def sheet():
    from PIL import Image, ImageDraw
    from scenes_wrinkles import font, P, FPS
    tw, th, cols = 432, 768, 6
    ts = [round(t * FPS) / FPS for t in SHEET_T]
    if WORKERS==1:
        for t in ts:_one(t)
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
    sh.save(OUT / "wrinkles_sheet.png")
    print("sheet ->", OUT / "wrinkles_sheet.png")
    if loop_check(): raise RuntimeError("Source loop mismatch")
    # Muted caption proof. Hold both changes against their fixed guides.
    phone=Image.new("RGB",(4*274,6*484),(20,15,22))
    for i,t in enumerate([0,1.4,2.97,3.8,6.6,8.1,9.5,10.9,14.9,17.8,19.7,23.3,
                          25.3,27.67,30.7,33.5,36.1,38.4,38.83,39.3,39.8,40.4,41.9,43.33]):
        im=Image.open(FRAMES/f"t{round(t*FPS)/FPS:06.2f}.png")
        phone.paste(im.resize((270,480),Image.Resampling.BILINEAR),(i%4*274,i//4*484))
    phone.save(OUT/"wrinkles_phone.png")
    from scenes_wrinkles import frame
    strip=Image.new("RGB",(4*274,2*508),(20,15,22))
    d=ImageDraw.Draw(strip)
    for i,t in enumerate([2.5,2.97,3.23,3.8,39.3,39.8,39.97,40.2]):
        t=round(t*FPS)/FPS
        x,y=(i%4)*274,(i//4)*508
        strip.paste(frame(t).resize((270,480),Image.Resampling.BILINEAR),(x,y))
        d.text((x+10,y+484),f"{t:.2f}s",font=font(18),fill=P['amber'])
    strip.save(OUT/"wrinkles_hand_scan.png")

def transitions():
    from scenes_wrinkles import frame, CAPS, font, cap_size, CAP_MAXW, radius, pose
    from scenes_wrinkles import scan_palm, hand_scan, RAYS, PULP
    import numpy as np
    skin,_,mask=scan_palm()
    assert [len(ray)-2 for ray in RAYS]==[2,3,3,3,3]
    assert all(mask[y,x] for ray in RAYS for x,y in ray)
    assert mask[PULP[1],PULP[0]] and PULP==RAYS[1][-1]
    # The separate index reticle frames the target. Only the beam and X-ray must clip to skin.
    for i in [*range(75,121),*range(1179,1208)]:
        assert np.array_equal(np.asarray(skin)[~mask],np.asarray(hand_scan(i/30,mark=False))[~mask])
    print("Hand-only beam, all 5 rays inside the palm, cuff and background unchanged")
    assert radius(23.3)==65 and radius(26.6)==43
    for a,b,lines in CAPS[:-1]:
        size=cap_size(lines)
        width=max(font(size).getlength(l.replace("**","")) for l in lines)
        print("caption",a,b,size,width)
        assert b-a>=3.5 and size>=40 and width<=CAP_MAXW
    import math
    errors=[]
    for i in range(460):
        t=i/10
        frame(t,errors)
        if t<4.8 or t>=39.3:
            for wrist,elbow in zip(pose(t)[:2],[(50,305),(218,305)]):
                if math.dist(wrist,elbow)>75:errors.append((t,"reach",wrist))
        if i%100==0:print("sampled through",t,flush=True)
    print("460 samples at 0.1 s. Issues",len(errors),errors[:12])
    if errors:raise RuntimeError("Clearance")


def loop_check_mp4(name="wrinkles.mp4"):
    """decode the first and last frame of the MP4 and compare"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / name), "-vf", r"select='eq(n\,0)+eq(n\,1379)'",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    assert len(fr) == 2, "missing loop frame"
    d = (fr[0] != fr[-1]).any(axis=2)
    print(f"mp4 loop: decoded frames {len(fr)}, first vs last diff px: {int(d.sum())}, max abs: {int(np.abs(fr[0].astype(int) - fr[-1]).max())}")

    if d.any(): raise RuntimeError("Decoded loop mismatch")

def main(args):
    OUT.mkdir(exist_ok=True); PARTS.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    if "--sheet" in args:
        sheet()
        if "--check" not in args:return
    if "--check" in args:return transitions()
    out = "wrinkles.mp4"
    t0 = time.time()
    from scenes_wrinkles import SCN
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
    wav = OUT / "wrinkles_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, "-B", str(ROOT / "audio_wrinkles.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / out)], check=True)
    print(f"done -> {OUT / out}  ({time.time() - t0:.0f} s)")
    loop_check_mp4(out)

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
