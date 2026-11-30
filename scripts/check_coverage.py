import os
import xlrd
from collections import Counter

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
ost_path = os.path.join(BASE_DIR, "ostatki.xls")
price_path = os.path.join(BASE_DIR, "price.xls")

wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
s_ost = wb_ost.sheet_by_index(0)

wb_price = xlrd.open_workbook(price_path)
s_price = wb_price.sheet_by_index(0)

price_codes = set()
for r in range(9, s_price.nrows):
    c = str(s_price.cell_value(r, 1)).strip()
    if c:
        price_codes.add(c)

category_stack = {}
cat_stats = Counter()
cat_total = Counter()

for r in range(6, s_ost.nrows):
    name = str(s_ost.cell_value(r, 0)).strip()
    unit = str(s_ost.cell_value(r, 1)).strip()
    code = str(s_ost.cell_value(r, 3)).strip()

    if not name or name == "Итого":
        continue

    xf_index = s_ost.cell_xf_index(r, 0)
    xf = wb_ost.xf_list[xf_index]
    indent = xf.alignment.indent_level
    level = indent // 2

    if not unit:
        category_stack[level] = name
        category_stack = {k: v for k, v in category_stack.items() if k <= level}
        continue

    cat_parts = [category_stack[k] for k in sorted(category_stack.keys()) if k < level]
    clean_parts = [p for p in cat_parts if p not in ("Новая", "_яЗапчасти НОВЫЕ", "_яМасла НОВЫЕ")]
    cat_str = " / ".join(clean_parts) if clean_parts else "Общее"

    cat_total[cat_str] += 1
    if code in price_codes:
        cat_stats[cat_str] += 1

with open(r"c:\Users\user\Desktop\PROJEC SITE ASTRO\mirmotorov-astro\scripts\price_coverage.txt", "w", encoding="utf-8") as f:
    f.write(f"{'Категория':<50} | {'В прайсе':<8} | {'Всего в ост':<11} | {'Процент покрытия':<8}\n")
    f.write("-" * 90 + "\n")
    for cat, tot in sorted(cat_total.items(), key=lambda x: -x[1]):
        with_price = cat_stats[cat]
        pct = (with_price / tot * 100) if tot else 0
        f.write(f"{cat:<50} | {with_price:<8} | {tot:<11} | {pct:6.1f}%\n")

print("Price coverage report generated!")
