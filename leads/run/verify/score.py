"""Score fetched homepages against shop name + category."""
import csv, json, re, collections, sys
CAT = {
 'Beauty & Personal Care': 'beauty skin skincare hair makeup cosmetic serum fragrance perfume lash nail shampoo lotion cream glow lip wig body soap deodorant oral teeth cologne scent razor',
 'Womenswear & Underwear': 'women dress apparel clothing fashion bra lingerie leggings shapewear tops wear outfit boutique swim activewear jeans denim',
 'Menswear & Underwear': 'men apparel clothing shirt tee hoodie wear fashion pants jeans underwear streetwear jacket shorts',
 'Health': 'health supplement vitamin wellness capsule gummies nutrition protein probiotic immune sleep relief magnesium collagen herbal',
 'Home Supplies': 'home cleaning storage organizer household decor laundry kitchen bathroom candle',
 'Toys & Hobbies': 'toy toys game games kids puzzle craft hobby plush collectible play card cards fidget model',
 'Sports & Outdoor': 'sport sports fitness outdoor gym workout camping golf bike yoga fishing training athletic hunting',
 'Food & Beverages': 'food snack drink coffee tea flavor candy chocolate sauce beverage organic protein seasoning jerky energy',
 'Fashion Accessories': 'jewelry accessories necklace ring earrings bracelet sunglasses hat watch belt scarf glasses',
 'Phones & Electronics': 'phone case charger electronics headphones earbuds wireless audio speaker camera cable tech device',
 'Kitchenware': 'kitchen cookware knife bottle tumbler cup pan coffee cooking utensil mug blender',
 'Home Improvement': 'home light lighting led tool garden hardware bathroom shower outdoor solar lamp',
 'Pet Supplies': 'pet dog cat pets puppy treats collar litter',
 'Furniture': 'furniture chair sofa desk bed mattress table couch storage',
 'Household Appliances': 'appliance vacuum air fan heater purifier machine cleaner humidifier kitchen maker',
 'Computers & Office Equipment': 'computer laptop keyboard mouse office printer monitor desk tablet stationery pen paper',
 'Automotive & Motorcycle': 'car auto automotive vehicle truck motorcycle parts wheel tire detailing',
 'Shoes': 'shoes shoe sneakers boots sandals footwear slippers heels',
 'Textiles & Soft Furnishings': 'bedding blanket pillow sheets towel curtain rug comforter fabric',
 'Books, Magazines & Audio': 'book books author read publishing novel journal planner music',
 'Luggage & Bags': 'bag bags luggage backpack tote purse handbag wallet suitcase',
 'Tools & Hardware': 'tool tools hardware drill power garden equipment',
 'Collectibles': 'collectible cards card trading coins figures memorabilia pokemon sports anime',
 'Baby & Maternity': 'baby kids maternity mom toddler infant nursing diaper',
 'Jewelry Accessories & Derivatives': 'jewelry gold diamond necklace ring earrings bracelet silver',
 "Kids' Fashion": 'kids children baby girls boys clothing toddler',
}
ECOM = ['add to cart', 'shop now', 'shop all', 'free shipping', 'best sellers', 'cart', 'checkout', 'new arrivals']
STOP = set('shop store us usa official llc inc co ltd corp company the tt direct online global brand brands tiktok flagship mall outlet boutique studio and of'.split())
import unicodedata
def deacc(s): return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode()
def norm(s): return re.sub(r'[^a-z0-9]', '', deacc(s).lower())
def score(name, cat, p):
    """returns verdict, reason"""
    if p.get('error') and 'status' not in p: return 'Dead', 'site did not load'
    st = p.get('status', 0)
    if st in (403, 429, 503, 406, 423) and len(p.get('text', '')) < 400: return 'Blocked', f'site blocked the check (HTTP {st})'
    if st >= 400 and len(p.get('text', '')) < 400: return 'Dead', f'site returned an error (HTTP {st})'
    pk = [x for x in p.get('parked', []) if x != 'dan.com']
    if pk and len(p.get('text', '')) < 1500: return 'Dead', 'parked, for sale or closed: ' + pk[0]
    toks = [t for t in re.findall(r'[a-z0-9]+', deacc(name).lower().replace("'", '')) if t not in STOP]
    core = ''.join(toks)
    head = norm(p.get('title', '') + ' ' + p.get('site', '')); body = norm(p.get('text', '') + p.get('desc', ''))
    dom = norm(p['domain'].split('.')[0]); final = norm(re.sub(r'^https?://(www\.)?', '', p.get('final', '')).split('/')[0].split('.')[0])
    moved = bool(final) and final != dom and not (final in dom or dom in final)
    big = [t for t in toks if len(t) > 2]
    frac = sum(t in head for t in big) / len(big) if big else 0
    name_head = bool(core) and (core in head or (len(big) > 1 and frac >= 0.5 and big[0] in head and len(big[0]) >= 4) or (len(dom) >= 5 and dom in head and big and dom.startswith(big[0]) and len(big[0]) >= 4))
    name_body = bool(core) and core in body
    tk = any(core and (core in norm(h.split('@')[1]) or norm(h.split('@')[1]) in core) for h in p.get('tiktok', []))
    words = set(re.findall(r'[a-z]+', (p.get('title', '') + ' ' + p.get('desc', '') + ' ' + p.get('text', '')).lower()))
    kw = CAT.get(cat, '').split(); cat_hits = [k for k in kw if k in words or k + 's' in words]
    low = (p.get('text', '') + p.get('title', '')).lower()
    ecom = p.get('shopify') or sum(e in low for e in ECOM) >= 2
    thin = len(p.get('text', '')) < 200
    pts = 2 * name_head + (name_body and not name_head) + 2 * tk + (len(cat_hits) >= 2) + (len(cat_hits) >= 1) + bool(ecom) - 2 * moved
    why = []
    if name_head: why.append('name in site title')
    elif name_body: why.append('name on page')
    else: why.append('name not on page')
    if tk: why.append('links to matching TikTok account')
    why.append('sells the right category' if len(cat_hits) >= 2 else 'some category match' if cat_hits else 'category does not match')
    if ecom: why.append('online store')
    if moved: why.append('redirects to another site')
    low2 = (p.get('title', '') + ' ' + p.get('text', '')[:300]).lower()
    if len(p.get('text', '')) < 1500 and any(x in low2 for x in ('parked domain', 'prohibited ip', 'coming soon', 'under construction', 'account suspended', 'default web page')): return 'Dead', 'parked or empty site'
    if thin and not tk:
        if name_head and (cat_hits or ecom): return 'Likely', '; '.join(why) + '; page text is thin'
        return 'Unsure', 'page has almost no readable text'
    if pts >= 5 or (tk and pts >= 4): v = 'Confirmed'
    elif name_head and (len(cat_hits) >= 2 or (cat_hits and ecom)): v = 'Likely'
    elif name_body and len(cat_hits) >= 2 and ecom: v = 'Likely'
    elif not cat_hits and not tk and not ecom: v = 'Wrong'
    elif not (name_head or name_body or tk): v = 'Wrong'
    else: v = 'Unsure'
    return v, '; '.join(why)
if __name__ == '__main__':
    rows = {r['seller_id']: r for r in csv.DictReader(open('/home/user/new/leads/run/websites_all.csv'))}
    out = []
    for l in open(sys.argv[1]):
        p = json.loads(l); r = rows[p['key']]
        v, why = score(r['brand_name'] or r['store_name'], r['main_category'], p)
        out.append({'seller_id': p['key'], 'name': r['brand_name'] or r['store_name'], 'cat': r['main_category'], 'domain': p['domain'], 'verdict': v, 'why': why, 'title': p.get('title', ''), 'conf': r['confidence'], 'source': r['source']})
    json.dump(out, open(sys.argv[2], 'w'))
    print(collections.Counter(o['verdict'] for o in out))
    print(collections.Counter((o['conf'], o['verdict']) for o in out))
    import random; random.seed(5)
    for v in ('Confirmed', 'Likely', 'Unsure', 'Wrong'):
        print('--', v)
        for o in random.sample([o for o in out if o['verdict'] == v], min(14, sum(o['verdict'] == v for o in out))): print('  ', o['name'], '|', o['cat'][:14], '|', o['domain'], '|', o['title'][:50], '|', o['why'][:70])
