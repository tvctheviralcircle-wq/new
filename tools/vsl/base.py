# Render each kept piece from the raw at 1080p30, full frame (no zoom).
# usage (inside a job dir): python3 base.py raw/raw.mov
import json, subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
raw = sys.argv[1]; E = json.load(open('edl.json')); P = E['pieces']; os.makedirs('seg', exist_ok=True)
vf = "fps=30,scale=1920:1080:flags=lanczos,eq=contrast=1.03:saturation=1.05,setsar=1"
jobs = [['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', '%.4f' % p.get('vs', p['s']), '-i', raw, '-map', '0:v:0', '-vf', vf, '-frames:v', str(p['f']),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '30', p['file']] for p in P if (len(sys.argv) < 3 or p['file'] in sys.argv[2:])]
def run(c):
    r = subprocess.run(c, capture_output=True, text=True); return c[-1], r.returncode, r.stderr[-200:]
with ThreadPoolExecutor(2) as ex:
    for out, rc, err in ex.map(run, jobs):
        if rc: print('FAIL', out, err, flush=True)
bad = 0
for p in [q for q in P if len(sys.argv) < 3 or q['file'] in sys.argv[2:]]:
    n = int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p['file']]))
    if n != p['f']: print('COUNT', p['file'], n, p['f']); bad += 1
print('done', len(jobs), 'frame-count mismatches', bad)
