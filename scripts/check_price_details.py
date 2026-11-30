import os
import xlrd

BASE_DIR = r"c:\Users\user\Desktop\PROJEC SITE ASTRO\ostatki"
price_path = os.path.join(BASE_DIR, "price.xls")
wb = xlrd.open_workbook(price_path)
s = wb.sheet_by_index(0)

prices = []
for r in range(9, s.nrows):
    c = str(s.cell_value(r, 1)).strip()
    p = s.cell_value(r, 5)
    q = s.cell_value(r, 4)
    if c:
        prices.append((c, p, q))

print(f"Total rows with code in price.xls: {len(prices)}")
zero_price = [x for x in prices if not x[1] or x[1] == 0]
print(f"Zero price: {len(zero_price)}")
zero_qty = [x for x in prices if not x[2] or x[2] == 0]
print(f"Zero qty in price.xls: {len(zero_qty)}")
print(f"Sample with price: {prices[:5]}")
