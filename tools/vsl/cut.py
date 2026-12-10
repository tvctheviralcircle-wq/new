# Build the edit list from a keeps spec: last clean take of each line, every silence trimmed tight.
# usage (inside a job dir): python3 cut.py keeps.json
# keeps.json: [[after_time, "start phrase", "end phrase"(, explicit_start_seconds)], ...]
import json, re, sys, numpy as np
I = json.load(open('islands.json')); W = [w for i in I for w in i['words']]
db = np.load('db.npy'); FPS = 30; TH = -45
norm = lambda s: re.sub(r"[^a-z0-9%$]", "", s.lower()); NW = [norm(w['w']) for w in W]
def find(phrase, after):
    p = [norm(x) for x in phrase.split()]
    for i in range(len(W)):
        if W[i]['s'] >= after and NW[i:i+len(p)] == p: return i
    raise SystemExit('not found: %r after %s' % (phrase, after))
keeps = []
for row in json.load(open(sys.argv[1])):
    t, a, b = row[:3]; i = find(a, t); j = find(b, W[i]['s']) + len(b.split()) - 1
    keeps.append({'s': row[3] if len(row) > 3 else round(W[i]['s'] - 0.05, 2), 'e': round(W[j]['e'] + 0.1, 2),
                  'text': ''.join(w['w'] for w in W[i:j+1]).strip(), 'wi': i, 'wj': j, 'ov': len(row) > 3})
def bursts(a, b):
    q = db[int(a*100):int(b*100)] > TH; out = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            out.append([a + i/100, a + j/100]); i = j
        else: i += 1
    m = []
    for x in out:
        if m and x[0] - m[-1][1] < 0.14: m[-1][1] = x[1]
        else: m.append(x)
    return [x for x in m if x[1] - x[0] >= 0.04]
pieces = []; noise = []
for ki, k in enumerate(keeps):
    ws = W[k['wi']:k['wj']+1]
    if k['ov']: ws = [dict(w, s=max(w['s'], k['s'])) for w in ws]
    for bb in bursts(k['s'] - (0 if k['ov'] else 0.08), k['e'] + 0.2):
        has = any(bb[0] - 0.12 <= w['s'] <= bb[1] for w in ws) or any(w['s'] < bb[0] and w['e'] > bb[0] + 0.1 for w in ws)
        if not has: noise.append((ki, round(bb[0], 2), round(bb[1] - bb[0], 2))); continue
        s = bb[0] - 0.04; e = bb[1] + 0.06
        if pieces and pieces[-1]['k'] == ki and s - pieces[-1]['e'] < 0.02: pieces[-1]['e'] = e
        else: pieces.append({'k': ki, 's': s, 'e': e})
    pieces[-1]['e'] += 0.04
for p in pieces:
    p['s'] = round(round(p['s'] * FPS) / FPS, 4); p['e'] = round(round(p['e'] * FPS) / FPS, 4); p['f'] = int(round((p['e'] - p['s']) * FPS))
pieces = [p for p in pieces if p['f'] >= 3]
for i, p in enumerate(pieces): p['file'] = 'seg/b%03d.mp4' % i
json.dump({'keeps': keeps, 'pieces': pieces, 'founders': {}}, open('edl.json', 'w'), indent=0)
print(len(keeps), 'keeps', len(pieces), 'pieces %.1f s' % (sum(p['f'] for p in pieces) / FPS), 'noise dropped', noise)
for i, k in enumerate(keeps): print(i, k['text'])
