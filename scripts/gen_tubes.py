"""Turns the traced centre-lines into clean glass / gas meshes (distance-field surfaces, 100 px = 1 unit)."""
import json, sys, os, numpy as np
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
H=os.path.dirname(os.path.abspath(__file__)); T={k:np.array(v) for k,v in json.load(open(H+'/paths.json')).items()}
RG,RC=12.4,8.8       # glass and gas radius in photo pixels
Z0=50.0              # tube standoff from the wall
def leg(k,x,y0=572,y1=629.5):            # arches end in dead straight legs
    c=T[k].copy(); c=c[(c[:,1]<y0-16)|(np.arange(len(c))<20)]; c[:,0]=np.minimum(c[:,0],x); return np.r_[c,[[x,y] for y in np.arange(y0,y1+.1,4)]]
def sm(c,s=.6):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t,_=splprep(c.T,u=d,s=len(c)*s*.1,k=3); return np.array(splev(np.arange(0,d[-1],1.),t)).T
def back(p,dx=0,dy=0,depth=26):        # tube bending back toward the wall
    x,y=p; return [(x,y,Z0),(x+dx*.35,y+dy*.35,Z0-5),(x+dx*.8,y+dy*.8,Z0-13),(x+dx,y+dy,Z0-depth)]
def rnd(c,r):                          # heat-bent corners: round every sharp vertex of a polyline
    c=np.asarray(c,float); o=[c[0]]
    for a,b,d in zip(c[:-2],c[1:-1],c[2:]):
        u,v=a-b,d-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); q=min(r,lu*.48,lv*.48); p0,p1=b+u/lu*q,b+v/lv*q
        t=np.linspace(0,1,9)[:,None]; o+=list((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(o+[c[-1]])
def z(c): c=np.asarray(c,float); return np.c_[c,np.full(len(c),Z0)]
def R(c): return np.asarray(c)[::-1]
two=np.array([(1743,517),(1750,497),(1765,483),(1785,478),(1806,483),(1821,498),(1825,518),(1818,540),(1801,562),(1776,590)],float)
two=rnd(np.r_[sm(two,.2)[::6],[(1735.5,630.5)],[(1833,630.5)]],7)
P={}; ends={}
def add(name,grp,xy,b0=None,b1=None):
    c=z(xy)
    if b0 is not None: q=back(xy[0],*b0); c=np.r_[q[::-1],c[1:]]; ends[name+'_0']=(grp,*q[-1])
    if b1 is not None: q=back(xy[-1],*b1); c=np.r_[c[:-1],q]; ends[name+'_1']=(grp,*q[-1])
    P[name]=(grp,c)
cut=lambda c,n=8: sm(c)[n:-n]
def join(name,xy,b1):                  # arch welded onto a stem, thinning where it meets it
    g,c=P[name][:2]; q=back(xy[-1],*b1); P[name]=(g,c,*P[name][2:],np.r_[z(xy)[:-1],q]); ends[f'{name}_{len(P[name])}']=(g,*q[-1])
star=np.r_[cut(T['star_tl'][::-1]),[(296.2,434),(298.9,432),(301.6,434)],cut(T['star_tr']),[(417.5,555.4),(419.5,557.4),(417.5,559.4)],cut(T['star_br']),[(300,680),(297.4,682),(294.8,680)],cut(T['star_bl'][::-1]),[(181,559.4),(179,557.4),(181,555.4)]]; star=np.r_[star,star[:1]]
add('star','GEM',star)
add('G','GEM',np.r_[sm(T['G_arc'])[2:-3],[(632.5,557.5)],R([(570,557.5),(575,557.5)])],(0,0),(0,0))
add('e','GEM',np.r_[R(sm(T['e1_arc'])[7:]),[(748.5,572)],[(687,572)]],(0,0),(0,0))
add('m0','GEM',np.array([(781.2,525.5),(781.2,629)]),(0,0),(0,0))
join('m0',sm(leg('m_a1',859)),(0,0)); join('m0',np.r_[[(862,543)],sm(leg('m_a2',934))],(0,0))
add('i1','GEM',np.array([(974,525.5),(974,629)]),(0,0),(0,0))
add('n0','GEM',np.array([(1014,525.5),(1014,629)]),(0,0),(0,0)); join('n0',sm(leg('n1_a',1094)),(0,0))
add('i2','GEM',np.array([(1132.7,525.5),(1132.7,629)]),(0,0),(0,0))
add('four','FOUR',rnd([(1303.5,593),(1198.5,593),(1281.8,472.5),(1282,630)],16),(0,0),(-14,2))
add('N','NEON',rnd([(1379.3,629.5),(1379.3,469.5),(1481.8,641.5),(1481.8,482)],24),(-13,2),(-9,3))
add('e2','NEON',np.r_[R(sm(T['e2_arc'])[6:]),[(1604.5,573)],[(1544,573)]],(0,0),(0,0))
add('o','NEON',sm(T['o'])[3:-3],(0,0),(0,0))
add('q0','NEON',np.array([(1757.7,525.5),(1757.7,629)]),(0,0),(0,0)); join('q0',sm(leg('n2_a',1839)),(-4,0))
add('two','TWO',two,(0,0),(-2,0))
# open arch starts taper into a short dome, dots of the i's are tubes aimed at the viewer
P['d1']=('GEM',np.array([(975.5,483.3,Z0+8),(975.5,483.3,22)])); P['d2']=('GEM',np.array([(1132.3,484,Z0+8),(1132.3,484,22)]))
def dense(c,h=.5):
    o=[c[:1]]
    for a,b in zip(c[:-1],c[1:]):
        n=max(1,int(np.ceil(np.linalg.norm(b-a)/h))); o.append(a+(b-a)*np.linspace(0,1,n+1)[1:,None])
    return np.concatenate(o)
def surf(cs,r,taper=0,h=1.4,sig=1.7):
    ds=[dense(c) for c in cs]; d=np.concatenate(ds); of=np.concatenate([np.zeros(len(ds[0]))]+[taper*np.clip(1-np.arange(len(q))*.5/16,0,1)**1.5 for q in ds[1:]])
    t=cKDTree(d); lo=d.min(0)-r-6*h; n=np.ceil((d.max(0)+r+6*h-lo)/h).astype(int)+1
    g=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i],dtype='f4') for i in range(3)],indexing='ij'),-1).reshape(-1,3)
    co=cKDTree(d[::6]).query(g,distance_upper_bound=r+8*h+2,workers=-1)[0]; ok=np.isfinite(co); D=np.full(len(g),r+8*h,'f4')
    if taper and len(cs)>1:
        k=[cKDTree(q).query(g[ok],workers=-1) for q in ds]; o0=np.split(of,np.cumsum([len(q) for q in ds])[:-1]); D[ok]=np.min([a+o[i] for (a,i),o in zip(k,o0)],0)
    else: D[ok]=t.query(g[ok],workers=-1)[0]
    D=np.minimum(D,r+8*h).reshape(n); D=gaussian_filter(D,sig/h)-sig*sig/(2*r)    # light blur = fused, filleted glass joints
    v,f,_,_=marching_cubes(D,r); G=np.stack([map_coordinates(q,v.T,order=1) for q in np.gradient(D)],1); m=np.linalg.norm(G,axis=1); G/=m[:,None]
    if np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),G[f[:,0]]).mean()<0: f=f[:,::-1]
    val=np.clip((.955-m)/.22,0,1)                                                  # valleys between two strands: weak gradient
    ax=np.clip((d[t.query(v*h+lo,workers=-1)[1],2]-37)/10,0,1); ax=ax*ax*(3-2*ax)      # light dies where the return bend is painted out
    return (v*h+lo).astype('f4'),f.astype('i4'),G.astype('f4'),val.astype('f4'),ax.astype('f4')
def world(v): return np.c_[(v[:,0]-1000)/100,-(v[:,1]-558.5)/100,v[:,2]/100]
out={}
for k,(g,*cs) in P.items():
    rg,rc=(15.6,13.6) if k[0]=='d' else (RG,RC)
    for t,r in(('glass',rg),('gas',rc)):
        v,f,n,val,ax=surf(cs,r,3.2 if t=='gas' else 0); n[:,1]*=-1; f=f[:,::-1]
        out[f'{k}|{g}|{t}|v']=world(v);out[f'{k}|{g}|{t}|f']=f;out[f'{k}|{g}|{t}|n']=n;out[f'{k}|{g}|{t}|a']=val;out[f'{k}|{g}|{t}|x']=ax
    for i,c in enumerate(cs): out[f'{k}|{g}|path{i}|v']=world(c)
np.savez_compressed(H+'/tubes.npz',**out); json.dump({k:[v[0],*map(float,v[1:])] for k,v in ends.items()},open(H+'/ends.json','w'))
print(sum(len(v) for k,v in out.items() if k.endswith('|f')),'tris',len(P),'pieces')
