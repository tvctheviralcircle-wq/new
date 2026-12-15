"""Fill US Nov L2 subcategories that hit the 500-shop cap, using their L3 children (only the $10K..threshold band)."""
import json, sys, importlib.util, os
D = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["x", "0"]
spec = importlib.util.spec_from_file_location("pull", f"{D}/pull_us_nov.py")
src = open(f"{D}/pull_us_nov.py").read().split("cats = json.load")[0]   # reuse page()/keep()/state only
g = {"__file__": f"{D}/pull_us_nov.py"}; exec(src, g)
st, page, keep, save, LO = g["st"], g["page"], g["keep"], g["save"], g["LO"]
BUDGET = int(os.environ.get("BUDGET", "110")); start = st["spent"]
cats = json.load(open(f"{D}/fastmoss_categories.json"))
caps = [k for k, v in st["log"].items() if v["capped"]]
gm = lambda l, i: (l[i]["ranking_metrics"].get("period_gmv") or 0) if l else 0
st.setdefault("l3_done", [])
for a in cats:
    for b in a.get("sub", []):
        if b["c_code"] not in caps: continue
        T = min(x["gmv"] for x in st["rows"].values() if x["ranked_in"] == b["c_name"])
        for c in b.get("sub", []):
            cat = c["c_code"]
            if cat in st["l3_done"]: continue
            if st["spent"] - start >= BUDGET: save(); print("budget reached"); raise SystemExit
            cache = {}
            def get(p):
                if p not in cache: cache[p] = page(cat, p)
                return cache[p]
            last = None
            for p in (50, 40, 30, 20, 15, 10, 6, 3, 1):
                if get(p): last = p; break
            if last is None: st["l3_done"].append(cat); save(); print(c["c_name"], "empty"); continue
            step = {50: 0, 40: 5, 30: 5, 20: 5, 15: 3, 10: 3, 6: 2, 3: 2, 1: 1}[last]
            while step:
                if get(last + step): last += step
                else: step //= 2
            # first page whose last row is <= T (earlier pages are all above T = already captured)
            lo, hi = 1, last
            while lo < hi:
                mid = (lo + hi) // 2
                if gm(get(mid), -1) <= T: hi = mid
                else: lo = mid + 1
            new, p = 0, lo
            while p <= last and st["spent"] - start < BUDGET:
                l = get(p); new += keep(l, a["c_name"])
                if gm(l, -1) < LO: break
                p += 1
            st["l3_done"].append(cat); save()
            print(f'{b["c_name"]} > {c["c_name"]}: last page {last}, band from p{lo}, new {new}, total {len(st["rows"])}, used {st["spent"]-start}', flush=True)
print("finished", len(st["rows"]), st["spent"] - start)
