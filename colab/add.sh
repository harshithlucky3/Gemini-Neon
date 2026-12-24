# add.sh <name> <frames> : one more T4 with its own slice of the film
cd "$(dirname "$0")"; export PYTHONUTF8=1 MSYS_NO_PATHCONV=1; n=$1; t=$(date +%s)
timeout 85 colab --config "cfg/$n.json" new -s neon$n --gpu T4 > new_$n.log 2>&1 </dev/null || { echo "$n NOT GRANTED: $(grep -v -i 'new version\|colab update\|silence' new_$n.log | grep . | tail -2 | cut -c1-160)"; exit 1; }
(bash c.sh $n upload pack.tgz /content/pack.tgz >/dev/null) & (bash c.sh $n exec --timeout 300 -f setup.py | grep -E "Tesla|Blender") & wait
bash c.sh $n exec --timeout 60 --env DIR=frames --env SPP=32 --env FR=$2 --env LANES=2 -f start.py; echo "$n running after $(( $(date +%s)-t ))s"
