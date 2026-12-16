"""Render 11 Spinning v6 (46 s). Adapted from render_floaters.py (1 worker by default: low free RAM).
  python render_spinning_v6.py --sheet          contact sheet of every beat -> out/spinning_v6_sheet.png (+ loop check)
  python render_spinning_v6.py                  render all scenes, concat, add audio -> out/spinning_v6.mp4
  python render_spinning_v6.py tilt twist          re-render only these scenes, then concat + audio again
  python render_spinning_v6.py --audio          (re)build out/spinning_v6_audio.wav before muxing
"""
import subprocess, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"; PARTS = OUT / "spinning_v6_parts"; FRAMES = OUT / "spinning_v6_frames"
SHEET_T = [0,.4,.7,1.1,1.53,2.16, 2.57,3.1,3.6,4.16,4.23,4.6,
           5,5.8,6.6,7.33,8.3,9.1, 9.57,10.4,11.7,12.47,13.6,14.8,
           15.53,16.6,17.8,18.8,19.8,20.7, 21.1,22.2,23.6,24.7,25.5,26.7,
           27.3,29.2,29.43,29.67,31.1,32.6, 33.17,33.6,34.2,34.9,35.7,36.6,
           37,37.4,37.87,38.3,39.2,40.77, 41.24,41.7,42.4,43.2,44.8,46-1/30]
WORKERS = int(os.environ.get("SPINNING_V6_WORKERS", "1"))     # 1 by default (this machine is low on free RAM)

def part_path(i, name):
    return PARTS / f"scene_{i:02d}_{name}.mp4"

def render_part(i):
    from scenes_spinning_v6 import frame, SCN, FPS, W, H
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
    from scenes_spinning_v6 import frame, TOTAL, FPS
    n = round(TOTAL * FPS)
    first, last = np.asarray(frame(0 / FPS)), np.asarray(frame((n - 1) / FPS))
    diff = int((first != last).any(axis=2).sum())
    print("loop first==last:", diff == 0, "diff px:", diff)
    return diff

def _one(t):
    from scenes_spinning_v6 import frame
    im = frame(t); im.save(FRAMES / f"t{t:06.2f}.png"); return t

def comparison():
    from PIL import Image
    from scenes_spinning_v6 import frame
    result=Image.new("RGB",(3*540+8,960),(20,16,18))
    for i,t in enumerate([14.8,27.3,33.6]):
        result.paste(frame(t).resize((540,960),Image.Resampling.BILINEAR),(544*i,0))
    result.save(OUT / "spinning_v6_comparison.png")

def stop_sheet():
    from PIL import Image, ImageDraw
    from scenes_spinning_v6 import frame,font,P
    shots=[872,876,880,886,893,897,915,946,966,1008,1042,1089]
    panel=Image.new("RGB",(4*364+4,3*674+4),(21,17,22))
    d=ImageDraw.Draw(panel)
    for i,j in enumerate(shots):
        x,y=4+364*(i%4),4+674*(i//4)
        panel.paste(frame(j/30).resize((360,640),Image.Resampling.BILINEAR),(x,y))
        d.text((x+10,y+644),f"{j/30:.2f}s",font=font(20),fill=P['amber'])
    panel.save(OUT/"spinning_v6_stop_sheet.png")

def sheet():
    from PIL import Image, ImageDraw
    from scenes_spinning_v6 import font, P, FPS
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
    sh.save(OUT / "spinning_v6_sheet.png")
    print("sheet ->", OUT / "spinning_v6_sheet.png")
    comparison()
    stop_sheet()
    loop_check()

def loop_check_mp4(name="spinning_v6.mp4"):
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
    from scenes_spinning_v6 import frame
    from scenes_spinning_v6 import deflect, section_cam, bundle_paths, cup, ROOT, ROOTS, LENGTHS
    import numpy as np
    stop=np.array([deflect(k/30) for k in range(885,1121)])
    peak=int(np.argmax(stop))
    assert stop[0]==stop[-1]==0 and stop[peak]==1
    assert np.all(np.diff(stop[:peak+1])>=0) and np.all(np.diff(stop[peak:])<=0)
    assert np.max(np.abs(np.diff(stop)))<.025
    from scenes_spinning_v6 import CUT_IN,CUT_OUT,reaction
    assert deflect(CUT_OUT)==0 and deflect(CUT_OUT+1/30)==0
    for i in range(round(CUT_IN*30),round(CUT_OUT*30)): reaction(i/30)
    print("19 reaction frames clear the caption and UI. Upright sensor on return.")
    assert deflect(16.6)<-.92 and deflect(27)==0 and deflect(34.2)>.78
    print("One peak with continuous recovery, 32.2 s. At 34.2 s:",deflect(34.2))
    # Every rod remains entirely embedded, even at the two extrema.
    clearance=1000
    for t in np.arange(8.8,36.8,1/30):
        b=deflect(t)
        if t<16.88 or t>21.59:assert section_cam(t).T(ROOT)==(132,287)
        for xy,x,h in zip(bundle_paths(b),ROOTS,LENGTHS):
            assert np.allclose(xy[0],(x,260))
            assert np.isclose(np.linalg.norm(np.diff(xy,axis=0),axis=1).sum(),h)
            centers,widths=cup(xy[:,1],b)
            clearance=min(clearance,float(np.min(widths-np.abs(xy[:,0]-centers))))
    print("Single uninterrupted stop. Minimum shaft to rim distance:",clearance)
    assert clearance>=4.2
    from scenes_spinning_v6 import CAPS,cap_size,font,_segs,CAP_MAXW
    for i,(a,b,lines) in enumerate(CAPS[2:10],3):
        sz=cap_size(lines)
        widths=[sum(font(sz).getlength(text) for text,_ in _segs(l)) for l in lines]
        print("C%d, font %d, widths:"%(i,sz),widths,flush=True)
        assert len(lines)==2 and 40<=sz and max(widths)<=CAP_MAXW and b-a>=3.5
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
    out = "spinning_v6.mp4"
    t0 = time.time()
    from scenes_spinning_v6 import SCN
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
    wav = OUT / "spinning_v6_audio.wav"
    if "--audio" in args or not wav.exists(): subprocess.run([sys.executable, "-B", str(ROOT / "audio_spinning_v6.py")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / out)], check=True)
    print(f"done -> {OUT / out}  ({time.time() - t0:.0f} s)")
    loop_check_mp4(out)
    # The complete captioned explanation from first turn through room return.
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss","8.8","-i",str(OUT/out),"-t","31.9",
                    "-map","0:v:0","-map","0:a:0","-c:v","libx264","-crf","16","-preset","veryfast",
                    "-threads","4","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",
                    str(OUT/"spinning_v6_explainer.mp4")],check=True)

if __name__ == "__main__":
    os.chdir(ROOT); sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
