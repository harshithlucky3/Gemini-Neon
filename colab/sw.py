import subprocess
subprocess.run('pkill -f "/content/pk.py"',shell=True)
subprocess.Popen('nice -n 5 /content/blender/4.5/python/bin/python3.11 /content/pk2.py > /content/pk.log 2>&1',shell=True,start_new_session=True); print('switched')
