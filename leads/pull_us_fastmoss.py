"""Pull US local shops at $10K-$30K (Oct 2026) from FastMoss L2 category rankings, tail-first."""
import json, subprocess, os, sys, time
D = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, FASTMOSS_CLIENT_NAME="claude-code")
LO, HI = 10000, 30000
SP = f"{D}/fm_us_state.json"
st = json.load(open(SP)) if os.path.exists(SP) else {"spent": 0, "done": [], "rows": {}, "log": {}}
def save(): json.dump(st, open(SP, "w"))
def page(cat, p):
    args = {"filter": {"date_type": "month", "date_value": "2026-10", "region": "US", "is_cross_border": False,
                       "category_id": int(cat)}, "orderby": [{"field": "usd_gmv", "order": "desc"}], "page": p, "pagesize": 10}
    for _ in range(5):
        out = subprocess.run(["fastmoss", "call", "--tool", "shop_rank_top_selling", "--args", json.dumps(args),
                              "--output", "data"], capture_output=True, text=True, env=ENV).stdout
        time.sleep(1.6)
        if "rate limit" in out: time.sleep(30); continue
        try: d = json.loads(out)
        except json.JSONDecodeError:
            if "recharge" in out.lower() or "insufficient" in out.lower(): raise SystemExit("OUT OF CREDITS")
            print("ERR", out[:200]); return []
        l = d.get("list") or []
        if l: st["spent"] += 1
        return l
    return []
def keep(l, l1):
    for it in l:
        m, s = it["ranking_metrics"], it["shop"]
        g = m.get("period_gmv") or 0
        if LO <= g <= HI and not s.get("is_cross_border"):
            old = st["rows"].get(s["seller_id"])
            if old and old["gmv"] >= g: continue
            st["rows"][s["seller_id"]] = {"shop_name": s.get("shop_name"), "brand_name": s.get("brand_name"),
                "company_name": s.get("company_name") or "", "ranked_in": it["ranking_scope"].get("ranked_category_name"),
                "main_category": (s.get("main_category") or {}).get("category_name") or l1, "gmv": g,
                "units": m.get("period_units_sold"), "gmv_growth": m.get("gmv_growth_rate_percent"),
                "units_growth": m.get("units_sold_growth_rate_percent"), "creators": m.get("linked_creator_count"),
                "products_with_sales": m.get("products_with_sales_count"), "active_products": s.get("active_product_count_total"),
                "rating": s.get("shop_rating"), "shop_type": s.get("shop_type_code")}
cats = json.load(open(f"{D}/fm_cats.json"))
order = sys.argv[2].split(",") if len(sys.argv) > 2 else [c["c_code"] for c in cats]
budget = int(sys.argv[1])
for l1 in order:
    a = next(c for c in cats if c["c_code"] == l1)
    for b in a.get("sub", []):
        cat = b["c_code"]
        if cat in st["done"]: continue
        if st["spent"] >= budget: save(); print("budget reached"); raise SystemExit
        # find last non-empty page; empty pages are free
        last, top = None, None
        for p in (50, 40, 30, 20, 15, 10, 6, 3, 1):
            l = page(cat, p)
            if l: last, top = p, l; break
        if last is None: st["done"].append(cat); save(); continue
        # refine upwards with (mostly free) empty probes
        step = {50: 0, 40: 5, 30: 5, 20: 5, 15: 3, 10: 3, 6: 2, 3: 2, 1: 1}[last]
        while step:
            l = page(cat, last + step)
            if l: last, top = last + step, l
            else: step //= 2
        cache = {last: top}
        def get(p):
            if p not in cache: cache[p] = page(cat, p); keep(cache[p], a["c_name"])
            return cache[p]
        keep(top, a["c_name"])
        g = lambda l, i: (l[i]["ranking_metrics"].get("period_gmv") or 0) if l else 0
        if g(top, -1) <= HI:
            # first page whose top row is <= HI (start of band)
            lo, hi = 1, last
            while lo < hi and st["spent"] < budget:
                mid = (lo + hi) // 2
                if g(get(mid), 0) <= HI: hi = mid
                else: lo = mid + 1
            start = max(1, lo - 1)
            # last page whose top row is >= LO (end of band)
            lo2, hi2 = start, last
            while lo2 < hi2 and st["spent"] < budget:
                mid = (lo2 + hi2 + 1) // 2
                if g(get(mid), 0) >= LO: lo2 = mid
                else: hi2 = mid - 1
            for p in range(start, lo2 + 1):
                if st["spent"] >= budget: break
                get(p)
        st["log"][cat] = {"name": b["c_name"], "last_page": last}
        st["done"].append(cat); save()
        print(f'{a["c_name"]} > {b["c_name"]}: last page {last}, rows {len(st["rows"])}, spent {st["spent"]}', flush=True)
print("finished", len(st["rows"]), st["spent"])
