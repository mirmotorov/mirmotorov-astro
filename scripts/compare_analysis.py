import os
import xlrd

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
ost_path = os.path.join(BASE_DIR, "ostatki.xls")
price_path = os.path.join(BASE_DIR, "price.xls")
out_log = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\mirmotorov-astro\scripts\analysis_report.txt"

wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
s_ost = wb_ost.sheet_by_index(0)

wb_price = xlrd.open_workbook(price_path, formatting_info=True)
s_price = wb_price.sheet_by_index(0)

# Parse price.xls
# Headers at row 8: Col 0: Name, Col 1: Code, Col 2: Article, Col 3: Unit, Col 4: Qty, Col 5: Price
price_by_code = {}
price_groups = []
curr_group = "Без группы"

for r in range(9, s_price.nrows):
    name = str(s_price.cell_value(r, 0)).strip()
    code = str(s_price.cell_value(r, 1)).strip()
    article = str(s_price.cell_value(r, 2)).strip()
    unit = str(s_price.cell_value(r, 3)).strip()
    qty_val = s_price.cell_value(r, 4)
    price_val = s_price.cell_value(r, 5)

    if not name:
        continue

    # In 1C price lists, a group row typically has no code or no unit or no price
    if not code and not unit and not price_val:
        curr_group = name
        price_groups.append(name)
        continue

    if code:
        price_by_code[code] = {
            "name": name,
            "article": article,
            "unit": unit,
            "qty": qty_val,
            "price": price_val,
            "group": curr_group,
            "row": r
        }

# Parse ostatki.xls
# Headers at row 5: Col 0: Name, Col 1: Unit, Col 2: Article, Col 3: Code, Col 4: Desc, Col 5: Qty, Col 6: Sum
ost_by_code = {}
ost_items = []
category_stack = []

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

    # Determine indentation or whether it's a category
    # In 1C: a category row has no 'unit' (empty unit)
    xf_index = s_ost.cell_xf_index(r, 0)
    xf = wb_ost.xf_list[xf_index]
    indent = xf.alignment.indent_level

    if not unit:
        # It's a category/folder
        # Manage category stack based on indent
        # Or level
        while len(category_stack) > indent:
            category_stack.pop()
        category_stack.append(name)
        cat_path = " / ".join(category_stack)
        continue

    cat_path = " / ".join(category_stack) if category_stack else "Без категории"
    item = {
        "name": name,
        "unit": unit,
        "article": article,
        "code": code,
        "desc": desc,
        "qty": qty_val,
        "sum": sum_val,
        "cat_path": cat_path,
        "row": r
    }
    ost_items.append(item)
    if code:
        ost_by_code[code] = item

# Compare
ost_codes = set(ost_by_code.keys())
price_codes = set(price_by_code.keys())

both = ost_codes & price_codes
in_ost_not_price = ost_codes - price_codes
in_price_not_ost = price_codes - ost_codes

with open(out_log, "w", encoding="utf-8") as f:
    f.write(f"=== СТАТИСТИКА ФАЙЛОВ ===\n")
    f.write(f"Строк в ostatki.xls: {s_ost.nrows}, Реальных товаров: {len(ost_items)}\n")
    f.write(f"Строк в price.xls: {s_price.nrows}, Реальных товаров: {len(price_by_code)}\n")
    f.write(f"Совпадают по Коду 1С в обоих файлах: {len(both)}\n")
    f.write(f"Есть в остатках, но НЕТ в прайсе: {len(in_ost_not_price)}\n")
    f.write(f"Есть в прайсе, но НЕТ в остатках: {len(in_price_not_ost)}\n\n")

    f.write(f"=== КАТЕГОРИИ В OSTATKI.XLS (с количеством товаров) ===\n")
    from collections import Counter
    cat_counts = Counter(item["cat_path"] for item in ost_items)
    for cat, cnt in sorted(cat_counts.items(), key=lambda x: -x[1]):
        f.write(f"{cnt:4d} шт. | {cat}\n")

    f.write(f"\n=== ПРИМЕРЫ ТОВАРОВ ИЗ ОСТАТКОВ, КОТОРЫХ НЕТ В ПРАЙСЕ (первые 10) ===\n")
    for c in list(in_ost_not_price)[:10]:
        it = ost_by_code[c]
        f.write(f"Код: {c} | Арт: {it['article']} | Ост: {it['qty']} | {it['name']}\n")

    f.write(f"\n=== ПРИМЕРЫ УСПЕШНОГО СОЕДИНЕНИЯ (первые 10) ===\n")
    for c in list(both)[:10]:
        oit = ost_by_code[c]
        pit = price_by_code[c]
        f.write(f"Код: {c} | Арт: {oit['article']} | Ост: {oit['qty']} | Цена: {pit['price']} руб. | {oit['name']}\n")

print("Analysis report written successfully!")
