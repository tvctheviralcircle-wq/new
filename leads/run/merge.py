import csv, glob, collections
rows = {r['seller_id']: r for r in csv.DictReader(open('leads/run/run_all.tsv'), delimiter='\t')}
byname = {r['store_name']: r for r in rows.values()}
res = {}
for f in sorted(glob.glob('leads/run/web/part_*.tsv')):
    for r in csv.DictReader(open(f), delimiter='\t'):
        sid = (r.get('seller_id') or '').strip()
        if sid in rows:
            res[sid] = ((r.get('website') or '').strip().lower(), (r.get('confidence') or '').strip().title(), (r.get('note') or '').strip(), 'Claude web search')
pil = 0
for r in csv.DictReader(open('leads/pilot/pilot_50_comparison.csv')):
    b = byname.get(r['store_name'])
    if not b: continue
    w = (r.get('best_verified_website') or '').strip().lower()
    res[b['seller_id']] = (w, 'High' if w else '', 'Pilot: verified by Claude + Clay' if w else 'Pilot: no verified site', 'Pilot (Claude + Clay)')
    pil += 1
out = []
for sid, b in rows.items():
    w, c, n, src = res.get(sid, ('', '', 'MISSING', ''))
    if not w: c = ''
    out.append([b['n'], sid, b['store_name'], b['brand_name'], b['company_name'], b['main_category'], b['gmv'], b['creators'], w, c, src, n])
out.sort(key=lambda x: int(x[0]))
with open('leads/run/websites_all.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rank', 'seller_id', 'store_name', 'brand_name', 'company_name', 'main_category', 'nov_sales_usd', 'creators', 'website', 'confidence', 'source', 'note'])
    w.writerows(out)
print('rows', len(out), 'pilot matched', pil, 'missing', sum(1 for o in out if o[11] == 'MISSING'))
found = [o for o in out if o[8]]
print('found', len(found), collections.Counter(o[9] for o in found))
tiers = [('$1M+', 1e6, 1e18), ('$250K-$1M', 250e3, 1e6), ('$100K-$250K', 100e3, 250e3), ('$50K-$100K', 50e3, 100e3), ('$25K-$50K', 25e3, 50e3), ('$10K-$25K', 0, 25e3)]
for name, lo, hi in tiers:
    t = [o for o in out if lo <= float(o[6]) < hi]
    fo = sum(1 for o in t if o[8])
    print(name, len(t), fo, f'{100*fo/max(1,len(t)):.0f}%')
hasco = [o for o in out if o[4]]
print('with company name', len(hasco), 'found', sum(1 for o in hasco if o[8]))
print('blank with company name', sum(1 for o in out if not o[8] and o[4]), 'blank no company', sum(1 for o in out if not o[8] and not o[4]))
dups = collections.Counter(o[8] for o in found)
print('dup domains', sum(1 for d, c in dups.items() if c > 1), dups.most_common(8))
