#!/bin/bash
# Assemble base video, render graphics over it in 3 parallel chunks, mux the mix, then verify.
# usage: final.sh <job_dir> <out.mp4>
set -e
JOB="$1"; OUT="$2"; TOOLS="$(cd "$(dirname "$0")" && pwd)"
cd "$JOB"
python3 -c "
import json;T=json.load(open('timeline.json'))
open('concat.txt','w').write(''.join(\"file '%s'\n\"%i['file'] for i in T['items']))"
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy base.mp4
NF=$(python3 -c "import json;print(json.load(open('timeline.json'))['frames'])")
BF=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 base.mp4)
echo "timeline frames $NF base frames $BF"
W=3; CH=$(( (NF + W - 1) / W )); rm -f chunks.txt
for i in $(seq 0 $((W-1))); do
  A=$((i*CH)); B=$(( (i+1)*CH < NF ? (i+1)*CH : NF ))
  node "$TOOLS/frames_ov.js" "$TOOLS/gfx" "$JOB/timeline.json" $A $B "$JOB/chunk$i.mp4" "$JOB/base.mp4" > chunk$i.log 2>&1 &
  echo "file 'chunk$i.mp4'" >> chunks.txt
done
wait
grep -h PAGEERR chunk*.log || true
ffmpeg -v error -y -f concat -safe 0 -i chunks.txt -i aud/mix.wav -map 0:v -map 1:a \
  -vf "tpad=stop_mode=clone:stop_duration=0.4" -af "apad=pad_dur=0.4" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact=p=0 "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
mkdir -p verify
ffmpeg -v error -y -i "$OUT" -vf "fps=1/8,scale=480:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x9" -frames:v 1 -q:v 3 verify/sheet.jpg
ffmpeg -v error -y -i "$OUT" -ac 1 -ar 16000 verify/final16.wav
