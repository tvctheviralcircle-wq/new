"""Build the US TikTok Shop lead sheet (local shops, $10K+ GMV, FastMoss Nov 2026 subcategory rankings)."""
import csv, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "raw_us_fastmoss_2026-11.tsv")), delimiter="\t"))
MIN_CREATORS = 50

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

# --- Lead type tag: a quick name-based guess, no extra FastMoss credits -------------------------
RETAILERS = {"ulta", "sephora", "walmart", "target", "amazon", "cvs", "walgreens", "macy", "nordstrom", "kohl",
             "costco", "fragrancenet", "beautyhouse", "bloomingdale", "dillard", "sally beauty", "gnc", "vitacost"}
RESELLER_WORDS = re.compile(r"\b(wholesale|wholesaler|outlet|deals?|discount|liquidation|closeout|mart|mall|"
                            r"emporium|warehouse|bargain|resale|reseller|distribut\w*|supply|supplies|trading|"
                            r"variety|plaza|depot|direct|general store|marketplace)\b", re.I)
CORP = re.compile(r"\b(inc|llc|l\.l\.c|corp|corporation|co|company|ltd|limited|lp|llp|pllc|group|holdings|"
                  r"brands?|labs?|international|enterprises?|industries|usa|us|america)\b\.?", re.I)

STRONG_RESELLER = re.compile(r"\b(wholesale|wholesaler|outlet|liquidation|closeout|discount|resale|reseller)\b", re.I)
BIZ = re.compile(r"\b(beauty|cosmetics?|skin|hair|natural|naturals|laborator\w*|nutrition|health|wellness|foods?|"
                 r"apparel|fashion|studio|design|home|decor|essentials|organics?|care|scents?|fragrances?)\b", re.I)
def words(s): return set(re.findall(r"[a-z0-9]{3,}", (s or "").lower()))

def lead_type(r):
    shop, brand, comp = r["shop_name"] or "", r["brand_name"] or "", r["company_name"] or ""
    low = f"{shop} {brand}".lower()
    if any(re.search(rf"\b{re.escape(x)}", low) for x in RETAILERS): return "Retailer"
    if RESELLER_WORDS.search(shop) or STRONG_RESELLER.search(comp): return "Likely reseller"
    if (comp and not CORP.search(comp) and len(comp.split()) in (2, 3) and comp.replace(" ", "").isalpha()
            and not (words(comp) & words(f"{shop} {brand}")) and not BIZ.search(comp)):
        return "Likely reseller"  # company is a person's name, e.g. "Quan Nguyen"
    if brand: return "Brand"
    if comp and (words(shop) & words(comp)): return "Brand"
    if re.search(r"\b(official|us store|usa store)\b", shop, re.I): return "Brand"
    return "Unsure"

for r in rows: r["lead_type"] = lead_type(r)
rows.sort(key=lambda r: -(num(r["gmv"]) or 0))
leads = [r for r in rows if (num(r["creators"]) or 0) >= MIN_CREATORS]
small = [r for r in rows if (num(r["creators"]) or 0) < MIN_CREATORS]

hf = PatternFill("solid", fgColor="1F2937")
def header(ws, cells):
    ws.append(cells)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = hf; c.alignment = Alignment(wrap_text=True, vertical="center")

COLS = ["Store name", "Brand name", "Company name", "Lead type (guess)", "Main category", "Ranked in (subcategory)",
        "GMV Nov 2026 ($)", "Units sold", "GMV growth %", "Units growth %", "Linked creators",
        "Products with sales", "Active products", "Shop rating", "Seller ID", "FastMoss link"]
WIDTHS = [30, 24, 34, 16, 24, 26, 15, 11, 10, 10, 11, 11, 11, 9, 21, 52]

def lead_sheet(wb, title, data, first=False):
    ws = wb.active if first else wb.create_sheet(title)
    ws.title = title
    header(ws, COLS)
    for r in data:
        ws.append([r["shop_name"], r["brand_name"], r["company_name"], r["lead_type"], r["main_category"], r["ranked_in"],
                   num(r["gmv"]), num(r["units"]), num(r["gmv_growth"]), num(r["units_growth"]), num(r["creators"]),
                   num(r["products_with_sales"]), num(r["active_products"]), num(r["rating"]), r["seller_id"],
                   f"https://www.fastmoss.com/shop-marketing/detail/{r['seller_id']}"])
    for c in ws["G"][1:]: c.number_format = "$#,##0"
    for col in "HKLM":
        for c in ws[col][1:]: c.number_format = "#,##0"
    for col in "IJ":
        for c in ws[col][1:]: c.number_format = "0.0"
    for i, w in enumerate(WIDTHS, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
    return ws

wb = Workbook()
lead_sheet(wb, "US Leads (50+ creators)", leads, first=True)
n = len(leads) + 1
L = "'US Leads (50+ creators)'"

cs = wb.create_sheet("Category Summary")
header(cs, ["Main category", "Shops", "With company name", "Brand", "Likely reseller", "Retailer", "Unsure", "Avg GMV ($)"])
for i, cat in enumerate(sorted({r["main_category"] for r in leads}), start=2):
    cs.append([cat, f"=COUNTIF({L}!E2:E{n},A{i})",
               f"=COUNTIFS({L}!E2:E{n},A{i},{L}!C2:C{n},\"?*\")"] +
              [f"=COUNTIFS({L}!E2:E{n},A{i},{L}!D2:D{n},\"{t}\")" for t in ("Brand", "Likely reseller", "Retailer", "Unsure")] +
              [f"=AVERAGEIF({L}!E2:E{n},A{i},{L}!G2:G{n})"])
    cs[f"H{i}"].number_format = "$#,##0"
last = cs.max_row
cs.append(["Total"] + [f"=SUM({c}2:{c}{last})" for c in "BCDEFG"] + [f"=AVERAGE({L}!G2:G{n})"])
cs[f"H{last + 1}"].number_format = "$#,##0"
for c in cs[last + 1]: c.font = Font(bold=True)
for i, w in enumerate([30, 9, 16, 9, 14, 9, 9, 14], 1): cs.column_dimensions[get_column_letter(i)].width = w

lead_sheet(wb, "Under 50 creators", small)

rm = wb.create_sheet("Read Me")
for line in [
    "US TikTok Shop leads: LOCAL shops only (no cross-border) with $10K+ GMV in November 2026. Source: FastMoss only.",
    f"Main tab: {len(leads)} shops with {MIN_CREATORS}+ linked creators. 'Under 50 creators' tab: {len(small)} more shops at $10K+ with fewer creators.",
    "Covers all 192 FastMoss subcategories (27 main categories). Pulled with about 1,780 FastMoss credits.",
    "4 subcategories hit FastMoss's 500-shop cap (Food Supplements, Women's Tops, Men's Tops, Trading Cards), so some $10K+ shops there are missing.",
    "GMV is the shop's November sales within the subcategory it was ranked in ('Ranked in'); total shop GMV can be higher.",
    "If a shop appears in several subcategories, the row keeps the one with the highest GMV.",
    "Linked creators = all creators the shop has ever worked with (FastMoss figure), not just November.",
    "Company name comes straight from FastMoss; blank means FastMoss has none on record.",
    "November includes Black Friday / Cyber Monday, so some shops' sales are higher than a normal month.",
    "Lead type (guess) is based on names only: Retailer = big chains (Ulta, Sephora...), Likely reseller = wholesale/outlet",
    "  words or a person's name as company, Brand = brand name on record or shop name matches company. Check before excluding.",
]: rm.append([line])
rm.column_dimensions["A"].width = 125
wb.move_sheet("Read Me", offset=-3)
wb.active = 1
out = os.path.join(HERE, "US_TikTok_Shop_Leads_Nov2026.xlsx")
wb.save(out); print("saved", out, len(leads), len(small))
