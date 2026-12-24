"""blender -b x.blend -P gpu.py -- outdir samples frames...  several of these share one frame list through lock files"""
import bpy,sys,time,os
a=sys.argv[sys.argv.index('--')+1:]; s=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
print('DEV',[d.name for d in p.devices if d.use],flush=True)
c=s.cycles; c.device='GPU'; c.samples=int(a[1]); c.denoising_use_gpu=True
fr=[]
for q in a[2].split(','):
    x,_,y=q.partition('-'); fr+=range(int(x),int(y or x)+1)
for f in fr:
    o=f'{a[0]}/f{f:04d}.exr'
    try: os.close(os.open(o+'.lock',os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    t=time.time(); s.frame_set(f); s.render.filepath=o[:-4]+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(o[:-4]+'.tmp.exr',o); print('DONE',f,round(time.time()-t,2),flush=True)
