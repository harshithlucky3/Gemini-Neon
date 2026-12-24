import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:]; s=bpy.context.scene; s.cycles.samples=int(a[1]); s.render.resolution_percentage=225; s.render.use_border=True; s.render.use_crop_to_border=True
for q in a[2:]:
    n,f,x0,y0,x1,y1=q.split(','); s.frame_set(int(f)); r=s.render; r.border_min_x=int(x0)/1920; r.border_max_x=int(x1)/1920; r.border_min_y=1-int(y1)/1080; r.border_max_y=1-int(y0)/1080
    r.filepath=f'{a[0]}/{n}.exr'; bpy.ops.render.render(write_still=True); print('DONE',n)
