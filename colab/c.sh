# c.sh <GPU> <cli args...> : talk to that GPU's session
export PYTHONUTF8=1 MSYS_NO_PATHCONV=1; g=$1; shift; c=$1; shift; colab --config "cfg/$g.json" $c -s neon$g "$@" 2>&1 | grep -v -i "new version\|colab update\|silence" | grep .
