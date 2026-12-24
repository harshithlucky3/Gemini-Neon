# pull.sh : bring down finished frames in batches until all 279 are here
cd "$(dirname "$0")"; end=$(( $(date +%s)+${1:-1500} ))
while [ $(date +%s) -lt $end ]; do n=$(ls ../frames_gpu/f????.exr 2>/dev/null | wc -l); [ $n -ge 279 ] && { echo "ALL 279 HERE $(date +%T)"; exit 0; }
  have=$(cd ../frames_gpu; ls f????.exr 2>/dev/null | cut -c2-5 | tr '\n' ' '); r=$(bash c.sh T4 exec --timeout 120 --env "HAVE=$have" --env MAX=${MAX:-25} -f tarup.py | grep PACKED); k=$(echo $r | awk '{print $2}')
  [ "${k:-0}" -gt 0 ] || { sleep 6; continue; }
  t=$(date +%s); rm -f b.tar; bash c.sh T4 download /content/b.tar b.tar >/dev/null; tar xf b.tar -C ../frames_gpu 2>/dev/null || { echo "bad batch, retry"; continue; }
  echo "$(date +%T) $r, $(( $(stat -c %s b.tar)/1048576 ))MB in $(( $(date +%s)-t ))s"; done; echo "TIME UP with $n"
