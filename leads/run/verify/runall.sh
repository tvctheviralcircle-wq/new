#!/bin/bash
cd /home/user/new/leads/run/verify
run() { in=$1; out=$2; n=$(wc -l < $in)
  while [ "$(wc -l < $out 2>/dev/null || echo 0)" -lt "$n" ]; do python3 fetch.py $in $out 15 >/dev/null 2>&1 || sleep 5; sleep 3; done; }
drop() { python3 -I -c "
import json
rs=[json.loads(l) for l in open('$1')]
open('$1','w').write(''.join(json.dumps(r)+'\n' for r in rs if 'status' in r))"; }
for pair in "all_in.jsonl sites_out.jsonl" "guess_live.jsonl guess_out.jsonl"; do set -- $pair
  run $1 $2; drop $2; run $1 $2; drop $2; run $1 $2
done
echo finished
