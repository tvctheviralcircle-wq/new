import csv, json, re, collections, itertools
items = {i['id']: i['inputs']['Company Name'] for i in json.load(open('leads/run/clay/run_items.json'))}
for l in itertools.chain(*[open(f'leads/run/clay/round{k}.jsonl') for k in (2, 3, 4)]):
    j = json.loads(l); items[j['id']] = j['inputs']['Company Name']
res = {}
for x in json.load(open('leads/run/clay/raw_001.json'))['data']:
    res[x['id']] = ((x.get('result') or {}).get('Domain') or '').strip().lower()
import itertools
for line in itertools.chain(open('leads/run/clay/bulk_results.jsonl'), open('leads/run/clay/bulk_results_r2.jsonl'), open('leads/run/clay/bulk_results_r3.jsonl'), open('leads/run/clay/bulk_results_r4.jsonl')):
    x = json.loads(line); res[x['id']] = ((x.get('result') or {}).get('Domain') or '').strip().lower()
JUNK = set('''amazon.com amazon.co.uk amazon.ca tiktok.com ebay.com walmart.com etsy.com temu.com shein.com aliexpress.com alibaba.com wayfair.com target.com
reddit.com facebook.com instagram.com youtube.com linkedin.com twitter.com x.com pinterest.com whatnot.com bbb.org trustpilot.com yelp.com deviantart.com spotify.com
shopify.com myshopify.com faire.com poshmark.com mercari.com depop.com linktr.ee google.com apple.com wikipedia.org fandom.com imdb.com mynavyexchange.com oliveyoung.com
kickstarter.com indiegogo.com crunchbase.com zoominfo.com dnb.com opencorporates.com bizapedia.com medium.com github.com quora.com tumblr.com wordpress.com wix.com
bestbuy.com homedepot.com lowes.com costco.com macys.com nordstrom.com sephora.com ulta.com kohls.com newegg.com overstock.com chewy.com qvc.com hsn.com
yahoo.com msn.com nytimes.com forbes.com businessinsider.com cnn.com fashionnova.com made-in-china.com dhgate.com 1688.com taobao.com lazada.com shopee.com'''.split())
STOP = set('shop store us usa official llc inc co ltd corp company the tt direct online global brand brands tiktok flagship mall outlet boutique studio'.split())
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())
def core(name):
    toks = [t for t in re.findall(r'[a-z0-9]+', name.lower().replace("'", '')) if t not in STOP]
    return ''.join(toks), toks
cnt = collections.Counter(res.values())
out = []
for sid, name in items.items():
    d = res.get(sid, '')
    sld = norm(d.split('.')[0]) if d else ''
    c, toks = core(name)
    if not d: cls, why = 'No answer', ''
    elif d in JUNK or any(d.endswith('.' + j) for j in JUNK): cls, why = 'Rejected', 'marketplace / social / directory'
    elif cnt[d] >= 4 and not (c and (c in sld or sld in c)): cls, why = 'Rejected', f'same site returned for {cnt[d]} different shops'
    elif c and len(c) >= 4 and (sld == c or (c in sld) or (len(sld) >= 5 and sld in c)): cls, why = 'Name match', 'domain matches the brand / store name'
    elif len(toks) >= 1 and len(toks[0]) >= 5 and sld.startswith(toks[0]): cls, why = 'Name match', 'domain starts with the brand name'
    else: cls, why = 'Unverified', 'domain does not match the name'
    out.append((sid, name, d, cls, why))
json.dump(out, open('leads/run/clay/filtered.json', 'w'))
print(collections.Counter(o[3] for o in out))
import random; random.seed(1)
for cls in ('Name match', 'Unverified'):
    print('--', cls)
    for o in random.sample([o for o in out if o[3] == cls], 25): print('  ', o[1], '|', o[2])
print(cnt.most_common(25))
