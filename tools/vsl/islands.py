# Re-transcribe each spoken take separately (speech islands split at >0.9 s silence) to expose retakes.
# usage (inside a job dir): python3 islands.py <model_dir> [prompt]
import json, sys, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
model_dir = sys.argv[1]; extra = sys.argv[2] if len(sys.argv) > 2 else ''
a, sr = sf.read('a16.wav', dtype='float32'); hop = 160; n = len(a) // hop
db = 20 * np.log10(np.sqrt((a[:n*hop].reshape(n, hop) ** 2).mean(1) + 1e-12)); np.save('db.npy', db)
idx = np.where(db > -50)[0]; isl = []; s = p = idx[0]
for i in idx[1:]:
    if i - p > 90: isl.append((s, p)); s = i
    p = i
isl.append((s, p)); isl = [(max(0, s-15)/100, min(n, e+20)/100) for s, e in isl if e - s > 25]
m = WhisperModel(model_dir, device='cpu', compute_type='int8', cpu_threads=4); out = []
for s, e in isl:
    r, _ = m.transcribe(a[int(s*sr):int(e*sr)], language='en', beam_size=5, word_timestamps=True, condition_on_previous_text=False,
        initial_prompt="Um, uh, I I, the the, so so, and and, we we. " + extra)
    ws = [{'w': w.word, 's': round(w.start+s, 2), 'e': round(w.end+s, 2)} for x in r for w in x.words]
    out.append({'s': s, 'e': e, 'words': ws}); print('[%6.2f-%6.2f] %s' % (s, e, ''.join(w['w'] for w in ws)), flush=True)
json.dump(out, open('islands.json', 'w'))
