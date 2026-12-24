import sys; from grade import *
o=sys.argv[2]; x=load(sys.argv[1]); g=grade(x,0); g=cv2.resize(g,(1920,1080))
r=cv2.imread(sys.argv[3])[...,::-1]; r=cv2.resize(r,(1920,1072),interpolation=cv2.INTER_AREA); R=np.zeros((1080,1920,3),np.uint8); R[4:1076]=r
sv=lambda n,i: cv2.imwrite(o+n,i[...,::-1])
sv('full.png',g)
for n,(a,b,c,d) in dict(k1=(90,350,640,740),k2=(590,410,1140,690),k3=(1110,380,1490,690),k4=(1400,390,1810,690)).items():
    s=1600/(c-a) if n in('k1','k2') else 1300/(c-a); f=lambda i: cv2.resize(i[b:d,a:c],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); sv(n+'.png',np.vstack([f(R),f(g)]))
G2=lambda i:(255*(i/255.)**(1/2.4)).astype(np.uint8); sv('gam.png',np.vstack([G2(R),G2(g)])[::2,::2])
q=lambda i,x,y:tuple(int(v) for v in np.median(i[y-4:y+5,x-4:x+5].reshape(-1,3),0))
for n,x,y in (('topmid',1000,192),('above G',545,410),('far L',40,540),('L',140,470),('star in',285,560),('G in',545,470),('e gap',710,540),('m in',800,570),('n in',1012,560),('4 left',1130,560),('4-N',1287,480),('N-e',1448,500),('o in',1613,540),('right',1830,540),('below',960,720),('low',960,960),('corner',1880,40),('below star',420,800)): print(f'{n:9}',q(R,x,y),q(g,x,y))
for n,x,y0,y1 in(('i2',1087,527,575),('m3',896,550,587)):
    for w,i in(('ref',R),('cg ',g)): print(n,w,[tuple(int(v) for v in np.median(i[y0:y1,z],0)) for z in range(x-15,x+16,2)])
