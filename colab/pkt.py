import subprocess
P='/content/blender/4.5/python/bin/python3.11'
print(subprocess.run(f'{P} /content/pk2.py /content/n/test/f0050.exr /content/t50.exr; ls -la /content/t50.exr /content/n/test/f0050.exr',shell=True,capture_output=True,text=True))
if 0: subprocess.Popen(f'nice -n 5 {P} /content/pk2.py > /content/pk.log 2>&1',shell=True,start_new_session=True)
