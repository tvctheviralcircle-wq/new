"""Pick one person per shop (unique website), top sales first, for the Work Email lookup."""
import json, re
from openpyxl import load_workbook
R = '/home/user/new/leads/'
ws = load_workbook(R + 'US_Shop_People.xlsx', read_only=True)['Decision makers']
CREATOR = re.compile(r'influencer|creator|affiliate|tiktok|partnership|community|social media|ugc|ambassador program')
MKT = re.compile(r'\b(cmo|chief marketing|chief growth|chief brand|chief digital|chief commercial|chief revenue)\b|(head|vp|vice president|director|lead|svp|evp)\b.*\b(marketing|growth|e-?commerce|digital|brand|dtc|performance)|\b(marketing|growth|e-?commerce|digital|brand)\b.*\b(director|head|vp|lead)\b')
TOP = re.compile(r'co-?founder|founder|owner|\bceo\b|chief executive|(?<!vice )(?<!vice-)\bpresident|proprietor')
JUNIOR = re.compile(r'coordinator|assistant|specialist|associate|intern')
def prio(t):
    t = (t or '').lower()
    if re.search(r'consultant|freelance|agency', t): return 4
    if CREATOR.search(t) and not JUNIOR.search(t): return 0
    if MKT.search(t): return 1
    if TOP.search(t): return 2
    if CREATOR.search(t): return 3
    return 4
def full(n): 
    parts = (n or '').replace(',', ' ').split()
    return len(parts) >= 2 and len(parts[-1].strip('.')) > 1
shops = {}
for r in ws.iter_rows(min_row=2, values_only=True):
    rank, store, brand, sales, cr, site, name, title, li, loc = r
    shops.setdefault(site, {'rank': rank, 'store': store, 'brand': brand, 'sales': sales, 'site': site, 'people': []})
    shops[site]['people'].append((name, title, li))
out = []
for s in sorted(shops.values(), key=lambda s: -s['sales']):
    ppl = [p for p in s['people'] if full(p[0])]
    if not ppl: continue
    p = sorted(ppl, key=lambda p: prio(p[1]))[0]
    if prio(p[1]) == 4: continue
    inp = {'Full Name': p[0], 'Company Domain': s['site'], 'Company Name': s['brand'] or s['store']}
    if p[2] and p[2].startswith('http'): inp['Social Profile URL'] = p[2].replace('http://', 'https://')
    out.append({'id': f"{s['site']}", 'inputs': inp, 'meta': {'rank': s['rank'], 'store': s['store'], 'title': p[1], 'prio': prio(p[1])}})
json.dump(out, open(R + 'run/email/picked.json', 'w'))
import collections
print(len(out), collections.Counter(o['meta']['prio'] for o in out[:800]))
for o in out[:12]: print(o['meta']['store'], '|', o['inputs']['Full Name'], '|', o['meta']['title'])
