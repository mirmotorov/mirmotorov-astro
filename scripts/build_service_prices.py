# scripts/build_service_prices.py — парсинг Work_price.xlsx без нормо-часов и с полной сеткой л.с. для лодочных моторов
import openpyxl
import json
import os

wb = openpyxl.load_workbook('./data-import/Work_price.xlsx', data_only=True)
sheet = wb.active

def format_price(val):
    if val is None or val == '' or str(val).strip() == '0':
        return 'По согласованию'
    try:
        num = int(float(val))
        return f"{num:,} ₽".replace(',', ' ')
    except:
        return str(val)

service_data = {
    "quads": {
        "title": "Квадроциклы",
        "groups": [
            {
                "subtitle": "Основные работы по квадроциклам",
                "items": []
            }
        ]
    },
    "snowmobiles": {
        "title": "Снегоходы",
        "groups": [
            {
                "subtitle": "Снегоходы 4Т (YAMAHA / STELS)",
                "items": []
            },
            {
                "subtitle": "Снегоходы 2Т (YAMAHA / STELS)",
                "items": []
            },
            {
                "subtitle": "Снегоходы AODES / BRP",
                "items": []
            }
        ]
    },
    "boatMotors": {
        "title": "Лодочные моторы",
        "categories": []
    }
}

# 1. Квадроциклы (строки 2 - 35)
for r in range(2, 36):
    name = sheet.cell(r, 1).value
    price_val = sheet.cell(r, 3).value
    if name:
        service_data["quads"]["groups"][0]["items"].append({
            "name": str(name).strip(),
            "price": format_price(price_val)
        })

# 2. Снегоходы
# 4Т (строки 37 - 53)
for r in range(37, 54):
    name = sheet.cell(r, 1).value
    price_val = sheet.cell(r, 3).value
    if name:
        service_data["snowmobiles"]["groups"][0]["items"].append({
            "name": str(name).strip(),
            "price": format_price(price_val)
        })

# 2Т (строки 55 - 71)
for r in range(55, 72):
    name = sheet.cell(r, 1).value
    price_val = sheet.cell(r, 3).value
    if name:
        service_data["snowmobiles"]["groups"][1]["items"].append({
            "name": str(name).strip(),
            "price": format_price(price_val)
        })

# AODES/BRP (строки 73 - 89)
for r in range(73, 90):
    name = sheet.cell(r, 1).value
    price_val = sheet.cell(r, 3).value
    if name:
        service_data["snowmobiles"]["groups"][2]["items"].append({
            "name": str(name).strip(),
            "price": format_price(price_val)
        })

# 3. Лодочные моторы
# 2Т (строки 96 - 104)
# Колонки цен: 3 (0-9 л.с.), 5 (9-20 л.с.), 7 (20-30 л.с.), 9 (40 л.с. 2ц), 11 (40-90 л.с. 3ц), 13 (100-130 л.с.)
cat_2t = {
    "subtitle": "Лодочные моторы 2Т",
    "powers": [
        "от 0 до 9 л.с.",
        "от 9 до 20 л.с.",
        "от 20 до 30 л.с.",
        "40 л.с. (2 цил.)",
        "от 40 до 90 л.с. (3 цил.)",
        "от 100 до 130 л.с."
    ],
    "rows": []
}

price_cols_2t = [3, 5, 7, 9, 11, 13]
for r in range(96, 105):
    name = sheet.cell(r, 1).value
    if name:
        prices = [format_price(sheet.cell(r, c).value) for c in price_cols_2t]
        cat_2t["rows"].append({
            "name": str(name).strip(),
            "prices": prices
        })

service_data["boatMotors"]["categories"].append(cat_2t)

# 4Т (строки 107 - 115)
# Колонки цен: 3 (0-9 л.с.), 5 (9-20 л.с.), 7 (40-60 л.с.), 9 (80-130 л.с.), 11 (150-250 л.с.), 13 (от 250 л.с.)
cat_4t = {
    "subtitle": "Лодочные моторы 4Т",
    "powers": [
        "от 0 до 9 л.с.",
        "от 9 до 20 л.с.",
        "от 40 до 60 л.с.",
        "от 80 до 130 л.с.",
        "от 150 до 250 л.с.",
        "от 250 л.с."
    ],
    "rows": []
}

price_cols_4t = [3, 5, 7, 9, 11, 13]
for r in range(107, 116):
    name = sheet.cell(r, 1).value
    if name:
        prices = [format_price(sheet.cell(r, c).value) for c in price_cols_4t]
        cat_4t["rows"].append({
            "name": str(name).strip(),
            "prices": prices
        })

service_data["boatMotors"]["categories"].append(cat_4t)

out_file = './src/data/service_prices.json'
with open(out_file, 'w', encoding='utf-8') as f:
    json.dump(service_data, f, ensure_ascii=False, indent=2)

print('Successfully generated service_prices.json!')
