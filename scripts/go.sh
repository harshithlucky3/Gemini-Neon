S="${SCRATCH_DIR:-./tmp}"; B="${BLENDER_BIN:-/c/Program Files/Blender Foundation/Blender 4.5/blender.exe}"
[ "$1" = g ] && { python gen_tubes.py || exit 1; shift; }
"$B" -b -P build.py 2>&1 | grep -E "BUILT|Error|error|line|Trace"; rm -rf "$S/a"; "$B" -b ../blend/Gemini_Neon.blend -P shot.py -- "$S/a" ${1:-48} 100 ${2:-1} 2>&1 | grep -E "DONE|Error|error"
[ -f "$S/a/f0001.exr" ] && python cmp.py "$S/a/f0001.exr" "$S/a/" "$S/ref.png"
