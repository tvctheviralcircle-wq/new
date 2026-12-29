"""Tier Clay's website answers and merge the usable ones into websites_all.csv + the spreadsheet."""
import csv, json, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
filt = {o[0]: o for o in json.load(open('leads/run/clay/filtered.json'))}
GOOD = {'com','co','us','shop','store','net','io','global','ai','app','info','org','ca'}
AFFIX = r'^(shop|buy|get|try|drink|eat|wear|my|the|go|use|hello|official|love)|(shop|store|usa|us|official|hq|co|brand|home|beauty|skincare|life|global|inc|llc|apparel|fit|direct)$'
STOP = set('shop store us usa official llc inc co ltd corp company the tt direct online global brand brands tiktok flagship mall outlet boutique studio'.split())
def core(name): return ''.join(t for t in re.findall(r'[a-z0-9]+', name.lower().replace("'", '')) if t not in STOP)
def tier(o):
    sid, name, d, cls, why = o
    if cls == 'No answer': return 'Rejected', 'Clay returned no website'
    if cls == 'Rejected': return 'Rejected', why
    if cls == 'Unverified': return 'Rejected', 'website name does not match the shop name'
    sld, tld = d.split('.', 1); sld = re.sub(r'[^a-z0-9]', '', sld); c = core(name)
    if tld not in GOOD: return 'Plausible', f'name matches but foreign ending (.{tld})'
    s2 = re.sub(AFFIX, '', sld)
    if sld == c or s2 == c or re.sub(AFFIX, '', c) == sld: return 'Verified', 'website name is the shop / brand name'
    return 'Plausible', 'website name partly matches the shop name'
rows = list(csv.DictReader(open('leads/run/websites_all.csv')))
stats = collections.Counter(); clay_rows = []
for r in rows:
    o = filt.get(r['seller_id'])
    if not o: continue
    t, why = tier(o); stats[t] += 1
    clay_rows.append({**r, 'clay_name_used': o[1], 'clay_website': o[2], 'clay_check': t, 'clay_reason': why})
    if t != 'Rejected' and not r['website']:
        r['website'] = o[2]; r['confidence'] = 'High' if t == 'Verified' else 'Medium'
        r['source'] = 'Clay Company Domain'; r['note'] = why
print(stats)
with open('leads/run/websites_all.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open('leads/run/clay/clay_checked.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(clay_rows[0].keys())); w.writeheader(); w.writerows(clay_rows)

wb = Workbook(); hdr_fill = PatternFill('solid', fgColor='1F2937'); hdr_font = Font(bold=True, color='FFFFFF')
def sheet(ws, cols, data, widths):
    ws.append([c[0] for c in cols])
    for c in ws[1]: c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(vertical='center')
    for r in data:
        ws.append([float(r[k]) if k == 'nov_sales_usd' else int(r[k]) if k in ('rank', 'creators') else r[k] for _, k in cols])
    for i, wd in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = wd
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
    for i, (_, k) in enumerate(cols):
        if k == 'nov_sales_usd':
            for c in ws[chr(65 + i)][1:]: c.number_format = '$#,##0'
base = [('Sales rank', 'rank'), ('Store name', 'store_name'), ('Brand name', 'brand_name'), ('Company name', 'company_name'), ('Category', 'main_category'), ('Nov sales (USD)', 'nov_sales_usd'), ('Linked creators', 'creators')]
ws = wb.active; ws.title = 'Website found'
sheet(ws, base + [('Website', 'website'), ('Confidence', 'confidence'), ('Found by', 'source'), ('Note', 'note')], [r for r in rows if r['website']], [9, 30, 24, 30, 24, 15, 12, 28, 11, 20, 50])
ws = wb.create_sheet('No website yet')
sheet(ws, base + [('Note', 'note')], [r for r in rows if not r['website']], [9, 30, 24, 30, 24, 15, 12, 50])
ws = wb.create_sheet('Clay answers checked')
order = {'Verified': 0, 'Plausible': 1, 'Rejected': 2}
sheet(ws, base[:2] + [('Name sent to Clay', 'clay_name_used'), ('Nov sales (USD)', 'nov_sales_usd'), ("Clay's website", 'clay_website'), ('Check result', 'clay_check'), ('Reason', 'clay_reason')],
      sorted(clay_rows, key=lambda r: (order[r['clay_check']], int(r['rank']))), [9, 30, 28, 15, 30, 12, 50])
wb.save('leads/US_Shop_Websites.xlsx')
have = [r for r in rows if r['website']]; print('with website', len(have), 'of', len(rows))
for lo, hi in [(1e6, 1e12), (250e3, 1e6), (100e3, 250e3), (50e3, 100e3), (25e3, 50e3), (10e3, 25e3)]:
    b = [r for r in rows if lo <= float(r['nov_sales_usd']) < hi]; print(int(lo), sum(1 for r in b if r['website']), len(b))
print(collections.Counter(r['source'] for r in have))
