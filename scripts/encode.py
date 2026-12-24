"""python encode.py <exr dir> <out.mp4> [step]  : grade every frame and write the film (still holds reuse one render)"""
import sys, os, subprocess, concurrent.futures as cf
from grade import *
D,OUT=sys.argv[1:3]; ST=int(sys.argv[3]) if len(sys.argv)>3 else 1; END,FPS=336,30
def src(f): return 1 if f<=40 else min(f,318)
r=np.random.default_rng(3).normal(size=END+20); hum=1+.006*np.convolve(r,[.2,.3,.3,.2],'same')     # living mains hum
def one(f):
    g=f if os.path.exists(f'{D}/f{src(f):04d}.exr') else None
    if g is None: return None
    return grade(load(f'{D}/f{src(f):04d}.exr'),.75,f,gain=hum[f])
fr=[f for f in range(1,END+1,ST)]; first=one(1); h,w=first.shape[:2]; w2,h2=w//2*2,h//2*2
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w2}x{h2}','-r',str(FPS/ST),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-x264-params','rc-lookahead=24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
with cf.ThreadPoolExecutor(3) as ex:
    for i in range(0,len(fr),6):
        for f,x in zip(fr[i:i+6],ex.map(one,fr[i:i+6])):
            if x is None: print('missing',f); continue
            if f%30==0: print(f,flush=True)
            p.stdin.write(x[:h2,:w2].tobytes())
p.stdin.close(); print('encoded',OUT,p.wait())
