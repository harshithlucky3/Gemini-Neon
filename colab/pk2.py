# keeps turning finished frames into small DWAA files
import OpenImageIO as o,glob,os,time,sys
def conv(p,q):
    b=o.ImageBuf(p); a=b.get_pixels(o.HALF)[...,:3]; s=o.ImageSpec(a.shape[1],a.shape[0],3,o.HALF); s.attribute('compression','dwaa:60'); w=o.ImageOutput.create(q); w.open(q,s); w.write_image(a); w.close()
if len(sys.argv)>1: conv(*sys.argv[1:]); sys.exit()
os.makedirs('/content/n/small',exist_ok=True)
while len(glob.glob('/content/n/small/f????.exr'))<279:
    for p in sorted(glob.glob('/content/n/frames/f????.exr')):
        q='/content/n/small/'+os.path.basename(p)
        if not os.path.exists(q): conv(p,q[:-4]+'.t.exr'); os.replace(q[:-4]+'.t.exr',q)
    time.sleep(2)
