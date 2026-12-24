import subprocess
print(subprocess.run(r'''nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p
mkdir -p /content/n/frames /content/n/test; cd /content
(apt-get -qq update; apt-get -qq install -y libxi6 libxkbcommon0 libxxf86vm1 libxfixes3 libxrender1 libsm6 libgl1 libegl1) >/dev/null 2>&1 &
[ -x blender/blender ] || { wget -q https://download.blender.org/release/Blender4.5/blender-4.5.4-linux-x64.tar.xz && mkdir -p blender && tar xf blender-4.5.4-linux-x64.tar.xz -C blender --strip-components 1 -I 'xz -T0'; }
wait; blender/blender -b --version | head -1; which ffmpeg; python3 -c "import cv2,numpy;print(cv2.__version__,numpy.__version__)"''',shell=True,capture_output=True,text=True,executable='/bin/bash').stdout)
