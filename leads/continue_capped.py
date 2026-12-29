"""Continue US Nov L2 rankings that stopped at page 50 (the ranking goes deeper than its reported total of 500)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
src = open(f"{D}/pull_us_nov.py").read().split("cats = json.load")[0]
g = {"__file__": f"{D}/pull_us_nov.py"}; exec(src, g)
st, page, keep, save, LO = g["st"], g["page"], g["keep"], g["save"], g["LO"]
BUDGET = int(os.environ.get("BUDGET", "105")); start = st["spent"]
for cat, v in st["log"].items():
    if not v["capped"]: continue
    p, new = v["pages"] + 1, 0
    while st["spent"] - start < BUDGET:
        l = page(cat, p)
        if not l: break
        new += keep(l, v["l1"])
        if (l[-1]["ranking_metrics"].get("period_gmv") or 0) < LO: break
        p += 1
    done = st["spent"] - start < BUDGET
    v.update(pages=p, capped=not done, new=v["new"] + new); save()
    print(f'{v["name"]}: now page {p}, new {new}, total {len(st["rows"])}, used {st["spent"]-start}{"" if done else " (budget hit)"}', flush=True)
    if not done: break
