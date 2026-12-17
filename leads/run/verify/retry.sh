#!/bin/bash
cd /home/user/new/leads/run/verify; n=$(wc -l < guess_live.jsonl)
while [ "$(wc -l < guess_out.jsonl)" -lt "$n" ]; do python3 fetch.py guess_live.jsonl guess_out.jsonl 10 >/dev/null 2>&1 || sleep 5; sleep 2; done; echo finished
