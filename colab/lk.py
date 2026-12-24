import os,subprocess
for f in os.environ['FR'].split(','):
    b='/content/n/frames/f%04d.exr'%int(f); print(f,'lock',os.path.exists(b+'.lock'),'frame',os.path.exists(b))
    if not os.path.exists(b) and os.path.exists(b+'.lock'): os.remove(b+'.lock')
print(subprocess.run('grep -n -iE "error|killed|abort" /content/n/lane_frames_*.log | tail -5; ps aux | grep -c "[g]pu.py"; tail -2 /content/n/lane_frames_0.log',shell=True,capture_output=True,text=True).stdout)
