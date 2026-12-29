#!/bin/bash
cd /home/user/new/leads/run/verify
for pair in "all_in.jsonl sites_out.jsonl" "guess_live.jsonl guess_out.jsonl"; do set -- $pair; n=$(wc -l < $1)
  while [ "$(wc -l < $2)" -lt "$n" ]; do python3 fetch.py $1 $2 15 >/dev/null 2>&1 || sleep 5; sleep 2; done; done
echo finished
