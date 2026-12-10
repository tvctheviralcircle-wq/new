# Shared timeline builder for TVC VSL edits.
# A job's beat sheet does:  from timeline_lib import *; init(FIX={...}); <beats>; finish(layout={...})
import json, re, subprocess
FPS = 30
norm = lambda s: re.sub(r"[^a-z0-9%$]", "", s.lower())
G = {}
EV = []; SFX = []; COVER = []; NOCAP = []; KWS = {}; PILLS = {}; PULSE_EXTRA = []

def init(FIX=None, after=None):
    """Load edl.json + islands.json, lay out the output timeline and map words onto it."""
    E = json.load(open('edl.json')); K = E['keeps']; P = E['pieces']; F = E.get('founders', {})
    I = json.load(open('islands.json')); RW = [w for i in I for w in i['words']]
    after = after or {}
    seq = []
    for pi, p in enumerate(P):
        seq.append(('A', pi)); nxt = P[pi + 1]['k'] if pi + 1 < len(P) else None
        if p['k'] in after and nxt != p['k']:
            for f in after[p['k']]: seq.append(('F', f))
    t = 0.0; items = []
    for kind, ref in seq:
        if kind == 'A':
            p = P[ref]; d = p['f'] / FPS
            items.append({'kind': 'A', 'file': p['file'], 'frames': p['f'], 'o': t, 'd': d, 'rs': p['s'], 'k': p['k']})
        else:
            f = F[ref]; d = f['f'] / FPS
            items.append({'kind': 'F', 'name': ref, 'file': f['file'], 'frames': f['f'], 'o': t, 'd': d, 'src': f['src'], 'ss': f['s']})
        t += d
    KW = {i: [] for i in range(len(K))}
    for k in range(len(K)):
        its = [it for it in items if it['kind'] == 'A' and it['k'] == k]
        for w in RW[K[k]['wi']:K[k]['wj'] + 1]:
            it = next((x for x in its if w['s'] < x['rs'] + x['d'] - 0.05), its[-1])
            a, b = it['rs'], it['rs'] + it['d']
            KW[k].append({'w': w['w'].strip(), 't': round(it['o'] + min(max(w['s'], a), b - 0.1) - a, 3), 'e': round(it['o'] + min(max(w['e'], a + 0.05), b) - a, 3)})
        for x, y in zip(KW[k], KW[k][1:]):
            if y['t'] <= x['t']: y['t'] = round(x['t'] + 0.08, 3)
            if y['e'] <= y['t']: y['e'] = round(y['t'] + 0.1, 3)
    FIX = {k.lower(): v for k, v in (FIX or {}).items()}
    for k, ws in KW.items():
        out = []
        for i, w in enumerate(ws):
            x = w['w']; lx = x.lower()
            if lx in FIX: x = FIX[lx]
            if lx.startswith('shop') and out and out[-1]['w'].lower().startswith('tiktok'): x = 'Shop' + x[4:]
            if (re.fullmatch(r'%[.,?]?', x) or x.startswith('-')) and out:
                out[-1]['w'] += x; out[-1]['e'] = w['e']; continue
            if i == 0 and x[:1].islower(): x = x[:1].upper() + x[1:]
            out.append(dict(w, w=x))
        KW[k] = out
    G.update(K=K, KW=KW, items=items, TOTAL=t, F=F,
             kstart={k: KW[k][0]['t'] for k in KW}, kend={k: KW[k][-1]['e'] for k in KW})

def fi(k, phrase, after=None):
    p = [norm(x) for x in phrase.split()]; ws = G['KW'][k]; n = [norm(w['w']) for w in ws]
    for i in range(len(ws)):
        if after is not None and ws[i]['t'] < after: continue
        if n[i:i + len(p)] == p: return i, i + len(p) - 1
    raise SystemExit('phrase %r not in keep %d: %s' % (phrase, k, ' '.join(w['w'] for w in ws)))
def T(k, ph, after=None): return G['KW'][k][fi(k, ph, after)[0]]['t']
def TE(k, ph, after=None): return G['KW'][k][fi(k, ph, after)[1]]['e']
def kend(k): return G['kend'][k]
def kstart(k): return G['kstart'][k]
def words(k, a=None, b=None):
    ws = G['KW'][k]; i0 = fi(k, a)[0] if a else 0; i1 = fi(k, b, ws[i0]['t'])[1] if b else len(ws) - 1
    return [{'w': w['w'], 't': w['t']} for w in ws[i0:i1 + 1]]
def synth(text, t0, t1):
    ws = text.split(); n = len(ws)
    return [{'w': w, 't': round(t0 + (t1 - t0) * i / max(n, 1), 3)} for i, w in enumerate(ws)]
def sfx(kind, t, g=1.0): SFX.append({'k': kind, 't': round(t, 3), 'g': g})
def ticks(ws):
    for w in ws: sfx('tick', w['t'])
def cut_range(k, a=None, b=None, k2=None, b2=None):
    t0 = (T(k, a) - 0.12) if a else kstart(k) - 0.15
    if k2 is not None: t1 = (TE(k2, b2) + 0.18) if b2 else kend(k2) + 0.12
    else: t1 = (TE(k, b) + 0.18) if b else kend(k) + 0.12
    return round(t0 * FPS) / FPS, round(t1 * FPS) / FPS
def _cover(t0, t1, leak=False):
    COVER.append((t0, t1))
    if leak: EV.append({'type': 'leak', 't': t0}); EV.append({'type': 'leak', 't': t1})

def cream(k, items, a=None, b=None, zoom=None, theme='cream', k2=None, b2=None):
    t0, t1 = cut_range(k, a, b, k2, b2); EV.append({'type': 'cream', 't0': t0, 't1': t1, 'items': items, 'theme': theme, **({'zoom': zoom} if zoom else {})})
    _cover(t0, t1); sfx('whoosh', t0); sfx('whoosh_out', t1, 0.6)
    for it in items:
        if it['k'] == 'small': ticks(it['words'])
        elif it['k'] in ('kw', 'strike'): sfx('tick', it['t'], 1.2)
        elif it['k'] in ('icon', 'logo'): sfx('pop', it['t'])
        elif it['k'] == 'stats':
            for s in it['list']: sfx('pop', s['t']); sfx('ticker', s['t'])
        elif it['k'] == 'ring': sfx('pop', it['t']); sfx('ticker', it['t'])
        elif it['k'] == 'flow': sfx('pop', it['a']['t']); sfx('pop', it['b']['t'])
        elif it['k'] == 'steps':
            for s in it['list']: sfx('pop', s['t'])
    return t0, t1
def night(k, label, l1, l2=None, icon='message-circle', a=None, b=None):
    t0, t1 = cut_range(k, a, b); EV.append({'type': 'night', 't0': t0, 't1': t1, 'label': label, 'l1': l1, 'l2': l2 or [], 'icon': icon})
    _cover(t0, t1, leak=True); sfx('whoosh', t0); sfx('whoosh', t1, 0.7); ticks(l1); ticks(l2 or [])
def title(k, lead, big, bigt, a=None, b=None):
    t0, t1 = cut_range(k, a, b); EV.append({'type': 'title', 't0': t0, 't1': t1, 'lead': lead, 'big': big, 'bigt': bigt})
    _cover(t0, t1, leak=True); sfx('riser', t0 - 0.9, 0.8); sfx('whoosh', t0); sfx('hit', bigt); sfx('whoosh', t1, 0.7); ticks(lead)
def carousel(k, items, zt, theme='indigo', k2=None, b2=None):
    t0, t1 = cut_range(k, None, None, k2, b2); EV.append({'type': 'carousel', 'theme': theme, 't0': t0, 't1': t1, 'zt': zt, 'items': items})
    _cover(t0, t1); sfx('whoosh', t0); sfx('whoosh_out', t1, 0.6)
    for it in items: sfx('pop', it['t'])
def invite(k, lead, kwtext, kwt, tc, ty, title_, when, k2=None, b2=None):
    t0, t1 = cut_range(k, None, None, k2, b2)
    EV.append({'type': 'invite', 't0': t0, 't1': t1, 'lead': lead, 'kw': {'text': kwtext, 't': kwt}, 'tc': tc, 'ty': ty, 'title': title_, 'when': when})
    _cover(t0, t1); sfx('whoosh', t0); sfx('whoosh_out', t1, 0.6); ticks(lead); sfx('tick', kwt, 1.2); sfx('pop', tc); sfx('click', ty)
def checklist(k, lead, items, theme='night', k2=None, b2=None):
    t0, t1 = cut_range(k, None, None, k2, b2); EV.append({'type': 'checklist', 't0': t0, 't1': t1, 'lead': lead, 'items': items, 'theme': theme})
    _cover(t0, t1); sfx('whoosh', t0); sfx('whoosh_out', t1, 0.6); ticks(lead)
    for it in items: sfx('pop', it['t']); sfx('click', it['t'] + 0.35)
def kw(k, ph, disp=None): KWS.setdefault(k, []).append((ph, disp))
def pill(k, ph, disp=None): PILLS.setdefault(k, []).append((ph, disp))
def stat(k, at, frm, to, label, prefix='', suffix='', t1=None):
    t0 = T(k, at); t1 = t1 or kend(k) + 0.3
    EV.append({'type': 'stat', 't0': t0, 't1': t1, 'from': frm, 'to': to, 'prefix': prefix, 'suffix': suffix, 'label': label})
    NOCAP.append((t0 - 0.05, t1)); sfx('pop', t0); sfx('ticker', t0)
def bullets(k, rows, t1=None, k_end=None):
    R = []
    for row in rows:
        disp, a, b = row[:3]; kk = row[3] if len(row) > 3 else k
        ra, rb = T(kk, a), TE(kk, b, T(kk, a)); R.append({'words': synth(disp, ra, max(ra + 0.1, rb - 0.15))})
    t0 = R[0]['words'][0]['t'] - 0.1; t1 = t1 or kend(k_end if k_end is not None else k) + 0.4
    EV.append({'type': 'bullets', 't0': t0, 't1': t1, 'rows': R}); NOCAP.append((t0, t1))
    for r in R: sfx('pop', r['words'][0]['t'] - 0.05, 0.8); ticks(r['words'])
def callout(k, at, icon, label, x=None, y=None, t1=None):
    t0 = T(k, at); e = {'type': 'callout', 't0': t0, 't1': t1 or kend(k) + 0.3, 'icon': icon, 'label': label}
    if x is not None: e['x'] = x
    if y is not None: e['y'] = y
    EV.append(e); sfx('pop', t0)
def button(k, at, text, click_at, t1=None):
    EV.append({'type': 'button', 't0': T(k, at), 't1': t1 or kend(k) + 0.6, 'text': text, 'ct': T(k, click_at)}); sfx('click', T(k, click_at))

def finish(layout=None, out='timeline.json'):
    K = G['K']; KW = G['KW']; TOTAL = G['TOTAL']
    def covered(t): return any(a - 0.05 <= t < b for a, b in COVER + NOCAP)
    CAPS = []
    for k in range(len(K)):
        ws = [w for w in KW[k] if not covered(w['t'])]
        if not ws: continue
        marks = {}
        for kind, src in (('kw', KWS), ('pill', PILLS)):
            for ph, disp in src.get(k, []):
                try: i0, i1 = fi(k, ph)
                except SystemExit: print('WARN', kind, k, ph); continue
                marks[KW[k][i0]['t']] = (kind, KW[k][i1]['t'], disp or ' '.join(w['w'] for w in KW[k][i0:i1 + 1]))
        g = []; i = 0
        while i < len(ws):
            w = ws[i]
            if w['t'] in marks:
                kind, tend, disp = marks[w['t']]
                lead = g if len(g) <= 5 else []
                if len(g) > 5: CAPS.append({'words': g})
                j = i
                while j < len(ws) and ws[j]['t'] <= tend: j += 1
                CAPS.append({'words': lead, kind: {'text': disp, 't': w['t']}, 'end': ws[j - 1]['e']}); g = []; i = j; continue
            g.append({'w': w['w'], 't': w['t'], 'e': w['e']})
            txt = ' '.join(x['w'] for x in g)
            brk = (len(g) >= 4 or len(txt) >= 22 or re.search(r'[.,?!]$', w['w']) or
                   (i + 1 < len(ws) and ws[i + 1]['t'] - w['e'] > 0.3) or i + 1 == len(ws))
            if i + 1 < len(ws) and ws[i + 1]['t'] in marks and len(g) <= 5: brk = False
            if brk: CAPS.append({'words': g}); g = []
            i += 1
        if g: CAPS.append({'words': g})
    CAPS = [c for c in CAPS if c['words'] or c.get('kw') or c.get('pill')]
    for c in CAPS:
        first = c['words'][0]['t'] if c['words'] else (c.get('kw') or c.get('pill'))['t']
        last = c.get('end') or c['words'][-1]['e']
        c['t0'] = round(first - 0.06, 3); c['t1'] = round(last + (0.6 if (c.get('kw') or c.get('pill')) else 0.3), 3)
    CAPS.sort(key=lambda c: c['t0'])
    for a, b in zip(CAPS, CAPS[1:]): a['t1'] = min(a['t1'], b['t0'])
    for c in CAPS:
        for x in c['words']: x.pop('e', None)
        c.pop('end', None); EV.append({'type': 'cap', **c})
        if c.get('kw'): sfx('tick', c['kw']['t'], 1.2)
        if c.get('pill'): sfx('swoosh', c['pill']['t'] - 0.35, 0.7)
    for e in EV:   # captions never sit under a bullet list, counter or card
        if e['type'] == 'cap':
            for a_, b_ in NOCAP:
                if a_ > e['t0'] and e['t1'] > a_: e['t1'] = round(a_, 3)
    starts = sorted(c[0] for c in COVER)
    for e in EV:   # overlays finish fading before the next full-screen scene
        if e['type'] in ('cap', 'stat', 'bullets', 'callout', 'button'):
            nxt = [s0 for s0 in starts if s0 > e['t0'] + 0.01]
            if nxt and e['t1'] > nxt[0] - 0.17: e['t1'] = round(nxt[0] - (0 if e['type'] == 'cap' else 0.17), 3)
    cv = sorted(COVER); wins = []; cur = 0.0
    for a, b in cv:
        if a - cur > 0.3: wins.append([round(cur, 3), round(a, 3)])
        cur = max(cur, b)
    if TOTAL + 0.5 - cur > 0.3: wins.append([round(cur, 3), round(TOTAL + 0.5, 3)])
    pulses = list(PULSE_EXTRA)
    for a_, b_ in cv: pulses += [a_ - 0.45, b_ + 0.12]
    for e in EV:
        if e['type'] == 'cap' and (e.get('kw') or e.get('pill')): pulses.append((e.get('kw') or e.get('pill'))['t'])
        if e['type'] in ('stat', 'callout', 'button'): pulses.append(e['t0'])
        if e['type'] == 'bullets': pulses += [r['words'][0]['t'] for r in e['rows']]
    EV.append({'type': 'timer', 'total': TOTAL + 0.4, 'windows': wins, 'pulses': sorted(round(p, 3) for p in pulses if p > 0)})
    order = {'cream': 0, 'night': 0, 'title': 0, 'carousel': 0, 'invite': 0, 'checklist': 0, 'timer': 1, 'cap': 1, 'stat': 1, 'bullets': 1, 'callout': 1, 'button': 1, 'leak': 2}
    EV.sort(key=lambda e: (order[e['type']], e.get('t0', e.get('t', 0))))
    SFX.sort(key=lambda s: s['t'])
    json.dump({'total': TOTAL, 'frames': int(round(TOTAL * FPS)), 'items': G['items'], 'events': EV, 'sfx': SFX, 'cover': COVER, 'layout': layout},
              open(out, 'w'))
    cov = sum(b - a for a, b in COVER)
    print('total %.2f s, %d events, %d captions, %d sfx, %d full-screen scenes, covered %.0f%%' % (TOTAL, len(EV), len(CAPS), len(SFX), len(COVER), 100 * cov / TOTAL))
