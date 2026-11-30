import os
import xlrd

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
ost_path = os.path.join(BASE_DIR, "ostatki.xls")
wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
s_ost = wb_ost.sheet_by_index(0)

# Check all rows where unit is empty (category rows)
with open(r"c:\Users\user\Desktop\PROJEC SITE ASTRO\mirmotorov-astro\scripts\categories_tree.txt", "w", encoding="utf-8") as f:
    for r in range(6, s_ost.nrows):
        name = str(s_ost.cell_value(r, 0)).strip()
        unit = str(s_ost.cell_value(r, 1)).strip()
        xf_index = s_ost.cell_xf_index(r, 0)
        xf = wb_ost.xf_list[xf_index]
        indent = xf.alignment.indent_level
        # Also check font boldness
        font = wb_ost.font_list[xf.font_index]
        is_bold = font.bold
        if not unit and name and name != "Итого":
            f.write(f"Row {r:4d} | indent={indent} | bold={is_bold} | {name}\n")

print("Categories tree dumped!")
