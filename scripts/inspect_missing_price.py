import os
import xlrd
from collections import Counter

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
ost_path = os.path.join(BASE_DIR, "ostatki.xls")
price_path = os.path.join(BASE_DIR, "price.xls")

wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
s_ost = wb_ost.sheet_by_index(0)

wb_price = xlrd.open_workbook(price_path, formatting_info=True)
s_price = wb_price.sheet_by_index(0)

price_codes = set()
for r in range(9, s_price.nrows):
    c = str(s_price.cell_value(r, 1)).strip()
    if c:
        price_codes.add(c)

missing_cats = []
missing_items = []

for r in range(6, s_ost.nrows):
    name = str(s_ost.cell_value(r, 0)).strip()
    unit = str(s_ost.cell_value(r, 1)).strip()
    article = str(s_ost.cell_value(r, 2)).strip()
    code = str(s_ost.cell_value(r, 3)).strip()
    qty_val = s_ost.cell_value(r, 5)
    sum_val = s_ost.cell_value(r, 6)

    if not unit or not name or name == "Итого":
        continue

    if code and code not in price_codes:
        # What is the average price or sum in ostatki?
        # sum_val / qty_val ?
        cost_price = (sum_val / qty_val) if qty_val and isinstance(qty_val, (int, float)) and qty_val > 0 and isinstance(sum_val, (int, float)) else 0
        missing_items.append((code, article, name, qty_val, sum_val, cost_price))

print(f"Total missing in price: {len(missing_items)}")
with open(r"c:\Users\user\Desktop\PROJEC SITE ASTRO\mirmotorov-astro\scripts\missing_in_price.txt", "w", encoding="utf-8") as f:
    f.write(f"Всего товаров в ostatki.xls, которых нет в price.xls: {len(missing_items)}\n")
    f.write(f"Примеры первых 30 товаров:\n")
    for c, a, n, q, s, cp in missing_items[:30]:
        f.write(f"Код: {c:12s} | Арт: {a:20s} | Ост: {q:4} | Себестоимость/учетная: {cp:8.2f} руб. | {n}\n")

print("Report written!")
