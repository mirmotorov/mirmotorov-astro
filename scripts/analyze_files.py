import os
import xlrd

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
ost_path = os.path.join(BASE_DIR, "ostatki.xls")
price_path = os.path.join(BASE_DIR, "price.xls")

print("=== INSPECTING OSTATKI.XLS ===")
wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
sheet_ost = wb_ost.sheet_by_index(0)
print(f"Sheet: {sheet_ost.name}, Rows: {sheet_ost.nrows}, Cols: {sheet_ost.ncols}")
for r in range(min(15, sheet_ost.nrows)):
    row_vals = [sheet_ost.cell_value(r, c) for c in range(sheet_ost.ncols)]
    print(f"Row {r}: {row_vals}")

print("\n=== INSPECTING PRICE.XLS ===")
wb_price = xlrd.open_workbook(price_path, formatting_info=True)
sheet_price = wb_price.sheet_by_index(0)
print(f"Sheet: {sheet_price.name}, Rows: {sheet_price.nrows}, Cols: {sheet_price.ncols}")
for r in range(min(15, sheet_price.nrows)):
    row_vals = [sheet_price.cell_value(r, c) for c in range(sheet_price.ncols)]
    print(f"Row {r}: {row_vals}")
