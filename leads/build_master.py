"""Master sheet: one row per shop with FastMoss data, website, people status and up to 5 decision makers."""
import csv, collections
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
R = '/home/user/new/leads/'
web = {r['seller_id']: r for r in csv.DictReader(open(R + 'run/websites_checked.csv'))}
src = load_workbook(R + 'US_TikTok_Shop_Leads_Nov2026.xlsx', read_only=True)['US Leads (50+ creators)']
it = src.iter_rows(values_only=True); h = next(it); fm = {str(r[14]): r for r in it}
pw = load_workbook(R + 'US_Shop_People.xlsx', read_only=True)
dm = collections.defaultdict(list); allp = collections.Counter(); dm_rows = []; all_rows = []
for r in pw['Decision makers'].iter_rows(min_row=2, values_only=True): dm[r[0]].append(r); dm_rows.append(r)
for r in pw['All people'].iter_rows(min_row=2, values_only=True): allp[r[0]] += 1; all_rows.append(r)
import json, glob
looked = {i['inputs']['Company Domain'] for i in json.load(open(R + 'run/people/test25.json'))['items']}
for f in glob.glob(R + 'run/people/batch*_results.jsonl'):
    looked |= {json.loads(l)['id'] for l in open(f) if json.loads(l)['status'] == 'complete'}
hdr = ['Sales rank', 'Store name', 'Brand name', 'Company name', 'Lead type (guess)', 'Main category', 'Subcategory', 'Nov 2026 sales ($)', 'Units sold', 'Sales growth %', 'Linked creators', 'Products with sales', 'Shop rating',
       'Website', 'Website confidence', 'Website found by', 'People status', 'People found', 'Decision makers found']
for i in range(1, 6): hdr += [f'Decision maker {i}', f'DM {i} title', f'DM {i} LinkedIn']
hdr += ['Email contact', 'Email contact title', 'Work email', 'Email check', 'Second email contact', 'Second contact title', 'Second work email', 'Website note', 'Seller ID', 'FastMoss link']
pick = {x['id']: x for x in json.load(open(R + 'run/email/picked.json'))}
em = {}
for x in json.load(open(R + 'run/email/test25_raw.json'))['data']: em[x['id']] = x
for f in glob.glob(R + 'run/email/batch*_results.jsonl'):
    for l in open(f):
        j = json.loads(l)
        if j['id'] not in em or j['status'] == 'complete': em[j['id']] = j
plan = json.load(open(R + 'run/email/round4_plan.json'))
p2 = {x['id']: x for x in plan['second_chance'] + plan['second_top']}
def email2_cols(site):
    k = site + '#2'
    if k not in p2: return ['', '', '']
    j = em.get(k)
    if not j or j['status'] != 'complete' or not (j.get('result') or {}).get('Work Email'): return ['', '', '']
    return [p2[k]['inputs']['Full Name'], p2[k]['meta']['title'], j['result']['Work Email']]
def email_cols(site):
    if site not in pick: return ['', '', '', '']
    p = pick[site]; name, title = p['inputs']['Full Name'], p['meta']['title']
    j = em.get(site)
    if not j: return [name, title, '', 'Not looked up yet']
    if j['status'] != 'complete': return [name, title, '', 'Not looked up (credits ran out)']
    e = (j.get('result') or {}).get('Work Email', '')
    if not e: return [name, title, '', 'No email found']
    ed = e.split('@')[-1].lower(); root = site.lower()
    ok = ed == root or ed.endswith('.' + root) or root.endswith('.' + ed)
    return [name, title, e, 'Email at brand domain' if ok else 'Email at another domain: check']
out = []; st = collections.Counter()
for sid, w in web.items():
    f = fm[sid]; rk = int(w['rank']); site = w['website']
    if not site: status = 'No website'
    elif site not in looked: status = 'Not looked up (low-confidence website)'
    elif rk in dm: status = 'Decision maker found'
    elif allp[rk]: status = 'People found, no decision-maker title'
    else: status = 'Clay returned nobody'
    st[status] += 1
    row = [rk, f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[10], f[11], f[13], site, w['confidence'], w['source'] if site else '', status, allp[rk] or '', len(dm[rk]) or '']
    for i in range(5):
        p = dm[rk][i] if i < len(dm[rk]) else None
        row += [p[6], p[7], p[8]] if p else ['', '', '']
    row += email_cols(site) if site in looked else ['', '', '', '']
    row += email2_cols(site) if site in looked else ['', '', '']
    row += [w['note'], sid, f[15]]
    out.append(row)
out.sort(key=lambda r: r[0]); print(st, len(out))
wb = Workbook(); ws = wb.active; ws.title = 'Master'
fill = PatternFill('solid', fgColor='1F2937'); font = Font(bold=True, color='FFFFFF')
def put(ws, hdr, data, widths, money=None):
    ws.append(hdr)
    for c in ws[1]: c.fill = fill; c.font = font; c.alignment = Alignment(vertical='center', wrap_text=True)
    for r in data: ws.append(list(r))
    for i, w in enumerate(widths): ws.column_dimensions[L(i + 1)].width = w
    if money:
        for c in ws[money][1:]: c.number_format = '$#,##0'
    ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions; ws.row_dimensions[1].height = 32
put(ws, hdr, out, [7, 28, 20, 26, 12, 22, 22, 14, 10, 10, 10, 10, 8, 26, 11, 22, 26, 8, 9] + [22, 34, 38] * 5 + [22, 30, 32, 26, 22, 30, 32, 50, 20, 30], 'H')
ph = ['Sales rank', 'Store name', 'Brand name', 'Nov sales ($)', 'Linked creators', 'Website', 'Name', 'Job title', 'LinkedIn', 'Location']
put(wb.create_sheet('Decision makers'), ph, dm_rows, [9, 28, 22, 15, 12, 26, 24, 40, 44, 30], 'D')
put(wb.create_sheet('All people'), ph + ['Picked as decision maker'], all_rows, [9, 28, 22, 15, 12, 26, 24, 40, 44, 30, 12], 'D')
s = wb.create_sheet('Summary'); n = len(out)
have = sum(1 for r in out if r[13])
for line in [('US TikTok Shop master lead sheet (local US shops, $10K+ Nov 2026 sales, 50+ linked creators)', ''), ('', ''), ('Shops', n), ('With a website', have), ('  High confidence', sum(1 for r in out if r[14] == 'High')), ('  Medium confidence', sum(1 for r in out if r[14] == 'Medium')), ('  Low confidence (unconfirmed)', sum(1 for r in out if r[14] == 'Low')), ('No website', n - have), ('', '')] + [(k, v) for k, v in st.most_common()] + [('', ''), ('Decision makers (rows)', len(dm_rows)), ('All people (rows)', len(all_rows)), ('Work emails found', sum(1 for r in out if r[hdr.index('Work email')])), ('  at the brand domain', sum(1 for r in out if r[hdr.index('Email check')] == 'Email at brand domain')), ('Shops with a second work email', sum(1 for r in out if r[hdr.index('Second work email')])), ('  at another domain (check)', sum(1 for r in out if r[hdr.index('Email check')].startswith('Email at another')))]:
    s.append(list(line))
s.column_dimensions['A'].width = 80; s.column_dimensions['B'].width = 18; s['A1'].font = Font(bold=True)
wb.move_sheet('Summary', offset=-3)
wb.active = 1
wb.save(R + 'US_TikTok_Shop_Master_Leads.xlsx')
