"""Fetch homepages. Input JSONL: {"key":..., "domain":...}. Output JSONL with title, description, signals."""
import asyncio, json, re, sys, httpx
from bs4 import BeautifulSoup
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36', 'Accept-Language': 'en-US,en;q=0.9', 'Accept': 'text/html,*/*'}
PARK = ['domain is for sale', 'buy this domain', 'this domain may be for sale', 'hugedomains', 'sedoparking', 'afternic', 'parked free', 'domain parking', 'is available for purchase', 'dan.com', 'godaddy.com/forsale', 'make an offer on this domain', 'this store is unavailable', 'this shop is currently unavailable', 'opening soon']
async def one(cl, sem, rec):
    out = dict(rec)
    async with sem:
        for scheme in ('https://', 'https://www.', 'http://'):
            try:
                r = await cl.get(scheme + rec['domain'], timeout=httpx.Timeout(14, pool=None))
                html = r.text[:600000]
                s = BeautifulSoup(html, 'lxml')
                def meta(**kw):
                    m = s.find('meta', attrs=kw); return (m.get('content') or '').strip()[:300] if m else ''
                for t in s(['script', 'style', 'noscript']): t.extract()
                text = re.sub(r'\s+', ' ', s.get_text(' '))[:2500]
                low = html.lower()
                out.update(status=r.status_code, final=str(r.url)[:200], title=(s.title.string or '').strip()[:200] if s.title and s.title.string else '',
                           desc=meta(name='description') or meta(property='og:description'), site=meta(property='og:site_name'),
                           text=text, tiktok=sorted(set(re.findall(r'tiktok\.com/@[\w.\-]+', low)))[:3], tiktok_any='tiktok' in low,
                           shopify='cdn.shopify.com' in low or 'myshopify' in low, usd='"usd"' in low or 'currency":"usd' in low or 'us$' in low,
                           parked=[p for p in PARK if p in low][:2], size=len(html))
                return out
            except Exception as e:
                out['error'] = type(e).__name__ + ': ' + str(e)[:80]
    return out
async def main(inp, outp, conc=40):
    recs = [json.loads(l) for l in open(inp)]
    done = set()
    try: done = {json.loads(l)['key'] + '|' + json.loads(l)['domain'] for l in open(outp)}
    except FileNotFoundError: pass
    recs = [r for r in recs if r['key'] + '|' + r['domain'] not in done][:240]
    sem = asyncio.Semaphore(conc)
    async with httpx.AsyncClient(headers=UA, follow_redirects=True, limits=httpx.Limits(max_connections=None, max_keepalive_connections=0)) as cl:
        with open(outp, 'a') as f:
            for i, c in enumerate(asyncio.as_completed([one(cl, sem, r) for r in recs])):
                f.write(json.dumps(await c) + '\n')
                if i % 200 == 0: f.flush(); print(i, len(recs), flush=True)
asyncio.run(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 40))
