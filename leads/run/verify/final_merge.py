"""Apply homepage checks to websites_all.csv -> websites_checked.csv + leads/US_Shop_Websites.xlsx"""
import csv, json, collections, sys
sys.path.insert(0, '/home/user/new/leads/run/verify')
from score import score
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
R = '/home/user/new/leads/'
rows = list(csv.DictReader(open(R + 'run/websites_all.csv'))); by = {r['seller_id']: r for r in rows}
name = lambda r: r['brand_name'] or r['store_name']
removed = []; st = collections.Counter()
for l in open(R + 'run/verify/sites_out.jsonl'):
    p = json.loads(l); r = by[p['key']]
    if r['website'] != p['domain']: continue
    v, why = score(name(r), r['main_category'], p); st[('check', v)] += 1
    r['check'] = v
    if v == 'Confirmed': r['confidence'] = 'High'; r['note'] = 'Site opened and checked: ' + why
    elif v == 'Likely': r['confidence'] = 'Medium'; r['note'] = 'Site opened, likely right: ' + why
    elif v in ('Unsure', 'Blocked'): r['confidence'] = 'Low'; r['note'] = 'Could not confirm: ' + why
    else:
        removed.append({**r, 'removed_site': r['website'], 'reason': why}); r['website'] = ''; r['confidence'] = ''; r['note'] = 'Earlier site removed after check: ' + why
best = {}
rank = {'Confirmed': 2, 'Likely': 1}
for l in open(R + 'run/verify/guess_out.jsonl'):
    p = json.loads(l); r = by[p['key']]
    if 'status' not in p: continue
    v, why = score(name(r), r['main_category'], p)
    if v in rank:
        s = (rank[v], 'TikTok' in why, p['domain'].endswith('.com'))
        if p['key'] not in best or s > best[p['key']][0]: best[p['key']] = (s, p['domain'], v, why)
for k, (s, d, v, why) in best.items():
    r = by[k]
    if r['website']: continue
    r['website'] = d; r['source'] = 'Domain guess + site check'; r['confidence'] = 'High' if v == 'Confirmed' else 'Medium'
    r['note'] = 'Guessed address, site opened and checked: ' + why; st[('guess', v)] += 1
for k, v in json.load(open(R + 'run/verify/search_keep.json')).items():
    r = by[k]; d, note = v[0], v[1]
    if not r['website']: r.update(website=d, confidence='Medium', source=v[2] if len(v) > 2 else 'Free search + site check', note=note); st[('search', 'added')] += 1
for r in rows:
    if r['website'] and not r.get('check') and r['source'] != 'Domain guess + site check': r['note'] = r['note'] or ''
print(st)
have = [r for r in rows if r['website']]
print('with website', len(have), collections.Counter(r['confidence'] for r in have), collections.Counter(r['source'] for r in have))
for lo, hi in [(1e6, 1e12), (250e3, 1e6), (100e3, 250e3), (50e3, 100e3), (25e3, 50e3), (10e3, 25e3)]:
    b = [r for r in rows if lo <= float(r['nov_sales_usd']) < hi]; print(int(lo), sum(1 for r in b if r['website']), len(b))
cols0 = ['rank', 'seller_id', 'store_name', 'brand_name', 'company_name', 'main_category', 'nov_sales_usd', 'creators', 'website', 'confidence', 'source', 'note']
with open(R + 'run/websites_checked.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols0, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
wb = Workbook(); fill = PatternFill('solid', fgColor='1F2937'); font = Font(bold=True, color='FFFFFF')
def sheet(ws, cols, data, widths):
    ws.append([c[0] for c in cols])
    for c in ws[1]: c.fill = fill; c.font = font
    for r in data: ws.append([float(r[k]) if k == 'nov_sales_usd' else int(r[k]) if k in ('rank', 'creators') else r.get(k, '') for _, k in cols])
    for i, wd in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = wd
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
    for i, (_, k) in enumerate(cols):
        if k == 'nov_sales_usd':
            for c in ws[chr(65 + i)][1:]: c.number_format = '$#,##0'
base = [('Sales rank', 'rank'), ('Store name', 'store_name'), ('Brand name', 'brand_name'), ('Company name', 'company_name'), ('Category', 'main_category'), ('Nov sales (USD)', 'nov_sales_usd'), ('Linked creators', 'creators')]
ws = wb.active; ws.title = 'Website found'
sheet(ws, base + [('Website', 'website'), ('Confidence', 'confidence'), ('Found by', 'source'), ('Note', 'note')], have, [9, 30, 24, 30, 24, 15, 12, 28, 11, 24, 70])
sheet(wb.create_sheet('No website yet'), base + [('Note', 'note')], [r for r in rows if not r['website']], [9, 30, 24, 30, 24, 15, 12, 70])
sheet(wb.create_sheet('Removed after check'), base[:2] + [('Nov sales (USD)', 'nov_sales_usd'), ('Site removed', 'removed_site'), ('Was found by', 'source'), ('Reason', 'reason')], removed, [9, 30, 15, 30, 24, 70])
wb.save(R + 'US_Shop_Websites.xlsx')
