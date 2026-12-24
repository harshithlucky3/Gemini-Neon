import os,glob,tarfile
h=set(os.environ.get('HAVE','').split()); fs=[p for p in sorted(glob.glob('/content/n/small/f????.exr')) if os.path.basename(p)[1:5] not in h][:int(os.environ['MAX'])]
with tarfile.open('/content/b.tar','w') as t:
    for p in fs: t.add(p,os.path.basename(p))
print('PACKED',len(fs),'of',len(glob.glob('/content/n/frames/f????.exr')),'rendered')
