"""Build the US TikTok Shop lead sheet (local shops, $10K-$30K, FastMoss Oct 2026 rankings)."""
import csv, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "raw_us_fastmoss_2026-10.tsv")), delimiter="\t"))

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

hf = PatternFill("solid", fgColor="1F2937")
def header(ws, cells):
    ws.append(cells)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = hf; c.alignment = Alignment(wrap_text=True, vertical="center")

wb = Workbook()
ws = wb.active; ws.title = "US Leads"
header(ws, ["Seller ID", "Store name", "Brand name", "Company name", "Ranked in (subcategory)", "Main category",
            "GMV Oct 2026 ($)", "Units sold", "GMV growth %", "Units growth %", "Affiliate creators",
            "Products with sales", "Active products", "Shop rating", "Shop type", "FastMoss link"])
for r in rows:
    ws.append([r["seller_id"], r["shop_name"], r["brand_name"], r["company_name"], r["ranked_in"], r["main_category"],
               num(r["gmv"]), num(r["units"]), num(r["gmv_growth"]), num(r["units_growth"]), num(r["creators"]),
               num(r["products_with_sales"]), num(r["active_products"]), num(r["rating"]),
               r["shop_type"].replace("_shop", "").replace("_", "-"),
               f"https://www.fastmoss.com/shop-marketing/detail/{r['seller_id']}"])
for c in ws["G"][1:]: c.number_format = "$#,##0"
for col in "HKLM":
    for c in ws[col][1:]: c.number_format = "#,##0"
for col in "IJ":
    for c in ws[col][1:]: c.number_format = "0.0"
for i, w in enumerate([21, 30, 24, 34, 24, 24, 14, 10, 10, 10, 11, 11, 11, 9, 9, 52], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
n = len(rows) + 1

cs = wb.create_sheet("Category Summary")
header(cs, ["Main category", "Shops", "With company name", "Avg GMV ($)"])
for i, cat in enumerate(sorted({r["main_category"] for r in rows}), start=2):
    cs.append([cat, f"=COUNTIF('US Leads'!F2:F{n},A{i})",
               f"=COUNTIFS('US Leads'!F2:F{n},A{i},'US Leads'!D2:D{n},\"?*\")",
               f"=AVERAGEIF('US Leads'!F2:F{n},A{i},'US Leads'!G2:G{n})"])
    cs[f"D{i}"].number_format = "$#,##0"
for i, w in enumerate([30, 10, 16, 14], 1): cs.column_dimensions[get_column_letter(i)].width = w

rm = wb.create_sheet("Read Me")
for line in [
    "US TikTok Shop leads: LOCAL shops (no cross-border) with $10K–$30K GMV in October 2026. Source: FastMoss only.",
    f"Shops: {len(rows)} so far. Built from FastMoss's subcategory rankings (local filter on), category by category; more batches as credits allow.",
    "GMV is the shop's sales within the subcategory it was ranked in ('Ranked in'), so a shop's total GMV can be higher.",
    "If a shop appears in several subcategories, the row keeps the one with the highest GMV.",
    "Company name comes straight from FastMoss; blank means FastMoss has none on record for that shop.",
]: rm.append([line])
rm.column_dimensions["A"].width = 120
wb.move_sheet("Read Me", offset=-2)
out = os.path.join(HERE, "US_TikTok_Shop_Leads_10K-30K.xlsx")
wb.save(out); print("saved", out, len(rows))
