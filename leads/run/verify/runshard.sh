#!/bin/bash
cd /home/user/new/leads/run/verify; k=$1; in=shard${k}_in.jsonl; out=shard${k}_out.jsonl; n=$(wc -l < $in)
while [ "$(wc -l < $out)" -lt "$n" ]; do python3 fetch.py $in $out 10 >/dev/null 2>&1 || sleep 5; done
