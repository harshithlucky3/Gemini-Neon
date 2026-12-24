"""Linear EXR -> lens bloom, film shoulder, fine grain -> 8-bit image"""
import cv2, os, subprocess, numpy as np
BPY=os.environ.get('BPY') or r'C:\Program Files\Blender Foundation\Blender 4.5\4.5\python\bin\python.exe'   # its OpenImageIO reads EXR
def load(p):
    c="import OpenImageIO as o,sys;b=o.ImageBuf(sys.argv[1]);a=b.get_pixels(o.HALF)[...,:3];sys.stdout.buffer.write(('%d %d\\n'%a.shape[:2]).encode()+a.tobytes())"
    r=subprocess.run([BPY,'-c',c,p],capture_output=True,check=True).stdout; i=r.index(b'\n'); h,w=map(int,r[:i].split()); return np.frombuffer(r,np.float16,h*w*3,i+1).reshape(h,w,3).astype(np.float32)
def blur(x,s):
    k=max(1,int(s/4)); 
    if k==1: return cv2.GaussianBlur(x,(0,0),s)
    h,w=x.shape[:2]; y=cv2.resize(x,(w//k,h//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(y,(0,0),s/k),(w,h),interpolation=cv2.INTER_CUBIC)
BL=((2.2,.030),(7,.020),(20,.010),(60,.005),(130,.014))
def grade(x,grain=1.0,seed=0,bl=BL,gain=1.0):
    x=np.maximum(x,0)*gain; k=x.shape[1]/1920.; h=np.minimum(x,9.)
    y=x.copy()
    for s,w in bl: y+=w*blur(h,s*k)*np.array([1,.62,.5],np.float32)
    a=.62; y=np.where(y<a,y,a+(1-a)*(1-np.exp(-(y-a)/(1-a)*.62)))      # film shoulder
    y=np.where(y<=.0031308,y*12.92,1.055*np.maximum(y,1e-8)**(1/2.4)-.055)
    if grain:
        r=np.random.default_rng(seed); n=r.normal(size=y.shape[:2]).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.6)*1.9; c=r.normal(size=y.shape).astype(np.float32)
        y=y+((n[...,None]*.7+c*.45)*grain*(.0040+.006*np.sqrt(np.clip(y,0,1))*(1-np.clip(y,0,1))))
    return (np.clip(y,0,1)*255+np.random.default_rng(seed+9).random(y.shape,dtype=np.float32)).clip(0,255).astype(np.uint8)
