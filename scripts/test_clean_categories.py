import os
import xlrd
from collections import Counter

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
ost_path = os.path.join(BASE_DIR, "ostatki.xls")
wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
s_ost = wb_ost.sheet_by_index(0)

category_stack = {}
items = []

for r in range(6, s_ost.nrows):
    name = str(s_ost.cell_value(r, 0)).strip()
    unit = str(s_ost.cell_value(r, 1)).strip()
    article = str(s_ost.cell_value(r, 2)).strip()
    code = str(s_ost.cell_value(r, 3)).strip()
    desc = str(s_ost.cell_value(r, 4)).strip()
    qty_val = s_ost.cell_value(r, 5)
    sum_val = s_ost.cell_value(r, 6)

    if not name or name == "Итого":
        continue

    xf_index = s_ost.cell_xf_index(r, 0)
    xf = wb_ost.xf_list[xf_index]
    indent = xf.alignment.indent_level
    level = indent // 2

    if not unit:
        # Category folder
        category_stack[level] = name
        # Remove any deeper levels
        category_stack = {k: v for k, v in category_stack.items() if k <= level}
        continue

    # Product
    # Build path from levels < level
    cat_parts = [category_stack[k] for k in sorted(category_stack.keys()) if k < level]
    # Filter out technical groups like "Новая"
    clean_parts = [p for p in cat_parts if p not in ("Новая", "_яЗапчасти НОВЫЕ", "_яМасла НОВЫЕ")]
    cat_str = " / ".join(clean_parts) if clean_parts else "Общее"

    items.append({
        "name": name,
        "code": code,
        "article": article,
        "unit": unit,
        "qty": qty_val,
        "sum": sum_val,
        "cat_str": cat_str,
        "row": r
    })

print(f"Total products parsed: {len(items)}")
counts = Counter(it["cat_str"] for it in items)
with open(r"c:\Users\user\Desktop\PROJEC SITE ASTRO\mirmotorov-astro\scripts\clean_categories_summary.txt", "w", encoding="utf-8") as f:
    for cat, cnt in sorted(counts.items(), key=lambda x: -x[1]):
        f.write(f"{cnt:4d} шт. | {cat}\n")

print("Clean categories summary written!")
