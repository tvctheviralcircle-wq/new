"""Free search (ddgs) for blank shops -> candidate domains. Resumable. Output JSONL {key, domains:[...]}"""
import csv, json, re, sys, time, random
from concurrent.futures import ThreadPoolExecutor
from ddgs import DDGS
JUNK = re.compile(r'(tiktok|amazon|ebay|walmart|etsy|temu|shein|aliexpress|alibaba|facebook|instagram|youtube|linkedin|twitter|x\.com|pinterest|reddit|yelp|trustpilot|bbb\.org|wikipedia|fastmoss|kalodata|shoplus|tabcut|echotik|google|apple\.com|target\.com|poshmark|mercari|depop|linktr|crunchbase|zoominfo|dnb\.com|bizapedia|opencorporates|trademarkia|sitejabber|scamadviser|quora|medium\.com|yahoo|bing|threads|snapchat|whatnot|faire\.com|wayfair|bestbuy|homedepot|lowes|costco|macys|nordstrom|sephora|ulta|kohls|made-in-china|dhgate|ubuy|desertcart|justia|govinfo|\.gov$)')
OUT = '/home/user/new/leads/run/verify/search_out.jsonl'
rows = [r for r in csv.DictReader(open('/home/user/new/leads/run/websites_checked.csv')) if not r['website']]
try: done = {json.loads(l)['key'] for l in open(OUT)}
except FileNotFoundError: done = set()
rows = [r for r in rows if r['seller_id'] not in done]
def one(r):
    name = r['brand_name'] or r['store_name']; cat = r['main_category'].split(' ')[0].lower().strip('&,')
    doms = []; errs = 0
    for q in (f'{name} official website {cat}', f'"{name}" shop'):
        for attempt in range(2):
            try:
                for x in DDGS().text(q, max_results=8, region='us-en'):
                    h = x.get('href', '')
                    if not h.startswith('http'): continue
                    d = re.sub(r'^www\.', '', h.split('/')[2].lower())
                    if not JUNK.search(d) and d not in doms: doms.append(d)
                break
            except Exception as e:
                errs += 1; time.sleep(2 + random.random() * 3)
        if doms: break
        time.sleep(1)
    return {'key': r['seller_id'], 'domains': doms[:5], 'errs': errs}
with ThreadPoolExecutor(3) as ex, open(OUT, 'a') as f:
    for i, res in enumerate(ex.map(one, rows)):
        f.write(json.dumps(res) + '\n'); f.flush()
print('finished')
