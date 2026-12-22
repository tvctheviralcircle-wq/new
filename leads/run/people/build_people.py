"""Build leads/US_Shop_People.xlsx: 'Decision makers' + 'All people' from Clay Find People results."""
import csv, json, re, glob, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
R = '/home/user/new/leads/'
shops = [r for r in csv.DictReader(open(R + 'run/websites_checked.csv')) if r['website']]
RULES = [
 (100, r'\b(co-?founder|founder|owner|ceo|chief executive|president|proprietor)\b'),
 (92, r'\b(cmo|chief marketing|chief growth|chief revenue|chief commercial|chief brand|chief digital|coo|chief operating)\b'),
 (85, r'\b(vp|vice president|head|director|lead|svp|evp)\b.*\b(marketing|growth|e-?commerce|digital|brand|social|influencer|creator|partnership|affiliate|community|tiktok|dtc|performance)'),
 (85, r'\b(marketing|growth|e-?commerce|digital|brand|social|influencer|creator|partnerships?|affiliate|community|tiktok)\b.*\b(director|lead|head|vp)\b'),
 (80, r'\b(influencer|creator|affiliate|tiktok|social media|community|partnerships?|ugc)\b'),
 (72, r'\b(general manager|managing director|partner|principal)\b'),
 (65, r'\b(marketing|e-?commerce|brand|growth|digital|content)\b.*\b(manager|strategist|specialist|coordinator)\b'),
 (60, r'\b(marketing|e-?commerce|growth)\b'),
]
NEG = re.compile(r'\b(intern|assistant to|student|former|retired|ambassador|freelance|volunteer)\b')
def tscore(t):
    t = (t or '').lower()
    if not t or NEG.search(t): return 0
    for s, pat in RULES:
        if re.search(pat, t): return s
    return 0
people = collections.defaultdict(list)
def add(dom, name, title, li, loc, src):
    if name and not any(p['name'].lower() == name.lower() for p in people[dom]):
        people[dom].append({'name': name, 'title': title or '', 'linkedin': li or '', 'location': loc or '', 'score': tscore(title)})
raw = []
try: raw += [{'id': x['inputs']['Company Domain'] if 'inputs' in x else None, **x} for x in []]
except Exception: pass
t = json.load(open(R + 'run/people/test25_raw.json')); tmap = {i['id']: i['inputs']['Company Domain'] for i in json.load(open(R + 'run/people/test25.json'))['items']}
recs = [(tmap[x['id']], x.get('result') or {}) for x in t['data']]
for f in sorted(glob.glob(R + 'run/people/batch*_results.jsonl')):
    recs += [(json.loads(l)['id'], json.loads(l).get('result') or {}) for l in open(f) if json.loads(l)['status'] == 'complete']
looked = set()
for dom, res in recs:
    looked.add(dom)
    for k, v in res.items():
        if not isinstance(v, dict): continue
        for p in v.get('people', []) or []:
            add(dom, p.get('fullName'), p.get('jobTitle'), p.get('linkedInUrl'), p.get('location'), k)
        for p in v.get('peoples', []) or []:
            add(dom, p.get('name'), p.get('title'), p.get('linkedin_url') or p.get('linkedin'), ', '.join(x for x in (p.get('city'), p.get('state'), p.get('country')) if x), k)
rows_dm, rows_all = [], []; st = collections.Counter()
for s in shops:
    d = s['website']
    if d not in looked: continue
    st['shops looked up'] += 1
    ps = people.get(d, [])
    if not ps: st['no people'] += 1; continue
    st['shops with people'] += 1
    picked = sorted([p for p in ps if p['score'] >= 60], key=lambda p: -p['score'])[:5]
    if picked: st['shops with a decision maker'] += 1
    base = [int(s['rank']), s['store_name'], s['brand_name'], float(s['nov_sales_usd']), int(s['creators']), d]
    for p in picked: rows_dm.append(base + [p['name'], p['title'], p['linkedin'], p['location']])
    for p in ps: rows_all.append(base + [p['name'], p['title'], p['linkedin'], p['location'], 'Yes' if p in picked else ''])
print(st, 'decision makers', len(rows_dm), 'all people', len(rows_all))
wb = Workbook(); fill = PatternFill('solid', fgColor='1F2937'); font = Font(bold=True, color='FFFFFF')
hdr = ['Sales rank', 'Store name', 'Brand name', 'Nov sales (USD)', 'Linked creators', 'Website', 'Name', 'Job title', 'LinkedIn', 'Location']
for title, data, h in (('Decision makers', rows_dm, hdr), ('All people', rows_all, hdr + ['Picked as decision maker'])):
    ws = wb.active if title == 'Decision makers' else wb.create_sheet(title); ws.title = title
    ws.append(h)
    for c in ws[1]: c.fill = fill; c.font = font
    for r in data: ws.append(r)
    for i, w in enumerate([9, 28, 22, 15, 12, 26, 24, 40, 44, 30, 12][:len(h)]): ws.column_dimensions[chr(65 + i)].width = w
    for c in ws['D'][1:]: c.number_format = '$#,##0'
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
wb.save(R + 'US_Shop_People.xlsx')
import random; random.seed(4)
for r in random.sample(rows_dm, 14): print(r[1], '|', r[6], '|', r[7][:50])
