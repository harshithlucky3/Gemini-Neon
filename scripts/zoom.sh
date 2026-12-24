S="${SCRATCH_DIR:-./tmp}"; B="${BLENDER_BIN:-/c/Program Files/Blender Foundation/Blender 4.5/blender.exe}"; mkdir -p "$S/z"
"$B" -b ../blend/Gemini_Neon.blend -P zoom.py -- "$S/z" "$@" 2>&1 | grep -E "DONE|rror"
python - "$S" "${@:2}" <<'P'
import sys; sys.path.insert(0,'.'); from grade import *
for q in sys.argv[2:]:
    n=q.split(',')[0]; x=load(f'{sys.argv[1]}/z/{n}.exr'); g=grade(x,0,bl=((6.6*1920/x.shape[1],.03),(21*1920/x.shape[1],.02),(60*1920/x.shape[1],.01))); cv2.imwrite(f'{sys.argv[1]}/z/{n}.png',g[...,::-1])
P
