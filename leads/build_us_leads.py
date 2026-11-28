"""Build the US TikTok Shop lead sheet from Kalodata (list) + FastMoss (local flag, company)."""
import csv, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "raw_us_kalodata_last30d.tsv")), delimiter="\t"))

# Optional enrichment files (filled in later runs).
def load(name, key="shop_id"):
    p = os.path.join(HERE, name)
    return {r[key]: r for r in csv.DictReader(open(p), delimiter="\t")} if os.path.exists(p) else {}
fm = load("us_fastmoss_match.tsv")        # shop_id, shop_type(local|cross_border), company_name
top = load("us_top_products.tsv")         # shop_id, top1, top2, top3, main_category
det = load("us_shop_details.tsv")         # shop_id, videos, creators, lives, products

head = ["Shop ID", "Store name", "Brand / Retailer", "Local or cross-border", "Company name",
        "Revenue 30d ($)", "Units 30d", "Revenue growth %", "Avg price ($)", "Products on sale",
        "Creator-driven revenue ($)", "Own-account revenue ($)", "Shop-tab revenue ($)", "Creator share %",
        "Top product 1", "Type 1", "Top product 2", "Type 2", "Top product 3", "Type 3",
        "Top 3 product types", "Main category",
        "Videos (all-time)", "Creators (all-time)", "LIVEs (all-time)", "Shop rating", "Shop created", "Local/company source"]

wb = Workbook()
ws = wb.active; ws.title = "US Leads"
ws.append(head)
hf = PatternFill("solid", fgColor="1F2937")
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = hf; c.alignment = Alignment(wrap_text=True, vertical="center")

def types(t):
    seen = [x for x in (t.get("top1_type"), t.get("top2_type"), t.get("top3_type")) if x]
    return ", ".join(dict.fromkeys(seen))

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

for i, r in enumerate(rows, start=2):
    sid = r["shop_id"]; f = fm.get(sid, {}); t = top.get(sid, {}); d = det.get(sid, {})
    ws.append([sid, r["shop_name"], r["shop_type"].title(),
               f.get("shop_type", "pending").replace("_", "-"), f.get("company_name", ""),
               num(r["revenue"]), num(r["sales_volumn"]), num(r["revenue_growth_rate"]), num(r["unit_price"]),
               num(r["on_sell_product_count"]), num(r["affiliate_revenue"]), num(r["self_promotion_revenue"]),
               num(r["shopping_mall_revenue"]), f"=IFERROR(K{i}/F{i},\"\")",
               t.get("top1", ""), t.get("top1_type", ""), t.get("top2", ""), t.get("top2_type", ""),
               t.get("top3", ""), t.get("top3_type", ""), types(t), t.get("main_category", ""),
               num(d.get("videos")), num(d.get("creators")), num(d.get("lives")), num(d.get("rating")),
               d.get("shop_created", ""), f.get("source", "")])

money = "$#,##0"
for col in "FIKLM":
    for c in ws[col][1:]: c.number_format = money
for col in ("G", "J", "W", "X", "Y"):
    for c in ws[col][1:]: c.number_format = "#,##0"
for c in ws["H"][1:]: c.number_format = "0.0"
for c in ws["N"][1:]: c.number_format = "0%"
widths = [21, 30, 12, 14, 28, 13, 10, 10, 10, 10, 14, 14, 13, 10, 40, 20, 40, 20, 40, 20, 45, 22, 11, 11, 10, 9, 12, 20]
for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions

pt = wb.create_sheet("Product Types")
pt.append(["Store name", "Shop ID", "Revenue 30d ($)", "Top 3 product types", "Top product (title)"])
for c in pt[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = hf
for r in rows:
    t = top.get(r["shop_id"], {})
    pt.append([r["shop_name"], r["shop_id"], num(r["revenue"]), types(t), t.get("top1", "")])
for c in pt["C"][1:]: c.number_format = money
for i, w in enumerate([30, 21, 13, 55, 60], 1): pt.column_dimensions[get_column_letter(i)].width = w
pt.freeze_panes = "B2"; pt.auto_filter.ref = pt.dimensions

rm = wb.create_sheet("Read Me")
for line in [
    "US TikTok Shop leads: shops doing $10K–$30K revenue in the last 30 days (Kalodata, pulled 28 Nov 2026).",
    f"Shops in this batch: {len(rows)} (the band holds roughly 10,500–11,000 US shops; this batch is the top of the band).",
    "Kalodata: store name, revenue, units, growth, price, products, revenue split, top products, videos/creators/LIVEs.",
    "Top products: the shop's 3 best sellers by revenue in the last 30 days (Kalodata); 'Type' = the product's most specific TikTok category.",
    "FastMoss (100 free trial credits): local vs cross-border for 68 shops; company name only for shops matched in FastMoss's October ranking. 'pending' = not checked yet.",
    "Caution: FastMoss's shop-profile flag marked every shop it checked as local, and disagreed with FastMoss search on one shop, so treat profile-sourced 'local' as likely, not certain.",
    "Videos / creators / LIVEs / rating / created date: FastMoss shop profile (all-time), for the 57 shops looked up.",
    "Creator-driven revenue = sales through affiliate creators; own-account = the shop's own videos/LIVEs; shop tab = product card/mall.",
]: rm.append([line])
rm.column_dimensions["A"].width = 120
wb.move_sheet("Read Me", offset=-1)
out = os.path.join(HERE, "US_TikTok_Shop_Leads_10K-30K.xlsx")
wb.save(out); print("saved", out, len(rows))
