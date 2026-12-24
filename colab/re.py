import subprocess
print(subprocess.run(r'''pkill -f gpu.py; sleep 2; cd /content/n/frames; rm -f *.tmp.exr; for l in *.lock; do [ -f "${l%.lock}" ] || rm -f "$l"; done; ls f????.exr | wc -l''',shell=True,capture_output=True,text=True,executable='/bin/bash').stdout)
