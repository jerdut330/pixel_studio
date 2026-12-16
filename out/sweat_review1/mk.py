import sys,subprocess
from PIL import Image
out=sys.argv[1]; ts=[float(x) for x in sys.argv[2:]]
ims=[]
for t in ts:
    fn='d/_t.png'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i','../sweat.mp4','-frames:v','1',fn])
    ims.append(Image.open(fn).convert('RGB').resize((540,960),Image.NEAREST))
W=Image.new('RGB',(540*len(ims),960))
for i,im in enumerate(ims):W.paste(im,(i*540,0))
W.save(out)
