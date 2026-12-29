"""Pilot workbook: decision makers tab + all people Clay returned (no extra Clay credits)."""
import json, csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

shops = {r['n']: r for r in csv.DictReader(open('pilot_50_comparison.csv'))}
raw = json.load(open('people_raw.json'))['data']
meta = json.load(open('email_meta.json'))
emails = {x['id']: (x.get('result') or {}).get('Work Email') or '' for x in json.load(open('email_raw.json'))['data']}
picked = {}
for id_, m in meta.items():
    picked[(m['n'], m['linkedin'] or m['name'])] = emails[id_]

allrows, dm = [], []
for x in sorted(raw, key=lambda x: int(x['id'][1:])):
    n = x['id'][1:]; s = shops[n]; r = x.get('result') or {}
    a = r.get('Find people at company') or {}; b = r.get('Find Contacts at Company') or {}
    ppl = []
    for p in a.get('people') or []:
        ppl.append((p.get('fullName'), p.get('jobTitle'), p.get('linkedInUrl') or '', p.get('location') or '', ', '.join(p.get('seniorities') or [])))
    for p in b.get('people') or []:
        ppl.append((p.get('name'), p.get('title') or p.get('headline'), p.get('url') or '', p.get('location_name') or p.get('location') or p.get('country') or '', ''))
    total = a.get('total') or b.get('peopleCount') or 0
    base = [s['store_name'], s['best_verified_website'], float(s['nov_sales_usd'] or 0)]
    if not ppl:
        allrows.append(base + ['', '', '', '', total, 'No people in Clay'])
    hit = False
    for nm, title, li, loc, sen in ppl:
        nm2 = ' '.join((nm or '').replace(' M.A.', '').split())
        key = (n, li or nm2)
        is_dm = key in picked
        allrows.append(base + [nm, title, li, loc, total, 'Yes' if is_dm else ''])
        if is_dm:
            hit = True
            dm.append(base + [nm, title, li, picked[key], 'Email found' if picked[key] else 'No email, use LinkedIn'])
    if not hit:
        dm.append(base + ['', '', '', '', 'No people in Clay' if not ppl else 'No decision maker in the people returned'])

wb = Workbook()
def sheet(ws, head, rows, widths, link_col, money_col=3):
    ws.append(head)
    for r in rows: ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F3864')
        c.alignment = Alignment(vertical='center', wrap_text=True)
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        row[money_col-1].number_format = '$#,##0'
        c = row[link_col-1]
        if c.value: c.hyperlink = c.value; c.font = Font(color='0563C1', underline='single')
    ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions

ws = wb.active; ws.title = 'Decision makers'
sheet(ws, ['Store name', 'Website', 'Sales Nov 2026', 'Contact name', 'Job title', 'LinkedIn', 'Work email', 'Status'],
      dm, [26, 26, 15, 26, 44, 50, 36, 38], 6)
ws2 = wb.create_sheet('All people')
sheet(ws2, ['Store name', 'Website', 'Sales Nov 2026', 'Person', 'Job title', 'LinkedIn', 'Location', 'People Clay has at this company', 'Picked as decision maker'],
      allrows, [26, 26, 15, 28, 50, 52, 30, 18, 16], 6)
wb.save('Pilot_24_People.xlsx')
print(len(dm), 'decision-maker rows;', len(allrows), 'all-people rows')
