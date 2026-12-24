import subprocess,os
g=os.environ
subprocess.run('cd /content/n && tar xzf /content/pack.tgz',shell=True,check=True)
for i in range(int(g['LANES'])):
    subprocess.Popen(f"/content/blender/blender -b /content/n/blend/Gemini_Neon.blend -P /content/n/colab/gpu.py -- /content/n/{g['DIR']} {g['SPP']} {g['FR']} > /content/n/lane_{g['DIR']}_{i}.log 2>&1",shell=True,start_new_session=True)
print('started')
