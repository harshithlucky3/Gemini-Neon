"""Blender 4.5: builds the whole sign, its wiring, lighting and animation, saves Gemini_Neon.blend"""
import bpy, numpy as np, json, os, math, random
from mathutils import Vector, Matrix
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; FPS=30; END=336; SLIDE=1.67; CAMD=26.0
random.seed(4)
# ---------- helpers ----------
def un(px,py,z):                       # photo pixel -> world point at height z off the wall
    k=(CAMD+.5-z)/CAMD; return Vector(((px-1000)*.01*k,-(py-558.5)*.01*k,z))
G={}
for g in('GEM','FOUR','NEON','TWO','STATIC'):
    e=bpy.data.objects.new('GRP_'+g,None); sc.collection.objects.link(e); e.empty_display_size=.3; G[g]=e
def put(o,g,power=None,vis=True):
    sc.collection.objects.link(o); o.parent=G[g]
    if g in('FOUR','TWO') and o.data.materials and o.data.materials[0].name+'_fade' in bpy.data.materials: o.data.materials[0]=bpy.data.materials[o.data.materials[0].name+'_fade']
    o['vis']=1.0; o['flat']=float(o.name.startswith(('d1_','d2_'))); o['power']=1.0; o['grp']=g; return o
def nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); return m,t
def N(t,k,**kw):
    n=t.nodes.new('ShaderNode'+k)
    for a,b in kw.items():
        if a.startswith('i_'): n.inputs[a[2:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def attr(t,name): return N(t,'Attribute',attribute_type='OBJECT',attribute_name=name).outputs['Fac']
def math_(t,op,a,b=None):
    n=N(t,'Math',operation=op)
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: t.links.new(v,n.inputs[i])
    return n.outputs[0]
def opaque(t,shader): t.links.new(shader,N(t,'OutputMaterial').inputs[0])
def dissolve(t,shader):                # 'vis' object property fades anything away, shadows included
    tr=N(t,'BsdfTransparent'); mx=N(t,'MixShader'); out=N(t,'OutputMaterial')
    t.links.new(attr(t,'vis'),mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(shader,mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0])
def radial(t):                         # 0 on the tube axis, 1 on its silhouette
    ge=N(t,'NewGeometry'); d=N(t,'VectorMath',operation='DOT_PRODUCT'); t.links.new(ge.outputs['Normal'],d.inputs[0]); t.links.new(ge.outputs['Incoming'],d.inputs[1])
    c=math_(t,'MINIMUM',math_(t,'ABSOLUTE',d.outputs['Value']),1.0)
    return math_(t,'SQRT',math_(t,'SUBTRACT',1.0,math_(t,'MULTIPLY',c,c))), ge.outputs['Backfacing'], N(t,'Attribute',attribute_name='lit').outputs['Fac']
def ramp(t,fac,stops):
    r=N(t,'ValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1) if len(c)==3 else c
    t.links.new(fac,r.inputs[0]); return r.outputs[0]
# ---------- materials ----------
def gas():
    m,t=nt('neon_gas'); u,bf,dep=radial(t); K=7.4
    va=N(t,'Attribute',attribute_name='valley').outputs['Fac']; u=math_(t,'POWER',u,math_(t,'ADD',1.0,math_(t,'MULTIPLY',attr(t,'flat'),2.2)))
    u=math_(t,'MAXIMUM',u,math_(t,'MULTIPLY',va,.80))
    prof=[(0,1),(.3,.92),(.44,.62),(.55,.32),(.67,.15),(.8,.06),(.93,.018),(1,.0)]
    c=ramp(t,u,[(p,(v,v*(.27+.09*v),v*(.075+.125*v))) for p,v in prof])
    tc=N(t,'TexCoord'); no=N(t,'TexNoise',i_Scale=2.2,i_Detail=2.0); t.links.new(tc.outputs['Object'],no.inputs['Vector'])
    f=math_(t,'ADD',math_(t,'MULTIPLY',no.outputs['Fac'],.35),.82)
    s=math_(t,'MULTIPLY',math_(t,'MULTIPLY',attr(t,'power'),K),math_(t,'MULTIPLY',math_(t,'MULTIPLY',f,dep),math_(t,'SUBTRACT',1.0,bf)))
    warm=N(t,'Mix',data_type='RGBA',blend_type='MULTIPLY',clamp_result=False); lo=N(t,'MapRange',i_From_Min=.02,i_From_Max=.75,i_To_Min=1.0,i_To_Max=0.0); t.links.new(attr(t,'power'),lo.inputs['Value'])
    t.links.new(lo.outputs[0],warm.inputs['Factor']); t.links.new(c,warm.inputs[6]); warm.inputs[7].default_value=(1,.48,.10,1)
    em=N(t,'Emission'); t.links.new(warm.outputs[2],em.inputs[0]); t.links.new(math_(t,'MULTIPLY',s,attr(t,'vis')),em.inputs[1])
    tr=N(t,'BsdfTransparent'); ad=N(t,'AddShader'); out=N(t,'OutputMaterial')
    t.links.new(em.outputs[0],ad.inputs[0]); t.links.new(tr.outputs[0],ad.inputs[1]); t.links.new(ad.outputs[0],out.inputs[0]); return m
def glass():
    m,t=nt('neon_glass'); u,bf,dep=radial(t)
    o=(1,.34,.085)
    def lv(v,h=0): return (v,v*(.27+.12*h),v*(.055+.055*h))
    def lv(v,h=0): return (v,v*(.20+.18*h),v*(.022+.09*h))
    a=ramp(t,u,[(0,lv(0)),(.45,lv(.03)),(.60,lv(.16)),(.70,lv(.34)),(.80,lv(.24)),(.905,lv(.30)),(.95,lv(1.5,1)),(.985,lv(1.25,.9)),(1,lv(.45,.2))])
    # second, thinner reflection line that comes and goes along the tube
    tc2=N(t,'TexCoord'); n3=N(t,'TexNoise',i_Scale=1.1,i_Detail=1.5); t.links.new(tc2.outputs['Object'],n3.inputs['Vector'])
    pos=N(t,'MapRange',i_From_Min=.35,i_From_Max=.65,i_To_Min=.70,i_To_Max=.86); t.links.new(n3.outputs['Fac'],pos.inputs['Value'])
    dl=math_(t,'DIVIDE',math_(t,'SUBTRACT',u,pos.outputs[0]),.022); line=math_(t,'MULTIPLY',math_(t,'EXPONENT',math_(t,'MULTIPLY',math_(t,'MULTIPLY',dl,dl),-1.0)),.75)
    e2=N(t,'Mix',data_type='RGBA',blend_type='ADD',clamp_result=False); e2.inputs['Factor'].default_value=1; t.links.new(a,e2.inputs[6]); sc_=N(t,'VectorMath',operation='SCALE'); sc_.inputs[0].default_value=(1,.37,.105); t.links.new(line,sc_.inputs['Scale']); t.links.new(sc_.outputs[0],e2.inputs[7]); a=e2.outputs[2]
    tc=N(t,'TexCoord'); n1=N(t,'TexNoise',i_Scale=1.7,i_Detail=2.5); t.links.new(tc.outputs['Object'],n1.inputs['Vector'])
    mod=N(t,'MapRange',i_From_Min=.33,i_From_Max=.67,i_To_Min=.38,i_To_Max=1.3); t.links.new(n1.outputs['Fac'],mod.inputs['Value'])
    em=N(t,'Emission'); t.links.new(a,em.inputs[0]); front=math_(t,'SUBTRACT',1.0,bf)
    st=math_(t,'MULTIPLY',math_(t,'MULTIPLY',mod.outputs[0],attr(t,'power')),math_(t,'MULTIPLY',math_(t,'MULTIPLY',front,dep),attr(t,'vis'))); t.links.new(st,em.inputs[1])
    tint=ramp(t,u,[(0,(.97,.97,.97)),(.7,(.95,.95,.95)),(.93,(.88,.88,.88)),(1,(.66,.66,.66))])
    tr=N(t,'BsdfTransparent'); t.links.new(tint,tr.inputs[0])
    n2=N(t,'TexNoise',i_Scale=9.0,i_Detail=2.0); t.links.new(tc.outputs['Object'],n2.inputs['Vector'])
    bp=N(t,'Bump',i_Strength=.05,i_Distance=.02); t.links.new(n2.outputs['Fac'],bp.inputs['Height'])
    gl=N(t,'BsdfGlossy',i_Roughness=.06); gl.inputs[0].default_value=(1,1,1,1); t.links.new(bp.outputs[0],gl.inputs['Normal'])
    fr=N(t,'Fresnel',i_IOR=1.5); mx=N(t,'MixShader'); t.links.new(math_(t,'MULTIPLY',math_(t,'MULTIPLY',fr.outputs[0],front),attr(t,'vis')),mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2])
    # fade the tint of dissolving glass
    t2=N(t,'BsdfTransparent'); mv=N(t,'MixShader'); t.links.new(attr(t,'vis'),mv.inputs[0]); t.links.new(t2.outputs[0],mv.inputs[1]); t.links.new(mx.outputs[0],mv.inputs[2])
    ad=N(t,'AddShader'); out=N(t,'OutputMaterial'); t.links.new(mv.outputs[0],ad.inputs[0]); t.links.new(em.outputs[0],ad.inputs[1]); t.links.new(ad.outputs[0],out.inputs[0]); return m
def tip(name,c):
    m,t=nt(name); em=N(t,'Emission'); em.inputs[0].default_value=(*c,1); t.links.new(attr(t,'power'),em.inputs[1]); dissolve(t,em.outputs[0]); return m
LIGHT=5.0
def lightm():
    m,t=nt('neon_light'); em=N(t,'Emission'); em.inputs[0].default_value=(1,.108,.0042,1)
    t.links.new(math_(t,'MULTIPLY',math_(t,'MULTIPLY',attr(t,'power'),attr(t,'vis')),LIGHT),em.inputs[1]); out=N(t,'OutputMaterial'); t.links.new(em.outputs[0],out.inputs[0]); return m
def solid(name,*a,**k): _solid(name+'_fade',*a,fade=True,**k); return _solid(name,*a,**k)
def _solid(name,col,rough=.5,metal=0.,bump=0,scale=30,coat=0,rn=0,fade=False):
    m,t=nt(name); b=N(t,'BsdfPrincipled'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if bump or rn:
        tc=N(t,'TexCoord'); n=N(t,'TexNoise',i_Scale=scale,i_Detail=5.0); t.links.new(tc.outputs['Object'],n.inputs['Vector'])
        if bump: bp=N(t,'Bump',i_Strength=bump,i_Distance=.01); t.links.new(n.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
        if rn: mr=N(t,'MapRange',i_To_Min=rough-rn,i_To_Max=rough+rn,i_From_Min=.3,i_From_Max=.7); t.links.new(n.outputs['Fac'],mr.inputs['Value']); t.links.new(mr.outputs[0],b.inputs['Roughness'])
    (dissolve if fade else opaque)(t,b.outputs[0]); return m
def wallm():
    m,t=nt('wall'); b=N(t,'BsdfDiffuse'); b.inputs['Roughness'].default_value=0
    tc=N(t,'TexCoord'); a=N(t,'TexNoise',i_Scale=.55,i_Detail=1.0,i_Roughness=.5); f=N(t,'TexNoise',i_Scale=26.,i_Detail=2.0,i_Roughness=.7)
    for n in(a,f): t.links.new(tc.outputs['Object'],n.inputs['Vector'])
    c=ramp(t,a.outputs['Fac'],[(.25,(.265,.265,.265)),(.75,(.335,.335,.335))]); t.links.new(c,b.inputs['Color'])
    bp=N(t,'Bump',i_Strength=.22,i_Distance=.012); t.links.new(f.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    out=N(t,'OutputMaterial'); t.links.new(b.outputs[0],out.inputs[0]); return m
M=dict(gas=gas(),glass=glass(),light=lightm(),wall=wallm(),
 plate=solid('plate_metal',(.36,.33,.40),.40,1.0,.06,18,rn=.06), screw=solid('screw',(.75,.85,1.0),.22,1.0),
 cable=solid('cable',(.46,.50,.95),.34,0,.05,40), boot=solid('boot_rubber',(.13,.115,.11),.42,0,.12,30), bar=solid('bar',(.34,.30,.40),.4), black=solid('blockout_paint',(.05,.045,.043),.45,0,.1,40),
 dark=tip('tipoff4',(.33,.105,.012)), dot=tip('tipoff_dot',(.26,.105,.06)), wire=solid('wire',(.65,.72,.85),.28,1.0))
# ---------- tubes ----------
d=np.load(H+'/tubes.npz')
def mesh(name,v,f,n=None):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,'f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',np.asarray(f,'i4').ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i4')); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if n is not None: me.normals_split_custom_set_from_vertices(np.asarray(n,'f8'))
    return me
def sweep(p,r,s=8,cap=True):           # low-poly tube for the light carriers
    p=np.asarray(p,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    a=np.cross(t,[.13,.27,.95]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(t,a); q=np.arange(s)*2*np.pi/s
    v=(p[:,None]+r*(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])).reshape(-1,3); n=len(p)
    i=np.arange(n-1)[:,None]*s; j=np.arange(s)[None]; k=(j+1)%s
    return v,np.stack([i+j,i+k,i+s+k,i+s+j],-1).reshape(-1,4)
PIECES={}
for key in [k for k in d.files if k.endswith('path0|v')]:
    nm,g,_,_=key.split('|'); PIECES[nm]=[]
    for s in('glass','gas'):
        me=mesh(f'{nm}_{s}',d[f'{nm}|{g}|{s}|v'],d[f'{nm}|{g}|{s}|f'],d[f'{nm}|{g}|{s}|n']); me.attributes.new('valley','FLOAT','POINT').data.foreach_set('value',d[f'{nm}|{g}|{s}|a']); me.attributes.new('lit','FLOAT','POINT').data.foreach_set('value',d[f'{nm}|{g}|{s}|x']); me.materials.append(M[s]); o=put(bpy.data.objects.new(f'{nm}_{s}',me),g); PIECES[nm].append(o)
        o.visible_diffuse=False;o.visible_shadow=False;o.visible_transmission=False;o.visible_volume_scatter=False
        o.visible_glossy=False
    for pk in [k for k in d.files if k.startswith(f'{nm}|{g}|path')]:
     p=d[pk]; seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=max(3,int(seg[-1]/.10)); q=np.stack([np.interp(np.linspace(0,seg[-1],n),seg,p[:,i]) for i in range(3)],1)
     q[:,2]=np.minimum(q[:,2],.28); v,f=sweep(q,.05); me=mesh(nm+'_light',v,f); me.materials.append(M['light']); o=put(bpy.data.objects.new(nm+'_light',me),g); PIECES[nm].append(o)
     o.visible_camera=False;o.visible_shadow=False;o.visible_transmission=False
# ---------- hardware ----------
def prim(kind,name,g,mat,loc,rot=(0,0,0),bevel=0,**kw):
    getattr(bpy.ops.mesh,'primitive_'+kind+'_add')(**kw); o=bpy.context.object; o.name=name; me=o.data; me.materials.append(M[mat])
    for c in list(o.users_collection): c.objects.unlink(o)
    put(o,g); o.location=loc; o.rotation_euler=rot
    for p in me.polygons: p.use_smooth=kind!='cube'
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.6
    return o
def cyl(name,g,mat,a,b,r,r2=None,bev=.008):
    a,b=Vector(a),Vector(b); v=b-a; r2=r if r2 is None else r2
    return prim('cone',name,g,mat,(a+b)/2,v.to_track_quat('Z','Y').to_euler(),bev,vertices=40,radius1=r,radius2=r2,depth=v.length)
def screw(px,py,g,z=.135,r=.036,mat='screw'):
    p=un(px,py,z); a=random.uniform(0,3.1)
    cyl('washer',g,mat,p-Vector((0,0,.008)),p+Vector((0,0,.006)),r*1.55,bev=.003)
    prim('uv_sphere','screw',g,mat,p+Vector((0,0,.006)),segments=28,ring_count=14,radius=r).scale=(1,1,.62)
    prim('cube','slot',g,'black',p+Vector((0,0,.006+r*.6)),(0,0,a),size=1).scale=(r*1.5,r*.3,r*.22)
def plate(x0,y0,x1,y1,g,tilt=0,z=.10,t=.03,shift=0):
    a,b=un(x0,y0,z),un(x1,y1,z); o=prim('cube','plate',g,'plate',((a.x+b.x)/2,(a.y+b.y)/2,z+t/2-.015),(0,0,tilt),.010,size=1); o.scale=(abs(b.x-a.x),abs(b.y-a.y),t)
    bpy.context.view_layer.update()
    c=prim('cube','spacer',g,'black',((a.x+b.x)/2,(a.y+b.y)/2,z/2-.01),(0,0,tilt),.01,size=1); c.scale=(abs(b.x-a.x)*.7,abs(b.y-a.y)*.82,z-.02)
    for q in (o,c):                    # apply scale so bevels stay even
        q.data.transform(Matrix.Diagonal((*q.scale,1))); q.scale=(1,1,1)
r_=math.radians
plate(297,372,333,488,'GEM',r_(6)); screw(313,393,'GEM'); screw(330,477,'GEM')
plate(304,630,340,738,'GEM',r_(-7)); screw(331,642,'GEM'); screw(314,717,'GEM')
plate(108,537,260,573,'GEM'); screw(145,555.5,'GEM'); screw(250,553,'GEM')
plate(396,538,540,574,'GEM'); screw(466,555,'GEM'); screw(520,554,'GEM')
plate(843,570,880,690,'GEM'); screw(862,672,'GEM'); screw(862,590,'GEM')
plate(1251,567,1288,684,'FOUR'); screw(1265,577,'FOUR'); screw(1268,670,'FOUR')
plate(1353,566,1390,684,'NEON'); screw(1365,577,'NEON'); screw(1372,667,'NEON')
plate(1455,426,1491,531,'NEON'); screw(1471,441,'NEON'); screw(1467,505,'NEON')
plate(1801,566,1838,684,'STATIC'); screw(1818,577,'STATIC'); screw(1808,668,'STATIC')
E_=json.load(open(H+'/ends.json'))     # blacked-out returns from each tube end to the wall
for k,(g,x,y,zz) in E_.items():
    X,Y=(x-1000)/100,-(y-558.5)/100; big=k in('N_0','N_1','four_1')
    cyl('ret_'+k,g,'black',(X,Y,.30),(X,Y,.02),.098,.098,.012)
    cyl('collar_'+k,g,'boot',(X,Y,.205),(X,Y,.03),.125 if big else .112,None,.02)
def curve(name,g,mat,pts,r,res=16,radii=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=res; cu.use_fill_caps=True
    s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for i,(q,p) in enumerate(zip(s.points,pts)): q.co=(*p,1); q.radius=radii[i] if radii else 1
    cu.materials.append(M[mat]); return put(bpy.data.objects.new(name,cu),g)
def thru(pts,n=26):                    # densify so NURBS passes through the traced photo points
    p=np.array([tuple(v) for v in pts],float); k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    m=np.gradient(p,k,axis=0); o=[]
    for t in np.linspace(0,k[-1],n):
        i=min(np.searchsorted(k,t,side='right')-1,len(k)-2); h=k[i+1]-k[i]; u=(t-k[i])/h
        o.append((2*u**3-3*u*u+1)*p[i]+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*p[i+1]+(u**3-u*u)*h*m[i+1])
    return o
def cab(name,g,px,r=.036,z=.07,mat='cable',n=30,zs=None): return curve(name,g,mat,thru([un(x,y,zs[i] if zs else z) for i,(x,y) in enumerate(px)],n),r)
cab('feed_top','GEM',[(292,-120),(294,0),(299,120),(299,230),(293,300),(289,360),(290,420),(294,470)],.034)
cab('loop_star','GEM',[(290,470),(297,500),(293,522),(280,537),(256,547)],.036,.10)
cab('thin1','GEM',[(306,470),(306,498),(306,523)],.012,.12); cab('thin2','GEM',[(309,522),(313,548),(318,570),(326,592)],.028,.12)
cab('run1','GEM',[(222,556),(245,559),(276,570),(318,589),(356,602),(400,606),(440,605.5),(490,600),(530,591),(565,588),(600,593),(632,614),(664,640),(695,654),(722,657),(748,649),(768,632),(784,604),(803,570)],.040,.08,n=70)
cab('run2','GEM',[(672,583),(690,596),(712,603),(740,607),(768,606)],.032,.07)
curve('stub_e','GEM','boot',thru([un(780,622,.10),un(792,596,.10),un(805,567,.12)],8),.052)
curve('bar1','GEM','bar',[Vector((-.66,-.735,.33)),Vector((-.26,-.735,.33)),Vector((.14,-.735,.33))],.055); curve('bar2','GEM','bar',[Vector((.94,-.735,.33)),Vector((1.13,-.735,.33)),Vector((1.327,-.735,.33))],.055)
cab('dot1a','GEM',[(984,492),(990,520),(997,550),(1002,580)],.024,.14); cab('dot1b','GEM',[(966,508),(956,540),(952,572),(957,602),(966,622)],.022,.12)
cab('dot2a','GEM',[(1124,496),(1117,525),(1111,560),(1113,592),(1124,614)],.022,.12)
for x in(975.5,1132.3):
    for s in(-3.5,3): curve('lead','GEM','wire',[un(x+s,496,.42),un(x+s,508,.40),un(x+s,519,.44)],.008)
    p=un(x,484,.755); prim('uv_sphere','tipoff','GEM','dot',(p.x,p.y,.735),segments=32,ring_count=16,radius=.04).scale=(1,1,.4)
p=un(1275.5,592.5,.635); prim('uv_sphere','tipoff4','FOUR','dark',p,segments=32,ring_count=16,radius=.052).scale=(1.05,.9,.35)
def clip(x,y,ang,g,z=.5):              # wire clamp round a tube with its little screws
    c=Vector(((x-1000)/100,-(y-558.5)/100,z)); uu=Vector((-math.sin(ang),math.cos(ang),0))
    curve('clamp',g,'wire',[c+uu*.137*math.cos(a)+Vector((0,0,.137*math.sin(a))) for a in np.linspace(.35,-math.pi-.35,18)],.007)
    u=Vector((-math.sin(ang),math.cos(ang),0)); w=Vector((math.cos(ang),math.sin(ang),0))
    for s in(1,-1):
        for e in(-.05,.045):
            q=c+u*s*(.185+random.uniform(-.02,.03))+w*e; prim('uv_sphere','clampscrew',g,'screw',q-Vector((0,0,.05)),segments=20,ring_count=10,radius=.026)
        cyl('clamppost',g,'wire',c+u*s*.15-Vector((0,0,.04)),c+u*s*.17-Vector((0,0,.45)),.012,bev=0)
clip(567,478,0,'GEM'); clip(567,631,0,'GEM'); clip(1677,521,r_(8),'NEON')
cyl('gboot','GEM','boot',un(551,558,.22),un(551,558,.10),.11,.11,.03)
prim('uv_sphere','brass','GEM','wire',un(433,557,.13),segments=24,ring_count=12,radius=.06)
# star foot boot and drop cable
def boot(name,g,a,b,ra,rb):
    a,b=Vector(a),Vector(b); n=12; pts=[a.lerp(b,i/(n-1)) for i in range(n)]
    rr=[ra+(rb-ra)*(3*(i/(n-1))**2-2*(i/(n-1))**3) for i in range(n)]; return curve(name,g,'boot',pts,1.0,10,rr)
boot('star_boot','GEM',un(301,684,.24),un(306,732,.09),.125,.058); cab('drop_left','GEM',[(306,726),(307.5,800),(310,900),(312,1000),(313.5,1117),(314,1260)],.036,.08)
# right-hand feed: stays put, first feeds Neon's n, later the 2
boot('feed_boot','STATIC',un(1815,618,.26),un(1817.5,676,.10),.115,.060); cyl('feed_ring','STATIC','wire',un(1817.5,668,.108),un(1817.5,674,.105),.066,bev=.01)
cab('drop_right','STATIC',[(1817.5,672),(1818,760),(1817.5,900),(1816.5,1000),(1816,1117),(1816,1260)],.036,.09)
# Neon's own jumper with its boot
def jumper(sag): return thru([un(1474,628,.09),un(1492,644+sag*.4,.09),un(1520,652+sag*.8,.09),un(1562,656+sag,.09),un(1592,655+sag*.7,.09),un(1614,651+sag*.3,.09)],24)
J=curve('jumper','NEON','cable',jumper(0),.040)
boot('jump_boot','NEON',un(1690,606,.13),un(1611,652,.10),.105,.062); cyl('jump_ring','NEON','boot',un(1617,650,.10),un(1609,653,.10),.078,bev=.02)
curve('o_loop','NEON','boot',thru([un(1662,612,.10),un(1674,600,.10),un(1690,596,.10),un(1700,602,.10),un(1690,612,.10)],16),.036)
cab('n_link','NEON',[(1722,612),(1733,622),(1748,628)],.045,.14,'boot',8)
# ---------- stretchable wires (shape keys) ----------
def key(o,name,pts):
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k=o.shape_key_add(name=name)
    for q,p in zip(k.data,pts): q.co=p[:3] if len(p)>3 else p
    return k
key(J,'sag',jumper(9)); 
a0=[(985,602),(1008,601),(1035,602),(1062,608),(1095,618),(1130,626.5),(1160,629),(1186,625),(1206,617)]; a1=[(985,602),(1008,601),(1035,602),(1062,608),(1090,617),(1115,625),(1137,630),(1156,630),(1172,626)]
mk=lambda L,z=.08: thru([un(x,y,z) for x,y in L],34)
D=curve('link_4','GEM','cable',mk(a0),.036); key(D,'move',mk(a1))
def bpts(a,b,n=12): a,b=Vector(a),Vector(b); return [a.lerp(b,i/(n-1)) for i in range(n)]
DB=boot('link_4_boot','GEM',un(1264,602,.13),un(1202,619,.09),.085,.056); key(DB,'move',bpts(un(1207,611,.13),un(1170,626.5,.09)))
S=SLIDE*100
l0=[(1821,622),(1821,630),(1820,637),(1818,641),(1816,641),(1815,636),(1814.5,628),(1814,622)]; l1=[(1822-S,622),(1829-S,641),(1690,654),(1717,660),(1745,661),(1772,655),(1797,642),(1810,624)]
Lk=curve('link_2','STATIC','cable',mk(l0,.13),.036); key(Lk,'move',mk(l1,.13))
# the 2's far end sits on its own little standoff
# ---------- wall, room, camera ----------
bpy.ops.mesh.primitive_plane_add(size=90); w=bpy.context.object; w.name='WALL'; w.data.materials.append(M['wall'])
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.52,1.0,1); bg.inputs[1].default_value=.0017
cam=bpy.data.cameras.new('Camera'); co=bpy.data.objects.new('Camera',cam); sc.collection.objects.link(co); sc.camera=co
piv=bpy.data.objects.new('CAM_PIVOT',None); sc.collection.objects.link(piv); piv.location=(0,0,.5); co.parent=piv; co.location=(0,0,CAMD); cam.sensor_width=36; cam.lens=36*CAMD/20.0; cam.clip_end=200
# ---------- animation ----------
def sm(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
rng=np.random.default_rng(7); hum={g:rng.normal(size=END+40) for g in G}
for g in hum: hum[g]=np.convolve(hum[g],[.2,.3,.3,.2],'same')
def p4(f):                             # discharge starves: slow uneven fade with a few stutters
    b=1-sm(f,48,128); b=b**1.35
    for c,w,dp in((56,1.6,.35),(60,1.2,.18),(72,2.0,.5),(77,1.2,.3),(90,2.2,.55),(97,1.4,.6),(107,2.0,.5)): b*=1-dp*math.exp(-((f-c)/w)**2)
    return b
def p2(f):                             # strike: blips, holds, then burns in
    b=0
    for c,w,h in((232,1.0,.55),(237,.9,.3),(243,1.5,.8),(249,.9,.4)): b=max(b,h*math.exp(-((f-c)/w)**2))
    if f>252: b=max(b,(1-math.exp(-(f-252)/3.2))*(1+.16*math.exp(-(f-258)**2/60)))
    return b
def ease(f): return sm(f,136,222)
def key_all(o,path,fn,frames,idx=-1):
    for f in frames:
        v=fn(f)
        if path.startswith('['): o[path[2:-2]]=float(v)
        elif idx>=0: getattr(o,path)[idx]=v
        else: setattr(o,path,v)
        o.keyframe_insert(path,index=idx,frame=f)
ALL=range(1,END+1)
for o in sc.collection.objects:
    g=o.get('grp'); 
    if not g: continue
    lit=o.name.endswith(('_glass','_gas','_light')) or o.name.startswith('tipoff')
    if g=='FOUR':
        key_all(o,'["vis"]',lambda f:1-sm(f,104,146),range(100,150))
    if g=='TWO': key_all(o,'["vis"]',lambda f:sm(f,196,230),range(192,234))
    if lit and g in('FOUR','TWO'):
        b={'FOUR':p4,'TWO':p2}.get(g,lambda f:1.0)
        key_all(o,'["power"]',lambda f:b(f),ALL)
for o in sc.collection.objects:        # nothing invisible is left in the scene
    g=o.get('grp')
    if g in('FOUR','TWO'):
        for f,h in(((1,False),(147,True)) if g=='FOUR' else ((1,True),(196,False))): o.hide_render=h; o.hide_viewport=h; o.keyframe_insert('hide_render',frame=f); o.keyframe_insert('hide_viewport',frame=f)
key_all(G['NEON'],'location',lambda f:-SLIDE*ease(f),range(134,225),0)
for o,nm in((D,'move'),(DB,'move'),(Lk,'move')): key_all(o.data.shape_keys.key_blocks[nm],'value',ease,range(134,225))
def sway(f):                           # slack jumper lags behind the slide, then settles
    v=(ease(f+1)-ease(f-1))*18; r=0
    if f>205: r=math.exp(-(f-205)/22)*math.sin((f-205)*.33)*.55
    return v+r
kb=J.data.shape_keys.key_blocks['sag']; kb.slider_min=-2; kb.slider_max=2; key_all(kb,'value',sway,range(134,END+1))
AZ=float(os.environ.get('AZ',11)); 
def orb(f): return sm(f,40,150)*(1-sm(f,186,312))
key_all(piv,'rotation_euler',lambda f:r_(-AZ)*orb(f),ALL,1); key_all(piv,'rotation_euler',lambda f:r_(-3.2)*orb(f),ALL,0)
key_all(co,'location',lambda f:CAMD-.9*orb(f),ALL,2)
# ---------- render ----------
sc.frame_start=1; sc.frame_end=END; sc.render.fps=FPS; r=sc.render; r.engine='CYCLES'; r.resolution_x=2560; r.resolution_y=1440; r.use_motion_blur=True; r.motion_blur_shutter=.5
c=sc.cycles; c.device='CPU'; c.samples=16; c.use_adaptive_sampling=True; c.adaptive_threshold=.012; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transparent_max_bounces=24; c.transmission_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True; c.sample_clamp_indirect=4; c.use_animated_seed=True
r.use_persistent_data=True; sc.view_settings.view_transform='Standard'
i=r.image_settings; i.file_format='OPEN_EXR'; i.color_depth='16'; i.exr_codec='ZIP'; i.color_mode='RGB'
os.makedirs(ROOT+'/blend',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/blend/Gemini_Neon.blend',compress=True); print('BUILT')
