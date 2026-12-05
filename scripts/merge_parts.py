# scripts/merge_parts.py
# Скрипт объединения остатков (ostatki.xls), цен (price.xls) и каталога парсера (Парсинг_Запчасти_Остатки.xlsx)
import os
import re
import sys
import json
import time
import xlrd
from datetime import datetime

TRANSLIT_MAP = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
    'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
    'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
    'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
}

def slugify_part_text(text: str, max_len: int = 70) -> str:
    if not text:
        return ""
    s = "".join(TRANSLIT_MAP.get(ch, ch) for ch in str(text).strip().lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > max_len:
        cut = s[:max_len]
        dash = cut.rfind("-")
        if dash > 15:
            cut = cut[:dash]
        s = cut.strip("-")
    return s

def make_part_slug(article: str, title: str, code: str, seen_slugs: set) -> str:
    base = slugify_part_text(article, max_len=80) if article else ""
    if not base:
        base = slugify_part_text(title, max_len=70)
    if not base:
        base = slugify_part_text(code, max_len=60) or "item"

    slug = base
    if slug in seen_slugs:
        suffix = 2
        while f"{base}-{suffix}" in seen_slugs:
            suffix += 1
        slug = f"{base}-{suffix}"
    seen_slugs.add(slug)
    return slug

# Безопасная кодировка для консоли Windows
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def normalize_text(text: str) -> str:
    if not text:
        return ""
    return " ".join(str(text).strip().split())

def clean_model_description(val: str) -> str:
    """
    Очистка описания применяемости к моделям:
    - Если пусто — ничего не пишем
    - Если фраза об отсутствии на megazip/поиске или сетевой ошибке — не пишем
    """
    if not val:
        return ""
    text = str(val).strip()
    t_low = text.lower()
    if "не найден" in t_low or "не нашел" in t_low or "не нашл" in t_low:
        return ""
    if "megazip" in t_low or "мегазип" in t_low:
        return ""
    if "httpsconnectionpool" in t_low or "read timed out" in t_low or "timed out" in t_low or "error" in t_low:
        return ""
    return text

def load_parser_data(base_dir: str):
    """
    Загрузка данных из 3-го файла (Парсинг_Запчасти_Остатки.xlsx):
    - Описание (подходит для моделей)
    - Номер на схеме
    - Варианты артикула (в самом низу описания)
    - Цены Япония, США, ОАЭ (берем максимальную для товаров без цены в прайсе)
    - Файл картинки
    """
    candidates = [
        "Парсинг_Запчасти_Остатки.xlsx",
        "парсинг_запчасти_остатки.xlsx",
        "opisanie.xlsx", "opisanie.xls", "description.xlsx", "description.xls",
        "compatibility.xlsx", "совместимость.xlsx", "описание.xlsx", "описание.xls"
    ]
    found_file = None
    for cand in candidates:
        p = os.path.join(base_dir, cand)
        if os.path.exists(p):
            found_file = p
            break

    if not found_file:
        for fn in os.listdir(base_dir):
            if fn.startswith("~$") or fn.endswith(".csv"):
                continue
            if fn.lower() in ("ostatki.xls", "ostatki.xlsx", "price.xls", "price.xlsx"):
                continue
            if fn.lower().endswith((".xlsx", ".xls")):
                found_file = os.path.join(base_dir, fn)
                break

    if not found_file:
        print("ℹ️ 3-й файл описаний/парсинга не обнаружен.")
        return {}, {}

    print(f"📖 Загрузка 3-го файла данных: {os.path.basename(found_file)}")
    data_by_code = {}
    data_by_art = {}
    data_by_code_art = {}
    data_by_code_name = {}

    try:
        import openpyxl
        wb = openpyxl.load_workbook(found_file, data_only=True)
        ws = wb.active

        header_row = next(ws.iter_rows(values_only=True), None)
        col_map = {
            "art": 0,
            "name": 1,
            "code": 2,
            "brand": 3,
            "schema_no": 4,
            "desc": 5,
            "variants": 6,
            "p_jp": 7,
            "p_usa": 8,
            "p_uae": 9,
            "img": 10,
            "status": 11
        }
        if header_row:
            for idx, cell in enumerate(header_row):
                if not cell:
                    continue
                h = str(cell).strip().lower()
                if "код" in h:
                    col_map["code"] = idx
                elif "артикул" in h and "вариант" not in h:
                    col_map["art"] = idx
                elif "номер на" in h or "номер на схеме" in h or "позиция" in h:
                    col_map["schema_no"] = idx
                elif "файл" in h or "файл картинки" in h or "фото" in h:
                    col_map["img"] = idx
                elif "подходит" in h or "используется" in h or "модел" in h or "описани" in h:
                    col_map["desc"] = idx
                elif "вариант" in h or "кросс" in h:
                    col_map["variants"] = idx
                elif "япони" in h:
                    col_map["p_jp"] = idx
                elif "сша" in h or "usa" in h:
                    col_map["p_usa"] = idx
                elif "оаэ" in h or "uae" in h or "дубай" in h:
                    col_map["p_uae"] = idx
                elif "статус" in h or "status" in h:
                    col_map["status"] = idx

        for r_idx, row in enumerate(ws.iter_rows(values_only=True)):
            if r_idx == 0:
                continue
            if not row or all(c is None for c in row):
                continue

            def get_val(key):
                idx = col_map.get(key)
                if idx is not None and idx < len(row):
                    return row[idx]
                return None

            c_val = str(get_val("code")).strip() if get_val("code") is not None else ""
            a_val = str(get_val("art")).strip() if get_val("art") is not None else ""
            n_val = normalize_text(get_val("name")).lower() if get_val("name") is not None else ""
            st_val = str(get_val("status")).strip().upper() if get_val("status") is not None else ""

            clean_comp = clean_model_description(get_val("desc"))

            schema_raw = get_val("schema_no")
            clean_schema = ""
            if schema_raw is not None:
                s_str = str(schema_raw).strip()
                if s_str and s_str.lower() not in ("none", "null", "-", "—"):
                    clean_schema = s_str

            var_raw = get_val("variants")
            clean_var = ""
            if var_raw is not None and st_val != "ERROR":
                v_str = str(var_raw).strip()
                if v_str and v_str.lower() not in ("none", "null", "-", "—"):
                    if v_str.lower().startswith("номер детали"):
                        v_str = v_str[len("номер детали"):].strip()
                    clean_var = v_str

            f_prices = []
            for p_key in ("p_jp", "p_usa", "p_uae"):
                p_raw = get_val(p_key)
                if p_raw is not None:
                    try:
                        p_cleaned = str(p_raw).replace(" ", "").replace("\xa0", "").replace(",", ".").strip()
                        val = float(p_cleaned)
                        if val > 0:
                            f_prices.append(val)
                    except (ValueError, TypeError):
                        pass

            max_foreign_price = max(f_prices) if f_prices else None

            img_val = str(get_val("img")).strip() if get_val("img") is not None else ""
            if img_val.lower() in ("none", "null", ""):
                img_val = ""

            item_data = {
                "compatibility": clean_comp,
                "scheme_number": clean_schema,
                "variants": clean_var,
                "foreign_price": max_foreign_price,
                "img_file": img_val
            }

            valid_c = bool(c_val and c_val.lower() not in ("код", "код 1с", "code", "none"))
            valid_a = bool(a_val and a_val.lower() not in ("артикул", "article", "none"))
            if valid_c:
                data_by_code[c_val] = item_data
                if valid_a:
                    data_by_code_art[(c_val, a_val.lower())] = item_data
                if n_val:
                    data_by_code_name[(c_val, n_val)] = item_data
            if valid_a:
                data_by_art[a_val.lower()] = item_data

        print(f"   ✅ Загружено записей из 3-го файла: {len(data_by_code)} по коду 1С, {len(data_by_art)} по артикулу.")
        with_foreign_price = sum(1 for v in data_by_code.values() if v["foreign_price"])
        with_comp_desc = sum(1 for v in data_by_code.values() if v["compatibility"])
        with_schema = sum(1 for v in data_by_code.values() if v["scheme_number"])
        with_vars = sum(1 for v in data_by_code.values() if v["variants"])
        print(f"      - С ценой (Япония/США/ОАЭ): {with_foreign_price} шт.")
        print(f"      - С описанием моделей:       {with_comp_desc} шт.")
        print(f"      - С номером на схеме:        {with_schema} шт.")
        print(f"      - С вариантами артикула:     {with_vars} шт.")

    except Exception as e:
        print(f"   ⚠️ Ошибка чтения 3-го файла: {e}")
        import traceback
        traceback.print_exc()

    return {
        "by_code": data_by_code,
        "by_art": data_by_art,
        "by_code_art": data_by_code_art,
        "by_code_name": data_by_code_name,
    }

def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass
    t0 = time.time()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    workspace_root = os.path.dirname(project_root)

    possible_dirs = [
        os.path.join(workspace_root, "ostatki"),
        os.path.join(project_root, "ostatki"),
        os.path.join(project_root, "data-import")
    ]

    base_dir = None
    for d in possible_dirs:
        if os.path.exists(os.path.join(d, "ostatki.xls")) and os.path.exists(os.path.join(d, "price.xls")):
            base_dir = d
            break

    if not base_dir:
        print("❌ Не найдена папка 'ostatki' с файлами ostatki.xls и price.xls!")
        sys.exit(1)

    ost_path = os.path.join(base_dir, "ostatki.xls")
    price_path = os.path.join(base_dir, "price.xls")

    print(f"📖 Читаем файлы из: {base_dir}")
    print(f"   - Остатки: {os.path.basename(ost_path)}")
    print(f"   - Прайс:   {os.path.basename(price_path)}")

    # 1. Загрузка цен из price.xls (РРЦ)
    wb_price = xlrd.open_workbook(price_path)
    s_price = wb_price.sheet_by_index(0)

    price_by_code_name = {}
    price_by_code_art = {}
    price_by_code_list = {}
    for r in range(9, s_price.nrows):
        p_name = normalize_text(s_price.cell_value(r, 0)).lower()
        code = str(s_price.cell_value(r, 1)).strip()
        p_art = normalize_text(s_price.cell_value(r, 2)).lower()
        price_val = s_price.cell_value(r, 5)
        qty_val = s_price.cell_value(r, 4)

        if code and isinstance(price_val, (int, float)) and price_val > 0:
            entry = {
                "price": float(price_val),
                "price_qty": float(qty_val) if isinstance(qty_val, (int, float)) else 0
            }
            if p_name:
                price_by_code_name[(code, p_name)] = entry
            if p_art:
                price_by_code_art[(code, p_art)] = entry
            price_by_code_list.setdefault(code, []).append(entry)

    price_total_rows = sum(len(v) for v in price_by_code_list.values())
    print(f"✅ В прайсе найдено товаров с ценой (РРЦ): {price_total_rows} (уникальных кодов: {len(price_by_code_list)})")

    # 2. Индексация фото запчастей из public/images/parts
    parts_img_dir = os.path.join(project_root, "public", "images", "parts")
    os.makedirs(parts_img_dir, exist_ok=True)
    img_by_code = {}
    for fn in os.listdir(parts_img_dir):
        if not fn.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            continue
        base_name = os.path.splitext(fn)[0]
        c = base_name.rsplit('_', 1)[0] if '_' in base_name else base_name
        if '-' in c and c.count('-') >= 2:
            c = c.rsplit('-', 1)[0]
        img_by_code.setdefault(c.strip(), []).append(f"/images/parts/{fn}")

    # 3. Загрузка данных из 3-го файла (Парсинг_Запчасти_Остатки.xlsx)
    parser_idx = load_parser_data(base_dir)

    # 4. Загрузка остатков и структуры категорий из ostatki.xls
    wb_ost = xlrd.open_workbook(ost_path, formatting_info=True)
    s_ost = wb_ost.sheet_by_index(0)

    # Подсчёт повторов кода 1С в остатках, чтобы дубли кодов не смешивали чужие цены и описания
    ost_code_counts = {}
    for r in range(6, s_ost.nrows):
        nm = normalize_text(s_ost.cell_value(r, 0))
        un = normalize_text(s_ost.cell_value(r, 1))
        cd = normalize_text(s_ost.cell_value(r, 3))
        if nm and nm != "Итого" and un and cd:
            ost_code_counts[cd] = ost_code_counts.get(cd, 0) + 1

    category_stack = {}
    merged_items = []
    seen_codes = set()
    seen_slugs = set()

    # Служебные папки, которые НЕ выгружаются на витрину сайта
    EXCLUDED_FOLDERS = {
        "Рабочее",
        "Внутренние категории",
        "Инвентарь, хоз принадлежности, спец.одежда, МБП",
        "Материалы"
    }

    price_from_price_xls = 0
    price_from_parser = 0
    without_price_count = 0

    for r in range(6, s_ost.nrows):
        name = normalize_text(s_ost.cell_value(r, 0))
        unit = normalize_text(s_ost.cell_value(r, 1))
        article = normalize_text(s_ost.cell_value(r, 2))
        code = normalize_text(s_ost.cell_value(r, 3))
        desc_1c = normalize_text(s_ost.cell_value(r, 4))
        qty_val = s_ost.cell_value(r, 5)

        if not name or name == "Итого":
            continue

        xf_index = s_ost.cell_xf_index(r, 0)
        xf = wb_ost.xf_list[xf_index]
        indent = xf.alignment.indent_level
        level = indent // 2

        # Если единица измерения пустая — это строка-категория (папка)
        if not unit:
            category_stack[level] = name
            category_stack = {k: v for k, v in category_stack.items() if k <= level}
            continue

        # Формируем цепочку категорий
        cat_parts = [category_stack[k] for k in sorted(category_stack.keys()) if k < level]

        # Проверяем исключенные служебные папки
        if any(p in EXCLUDED_FOLDERS for p in cat_parts) or name in EXCLUDED_FOLDERS:
            continue

        clean_parts = [p for p in cat_parts if p not in ("Новая", "_яЗапчасти НОВЫЕ", "_яМасла НОВЫЕ")]
        full_category = " / ".join(clean_parts) if clean_parts else "Общее"

        # Интеллектуальная группировка по разделам сайта
        section = "Запчасти"
        brand = None

        if "Запчасти" in full_category or "YAMAHA" in full_category:
            section = "Запчасти"
            for b in ["YAMAHA", "AODES", "STELS", "GLADIATOR", "PARSUN", "BALTMOTORS", "SEA-PRO", "ВОДОМЕТЫ", "BRP", "SUZUKI", "MERCURY", "POLARIS"]:
                if b.lower() in full_category.lower():
                    brand = b
                    break
        elif "аксессуары" in full_category.lower() or any(x in full_category.lower() for x in ["кофры", "чехлы", "стекла", "лебедки", "канистры"]):
            section = "Аксессуары"
        elif "масла" in full_category.lower() or "yamalube" in full_category.lower() or "motul" in full_category.lower():
            section = "Масла и смазки"
        elif "экипировка" in full_category.lower() or "жилеты" in full_category.lower():
            section = "Экипировка"
        elif any(x in full_category.lower() for x in ["свечи", "ремни", "аккумуляторы", "шины", "диски", "гусеницы"]):
            section = "Расходники"

        qty = float(qty_val) if isinstance(qty_val, (int, float)) else 0.0

        raw_code = code
        norm_name = name.lower()
        norm_art = article.lower()
        is_code_collision = ost_code_counts.get(raw_code, 0) > 1

        # Сопоставляем данные из 3-го файла (сначала точное совпадение код+артикул / код+название)
        extra = (
            (parser_idx["by_code_art"].get((raw_code, norm_art)) if raw_code and norm_art else None)
            or (parser_idx["by_code_name"].get((raw_code, norm_name)) if raw_code else None)
            or (parser_idx["by_art"].get(norm_art) if norm_art else None)
            or (parser_idx["by_code"].get(raw_code) if (raw_code and not is_code_collision) else None)
        )

        # 1. Определение цены:
        # Из прайса берем РРЦ с учётом совпадения названия/артикула при дублях кода 1С
        code_prices = price_by_code_list.get(raw_code, [])
        price_info = (
            price_by_code_name.get((raw_code, norm_name))
            or (price_by_code_art.get((raw_code, norm_art)) if norm_art else None)
            or (code_prices[0] if len(code_prices) == 1 and not is_code_collision else None)
        )
        if price_info and price_info["price"] and price_info["price"] > 0:
            price = float(price_info["price"])
            has_price = True
            price_source = "1С Прайс (РРЦ)"
            price_from_price_xls += 1
        elif extra and extra.get("foreign_price") and extra["foreign_price"] > 0:
            price = float(round(extra["foreign_price"]))
            has_price = True
            price_source = "Зарубежный каталог (Япония/США/ОАЭ)"
            price_from_parser += 1
        else:
            price = None
            has_price = False
            price_source = "По запросу"
            without_price_count += 1

        is_yamaha = (brand == "YAMAHA") or ("yamaha" in (full_category or "").lower())

        # 2. Номер на схеме (ТОЛЬКО ДЛЯ YAMAHA!)
        if is_yamaha and extra and extra.get("scheme_number"):
            scheme_no = extra["scheme_number"]
        else:
            scheme_no = ""

        # 3. Описание: применяемость к моделям + варианты артикула в самом низу
        model_desc = extra["compatibility"] if extra and extra.get("compatibility") else ""
        variants = extra["variants"] if extra and extra.get("variants") else ""

        desc_parts = []
        if model_desc:
            desc_parts.append(model_desc)
        elif desc_1c:
            desc_parts.append(desc_1c)

        if variants:
            desc_parts.append(f"Варианты артикула: {variants}")

        full_description = "\n\n".join(desc_parts)

        # 4. Фото товара (ТОЛЬКО ДЛЯ YAMAHA!)
        photos = []
        if is_yamaha:
            photos = list(img_by_code.get(code, []))
            if extra and extra.get("img_file"):
                extra_rel = f"/images/parts/{extra['img_file']}"
                if extra_rel not in photos:
                    full_img_p = os.path.join(parts_img_dir, extra["img_file"])
                    if os.path.exists(full_img_p):
                        photos.append(extra_rel)

        # Гарантируем уникальный code (URL /parts/[code]) при совпадении кодов в 1С
        unique_code = raw_code
        if unique_code:
            if unique_code in seen_codes:
                suffix = 2
                while f"{raw_code}-{suffix}" in seen_codes:
                    suffix += 1
                unique_code = f"{raw_code}-{suffix}"
            seen_codes.add(unique_code)

        part_slug = make_part_slug(article, name, unique_code, seen_slugs)

        item = {
            "code": unique_code,
            "slug": part_slug,
            **({"code_1c": raw_code} if unique_code != raw_code else {}),
            "article": article,
            "title": name,
            "unit": unit,
            "quantity": qty,
            "price": price,
            "has_price": has_price,
            "price_source": price_source,
            "scheme_number": scheme_no if scheme_no else None,
            "article_variants": variants if variants else None,
            "section": section,
            "category": full_category,
            "brand": brand,
            "description": full_description,
            "compatibility": model_desc,
            "photos": sorted(photos)
        }
        merged_items.append(item)

    print(f"\n✅ Успешно объединено товаров: {len(merged_items)}")
    print(f"   - Цена из price.xls (1С РРЦ):               {price_from_price_xls} шт.")
    print(f"   - Цена заполнена из 3-го файла (макс):       {price_from_parser} шт. 🔥")
    print(f"   - Всего с ценой:                            {price_from_price_xls + price_from_parser} шт.")
    print(f"   - Без цены:                                 {without_price_count} шт. (будут помечены как 'Цена по запросу')")
    with_desc_total = sum(1 for x in merged_items if x["description"])
    with_schema_total = sum(1 for x in merged_items if x["scheme_number"])
    with_photos_total = sum(1 for x in merged_items if x["photos"])
    print(f"   - С описанием (модели/варианты):             {with_desc_total} шт.")
    print(f"   - С номером на схеме:                       {with_schema_total} шт.")
    print(f"   - С фото/схемами:                           {with_photos_total} шт.")

    # Сохраняем в JSON в папку данных проекта
    out_json_dir = os.path.join(project_root, "src", "data", "catalog")
    os.makedirs(out_json_dir, exist_ok=True)
    out_json_path = os.path.join(out_json_dir, "parts_and_accessories.json")

    with open(out_json_path, "w", encoding="utf-8") as f:
        json.dump(merged_items, f, ensure_ascii=False, indent=2)

    # Генерация YML-фида для Яндекс Товаров и Google Merchant
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M')

    def xml_esc(val: str) -> str:
        if not val:
            return ""
        return (str(val)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;"))

    category_map = {
        "Запчасти": 1,
        "Аксессуары": 2,
        "Масла и смазки": 3,
        "Экипировка": 4,
        "Расходники": 5
    }

    offers_xml = []
    for it in merged_items:
        if not it.get("has_price") or it.get("price") is None or it.get("price") <= 0:
            continue
        c = xml_esc(it["code"])
        u_slug = xml_esc(it.get("slug") or it["code"])
        t = xml_esc(it["title"])
        art = xml_esc(it["article"] or it["code"])
        b = xml_esc(it["brand"] or "Мир Моторов")
        cat_id = category_map.get(it["section"], 1)
        p = int(it["price"])

        pics = ""
        if it.get("photos"):
            for ph in it["photos"][:10]:
                pics += f"        <picture>https://mirmotorov24.ru{xml_esc(ph)}</picture>\n"

        descr_parts = [f"{it['title']}. Артикул: {it['article'] or it['code']}."]
        if it.get("scheme_number"):
            descr_parts.append(f"Позиция на схеме: №{it['scheme_number']}.")
        if it.get("compatibility"):
            descr_parts.append(it["compatibility"])
        if it.get("article_variants"):
            descr_parts.append(f"Варианты артикула: {it['article_variants']}.")
        descr_parts.append("В наличии на складе Мир Моторов в Красноярске.")
        descr = xml_esc(" ".join(descr_parts))

        offers_xml.append(f"""      <offer id="{c}" available="true">
        <url>https://mirmotorov24.ru/parts/{u_slug}</url>
        <price>{p}</price>
        <currencyId>RUB</currencyId>
        <categoryId>{cat_id}</categoryId>
{pics}        <name>{t}</name>
        <vendor>{b}</vendor>
        <vendorCode>{art}</vendorCode>
        <description>{descr}</description>
      </offer>\n""")

    yml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<yml_catalog date="{now_str}">
  <shop>
    <name>Мир Моторов</name>
    <company>Мир Моторов Красноярск</company>
    <url>https://mirmotorov24.ru</url>
    <currencies>
      <currency id="RUB" rate="1"/>
    </currencies>
    <categories>
      <category id="1">Запчасти для мототехники</category>
      <category id="2">Аксессуары</category>
      <category id="3">Масла и смазки</category>
      <category id="4">Экипировка</category>
      <category id="5">Расходники</category>
    </categories>
    <offers>
{''.join(offers_xml)}    </offers>
  </shop>
</yml_catalog>
"""
    out_yml_path = os.path.join(project_root, "public", "yandex-market.xml")
    with open(out_yml_path, "w", encoding="utf-8") as f:
        f.write(yml_content)

    # Также сохраняем итоговый CSV для удобного просмотра в Excel
    out_csv_path = os.path.join(base_dir, "merged_parts_result.csv")
    with open(out_csv_path, "w", encoding="utf-8-sig") as f:
        f.write("Код 1С;Артикул;Наименование;Раздел;Категория;Бренд;Количество;Единица;Цена (руб);Наличие цены;Источник цены;Номер на схеме;Подходит для моделей;Варианты артикула\n")
        for it in merged_items:
            price_str = str(int(it["price"])) if it["price"] is not None else "По запросу"
            has_p_str = "Да" if it["has_price"] else "Нет"
            p_src = it.get("price_source", "")
            s_num = it.get("scheme_number") or ""
            c_mod = (it.get("compatibility") or "").replace('"', '""').replace(";", ",").replace("\n", " ")
            v_art = (it.get("article_variants") or "").replace('"', '""').replace(";", ",").replace("\n", " ")
            f.write(f'"{it["code"]}";"{it["article"]}";"{it["title"]}";"{it["section"]}";"{it["category"]}";"{it["brand"] or ""}";{it["quantity"]};"{it["unit"]}";{price_str};{has_p_str};"{p_src}";"{s_num}";"{c_mod}";"{v_art}"\n')

    elapsed = time.time() - t0
    print(f"\n🎉 ГОТОВО за {elapsed:.2f} сек!")
    print(f"💾 JSON для сайта: src/data/catalog/parts_and_accessories.json ({os.path.getsize(out_json_path) // 1024} КБ)")
    print(f"🛍️ YML для Яндекса: public/yandex-market.xml ({len(offers_xml)} товаров с ценой)")
    print(f"📊 CSV для Excel:  {out_csv_path}")

    # Локальные XML-прайсы для Drom и Авито (не затрагивают файлы сайта)
    try:
        from export_marketplaces import export_drom_xml, export_avito_xml
        drom_stats = export_drom_xml(merged_items, base_dir)
        print(f"🚗 XML для Drom:   {drom_stats['out_path']} ({drom_stats['total']} товаров, {drom_stats['size_kb']} КБ)")
        avito_stats = export_avito_xml(merged_items, base_dir, ost_path=ost_path)
        print(f"🅰️ XML для Авито:  {avito_stats['out_path']} ({avito_stats['total']} товаров, {avito_stats['size_kb']} КБ)")
    except Exception as e:
        print(f"⚠️ Ошибка генерации XML для площадок: {e}")

if __name__ == "__main__":
    main()
