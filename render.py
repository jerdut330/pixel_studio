import subprocess, os
from scenes import frame, SCN, FPS, W, H
files=[]
for name,a,b in SCN:
    fn=f"scene_{name}.mp4"; tmp=f"tmp_{name}.mp4"
    f0,f1=round(a*FPS),round(b*FPS)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for i in range(f0,f1): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close()
    if p.wait()==0: os.replace(tmp,fn)
    files.append(fn); print(name,flush=True)
open("list.txt","w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","list.txt","-c","copy","video.mp4"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","video.mp4","-i","audio.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","protein_v2_clean.mp4"],check=True)
print("done")
