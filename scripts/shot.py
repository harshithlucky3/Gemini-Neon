"""blender -b file.blend -P shot.py -- outdir samples scale f1,f2,... | a-b[:step]"""
import bpy,sys,time,os
a=sys.argv[sys.argv.index('--')+1:]; s=bpy.context.scene; s.cycles.samples=int(a[1]); s.render.resolution_percentage=int(a[2])
fr=[]
for q in a[3].split(','):
    if '-' in q: r,_,st=q.partition(':'); x,y=map(int,r.split('-')); fr+=range(x,y+1,int(st or 1))
    else: fr.append(int(q))
os.makedirs(a[0],exist_ok=True)
for f in fr:
    p=f'{a[0]}/f{f:04d}.exr'
    if os.path.exists(p): continue
    t=time.time(); s.frame_set(f); s.render.filepath=p[:-4]+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.tmp.exr',p); print('DONE',f,round(time.time()-t,1),flush=True)
