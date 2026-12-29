"""Pull US local shops with >= $10K GMV (Nov 2026) from FastMoss L2 category rankings, top-down."""
import json, subprocess, os, sys, time
D = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, FASTMOSS_CLIENT_NAME="claude-code")
LO = 10000
SP = f"{D}/us_nov_state.json"
st = json.load(open(SP)) if os.path.exists(SP) else {"spent": 0, "done": [], "rows": {}, "log": {}}
def save(): json.dump(st, open(SP, "w"))
def page(cat, p):
    args = {"filter": {"date_type": "month", "date_value": "2026-11", "region": "US", "is_cross_border": False,
                       "category_id": int(cat)}, "orderby": [{"field": "usd_gmv", "order": "desc"}], "page": p, "pagesize": 10}
    for _ in range(5):
        out = subprocess.run(["fastmoss", "call", "--tool", "shop_rank_top_selling", "--args", json.dumps(args),
                              "--output", "data"], capture_output=True, text=True, env=ENV).stdout
        time.sleep(0.8)
        if "rate limit" in out.lower(): time.sleep(30); continue
        try: d = json.loads(out)
        except json.JSONDecodeError:
            if "recharge" in out.lower() or "insufficient" in out.lower(): save(); raise SystemExit("OUT OF CREDITS")
            print("ERR", out[:200], flush=True); time.sleep(5); continue
        l = d.get("list") or []
        if l: st["spent"] += 1
        return l
    return []
def keep(l, l1):
    n = 0
    for it in l:
        m, s = it["ranking_metrics"], it["shop"]
        g = m.get("period_gmv") or 0
        if g < LO or s.get("is_cross_border"): continue
        old = st["rows"].get(s["seller_id"])
        if old is None: n += 1
        elif old["gmv"] >= g: continue
        st["rows"][s["seller_id"]] = {"shop_name": s.get("shop_name"), "brand_name": s.get("brand_name"),
            "company_name": s.get("company_name") or "", "ranked_in": it["ranking_scope"].get("ranked_category_name"),
            "main_category": (s.get("main_category") or {}).get("category_name") or l1, "gmv": g,
            "units": m.get("period_units_sold"), "gmv_growth": m.get("gmv_growth_rate_percent"),
            "units_growth": m.get("units_sold_growth_rate_percent"), "creators": m.get("linked_creator_count"),
            "products_with_sales": m.get("products_with_sales_count"), "active_products": s.get("active_product_count_total"),
            "rating": s.get("shop_rating"), "shop_type": s.get("shop_type_code")}
    return n
cats = json.load(open(f"{D}/fastmoss_categories.json"))
budget = int(sys.argv[1])
order = sys.argv[2].split(",") if len(sys.argv) > 2 else [c["c_code"] for c in cats]
for l1 in order:
    a = next(c for c in cats if c["c_code"] == l1)
    for b in a.get("sub", []):
        cat = b["c_code"]
        if cat in st["done"]: continue
        new, p, capped = 0, 1, False
        while True:
            if st["spent"] >= budget: save(); print("budget reached", len(st["rows"]), st["spent"], flush=True); raise SystemExit
            l = page(cat, p)
            if not l: break
            new += keep(l, a["c_name"])
            if (l[-1]["ranking_metrics"].get("period_gmv") or 0) < LO: break
            if p == 50: capped = True; break
            p += 1
        st["log"][cat] = {"name": b["c_name"], "l1": a["c_name"], "pages": p, "new": new, "capped": capped}
        st["done"].append(cat); save()
        print(f'{a["c_name"]} > {b["c_name"]}: pages {p}, new {new}{" CAPPED@500" if capped else ""}, total {len(st["rows"])}, spent {st["spent"]}', flush=True)
print("finished", len(st["rows"]), st["spent"])
