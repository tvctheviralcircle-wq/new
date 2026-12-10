# Build the voice track (sample-accurate to the picture), place SFX by their peaks, mix to -14 LUFS.
# usage (inside a job dir): python3 audio.py <sfx_dir>
import json, subprocess, numpy as np, soundfile as sf, os, sys
SFXD = sys.argv[1]; T = json.load(open('timeline.json')); SR = 48000; FPS = 30
os.makedirs('aud', exist_ok=True)
run = lambda c: subprocess.run(c, check=True, capture_output=True)
run(['ffmpeg', '-v', 'error', '-y', '-i', 'a48.wav', '-af', 'highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,highshelf=f=10000:g=1.5,deesser=i=0.3,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=3', '-ar', '48000', '-ac', '1', 'aud/voice_raw.wav'])
V, _ = sf.read('aud/voice_raw.wav', dtype='float32')
def lufs(x):
    sf.write('aud/_t.wav', x, SR)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'aud/_t.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1])
out = []; mask = []
for it in T['items']:
    n = int(round(it['frames'] * SR / FPS))
    if it['kind'] == 'A':
        s = int(round(it['rs'] * SR)); seg = V[s:s + n].copy(); seg = np.pad(seg, (0, max(0, n - len(seg))))
    else:
        run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.4f' % it['ss'], '-i', it['src'], '-t', '%.4f' % (n / SR), '-vn', '-ac', '1', '-ar', '48000', '-af', 'highpass=f=70', 'aud/_c.wav'])
        seg, _ = sf.read('aud/_c.wav', dtype='float32'); seg = np.pad(seg, (0, max(0, n - len(seg))))[:n]
        seg = seg * 10 ** ((-17 - lufs(seg)) / 20)
    f = int(0.015 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    out.append(seg); mask.append(np.full(len(seg), it['kind'] == 'A'))
voice = np.concatenate(out); mask = np.concatenate(mask)
voice[mask] *= 10 ** ((-17 - lufs(voice[mask])) / 20)
L = {k: sf.read(os.path.join(SFXD, k + '.wav'), dtype='float32')[0] for k in ['tick', 'pop', 'whoosh', 'whoosh_out', 'swoosh', 'riser', 'hit', 'ticker', 'click']}
PEAK = {'whoosh': 0.18, 'whoosh_out': 0.37, 'swoosh': 0.147}
GAIN = {'tick': 0.16, 'pop': 0.33, 'whoosh': 0.42, 'whoosh_out': 0.32, 'swoosh': 0.3, 'riser': 0.35, 'hit': 0.45, 'ticker': 0.22, 'click': 0.5}
bus = np.zeros((len(voice) + SR * 2, 2), np.float32); last = -9
for s in T['sfx']:
    k = s['k']; t = s['t'] - PEAK.get(k, 0)
    if k == 'tick':
        if t - last < 0.09: continue
        last = t
    i = int(t * SR)
    if i < 0: continue
    x = L[k] * GAIN[k] * s.get('g', 1); bus[i:i + len(x)] += x[:len(bus) - i]
bus = bus[:len(voice)]
sf.write('aud/voice.wav', voice, SR); sf.write('aud/mix_pre.wav', np.stack([voice, voice], 1) + bus, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'aud/mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):])
af = f"alimiter=limit=0.79:attack=5:release=60:level=disabled,loudnorm=I=-14:TP=-2.5:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
run(['ffmpeg', '-v', 'error', '-y', '-i', 'aud/mix_pre.wav', '-af', af, '-ar', '48000', 'aud/mix.wav'])
print('audio done: voice', len(voice), 'samples, expected', int(round(T['frames'] * SR / FPS)))
