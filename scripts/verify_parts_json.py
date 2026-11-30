import json
from collections import Counter

with open(r"c:\Users\user\Desktop\PROJEC SITE ASTRO\mirmotorov-astro\src\data\catalog\parts_and_accessories.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total: {len(items)}")
sections = Counter(x["section"] for x in items)
brands = Counter(x["brand"] for x in items)
with_price = Counter(x["has_price"] for x in items)

print("Sections:", dict(sections))
print("Top Brands:", brands.most_common(15))
print("Has price:", dict(with_price))
