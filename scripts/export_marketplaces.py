# scripts/export_marketplaces.py
# Локальная генерация прайс-листов для внешних площадок (Drom / FarPost и Авито Автозагрузка)
# Не затрагивает файлы витрины сайта (src/, public/, dist/).
import json
import os
import re
import sys
from datetime import datetime

import xlrd

SITE_ORIGIN = "https://mirmotorov24.ru"

AVITO_ADDRESS = "г. Красноярск, проспект Металлургов, 2р"
AVITO_PHONE = "89676120555"
AVITO_MANAGER = "Мир Моторов"
AVITO_MIN_MARGIN_RUB = 1500.0

BRAND_FALLBACK_DESC = {
    "YAMAHA": "Запчасть для техники YAMAHA (лодочные моторы, снегоходы, квадроциклы, мототехника).",
    "AODES": "Запчасть для техники AODES (квадроциклы, мотовездеходы, снегоходы).",
    "STELS": "Запчасть для техники STELS (квадроциклы, снегоходы).",
    "GLADIATOR": "Запчасть для лодочных моторов и техники Gladiator.",
    "PARSUN": "Запчасть для лодочных моторов Parsun.",
    "SEA-PRO": "Запчасть для лодочных моторов Sea-Pro.",
    "BALTMOTORS": "Запчасть для мототехники и мотобуксировщиков Baltmotors.",
    "ВОДОМЕТЫ": "Запчасть и комплектующие для водомётных насадок и лодочных моторов.",
    "BRP": "Запчасть для техники BRP (Ski-Doo, Lynx, Can-Am, Sea-Doo).",
    "MERCURY": "Запчасть для лодочных моторов Mercury.",
    "SUZUKI": "Запчасть для лодочных моторов Suzuki.",
    "POLARIS": "Запчасть для техники Polaris.",
}

KNOWN_MAKERS = (
    ("motul", "Motul"),
    ("yamalube", "Yamalube"),
    ("lavr", "LAVR"),
    ("ngk", "NGK"),
    ("solas", "SOLAS"),
)


def xml_esc(val: str) -> str:
    if val is None:
        return ""
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(val))
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def infer_manufacturer(item: dict) -> str:
    brand = (item.get("brand") or "").strip()
    if brand and brand.upper() != "ВОДОМЕТЫ":
        return brand
    hay = f"{item.get('category', '')} {item.get('title', '')}".lower()
    for kw, label in KNOWN_MAKERS:
        if kw in hay:
            return label
    return ""


def article_in_title(article: str, title: str) -> bool:
    if not article or not title:
        return False
    a_low = article.lower().strip()
    t_low = title.lower()
    if a_low in t_low:
        return True
    a_norm = re.sub(r"[\s\-_/]+", "", a_low)
    t_norm = re.sub(r"[\s\-_/]+", "", t_low)
    return bool(a_norm and a_norm in t_norm)


def clean_compat_text(compat: str) -> str:
    if not compat:
        return ""
    s = compat.strip()
    s = re.sub(r"_[A-Za-z]{2}_\d+-[0-9a-f]{4}-[0-9a-f]{6,}", "", s)
    s = re.sub(r"-[0-9a-f]{4}-[0-9a-f]{6,}", "", s)
    s = re.sub(r"(?<=[A-Za-z0-9])_(?=[A-Za-z0-9])", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def is_equipment_item(item: dict) -> bool:
    section = (item.get("section") or "").strip().lower()
    if section == "экипировка":
        return True
    cat = (item.get("category") or "").strip().lower()
    title = (item.get("title") or "").strip().lower()
    if "экипиров" in cat or "спасательные жилеты" in cat:
        if "колесо подвески" in title:
            return False
        return True
    return False


def build_common_description(item: dict, lead_full_title: str = "") -> str:
    parts = []
    if lead_full_title:
        parts.append(lead_full_title.rstrip(".") + ".")

    title = (item.get("title") or "").strip()
    article = (item.get("article") or "").strip()
    compat = clean_compat_text(item.get("compatibility") or "")
    variants = (item.get("article_variants") or "").strip()
    scheme_no = (item.get("scheme_number") or "").strip()
    brand = (item.get("brand") or "").strip().upper()
    section = (item.get("section") or "").strip()
    category = (item.get("category") or "").strip()

    if compat:
        parts.append(compat.rstrip(".") + ".")
    elif brand in BRAND_FALLBACK_DESC:
        parts.append(BRAND_FALLBACK_DESC[brand])
    elif category and category.lower() != "общее":
        cat_clean = " — ".join(x.strip() for x in category.split("/") if x.strip())
        parts.append(f"{section}: {cat_clean}." if section else f"{cat_clean}.")
    elif section:
        parts.append(f"{section} для мототехники и водной техники.")

    if article and not article_in_title(article, title):
        parts.append(f"Артикул: {article}.")

    if scheme_no:
        parts.append(f"Позиция на схеме: №{scheme_no}.")

    if variants:
        var_tokens = [v.strip() for v in variants.split(",") if v.strip()]
        if len(var_tokens) > 1 or (len(var_tokens) == 1 and not article_in_title(var_tokens[0], title)):
            parts.append(f"Варианты артикула: {variants}.")

    if "без ндс" in title.lower():
        parts.append("Магазин «Мир Моторов» (г. Красноярск, пр. Металлургов 2р). Товар в наличии. Отправляем по России.")
    else:
        parts.append("Магазин «Мир Моторов» (г. Красноярск, пр. Металлургов 2р). Товар в наличии, работаем с НДС 22%. Отправляем по России.")

    return " ".join(parts)


def shorten_avito_title(title: str, max_len: int = 50) -> tuple:
    t = re.sub(r"\s+", " ", (title or "").strip())
    if len(t) <= max_len:
        return t, ""
    cut = t[:max_len]
    sp = cut.rfind(" ")
    if sp > 18:
        cut = cut[:sp]
    return cut.strip(" ,.-/("), t


def load_unit_costs_from_ostatki(ost_path: str) -> dict:
    """Читает себестоимость 1 шт. (Сумма / Количество) из ostatki.xls только в память."""
    costs = {}
    if not ost_path or not os.path.exists(ost_path):
        return costs
    wb = xlrd.open_workbook(ost_path)
    sheet = wb.sheet_by_index(0)
    for r in range(6, sheet.nrows):
        nm = " ".join(str(sheet.cell_value(r, 0)).split()).lower()
        unit = str(sheet.cell_value(r, 1)).strip()
        code = str(sheet.cell_value(r, 3)).strip()
        qty = sheet.cell_value(r, 5)
        total = sheet.cell_value(r, 6)
        if unit and code and isinstance(qty, (int, float)) and qty > 0 and isinstance(total, (int, float)) and total > 0:
            costs[(code, nm)] = float(total) / float(qty)
    return costs


def export_drom_xml(items: list, out_dir: str, site_origin: str = SITE_ORIGIN) -> dict:
    """Формирует локальный XML-прайс-лист для Drom / FarPost (без экипировки, только с ценой)."""
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "drom-parts.xml")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    offers_xml = []
    stats = {
        "total": 0,
        "with_photo": 0,
        "with_article": 0,
        "without_article": 0,
        "with_compat": 0,
        "no_vat_count": 0,
    }

    for it in items:
        if is_equipment_item(it):
            continue
        price = it.get("price")
        if not it.get("has_price") or price is None or price <= 0:
            continue

        offer_id = xml_esc((it.get("code") or "").strip())
        name = xml_esc((it.get("title") or "").strip())
        article_raw = (it.get("article") or "").strip()
        article_xml = xml_esc(article_raw)
        manufacturer = xml_esc(infer_manufacturer(it))
        category = xml_esc((it.get("category") or it.get("section") or "").strip())
        descr = xml_esc(build_common_description(it))
        price_int = int(round(float(price)))

        photos = it.get("photos") or []
        images_xml = ""
        if photos:
            stats["with_photo"] += 1
            img_tags = "\n".join(
                f"      <image>{xml_esc(site_origin + ph)}</image>"
                for ph in photos[:10]
            )
            images_xml = f"\n    <images>\n{img_tags}\n    </images>"

        if article_raw:
            stats["with_article"] += 1
        else:
            stats["without_article"] += 1

        if (it.get("compatibility") or "").strip():
            stats["with_compat"] += 1

        if "без ндс" in (it.get("title") or "").lower():
            stats["no_vat_count"] += 1

        stats["total"] += 1
        offers_xml.append(
            f"""  <offer id="{offer_id}">
    <name>{name}</name>
    <oem_number>{article_xml}</oem_number>
    <manufacturer>{manufacturer}</manufacturer>
    <category>{category}</category>
    <condition>Новый</condition>
    <available>В наличии</available>
    <price>{price_int}</price>
    <description>{descr}</description>{images_xml}
  </offer>"""
        )

    xml_content = (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<offers generated="{now_str}">\n'
        + "\n".join(offers_xml)
        + "\n</offers>\n"
    )

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(xml_content)

    stats["out_path"] = out_path
    stats["size_kb"] = os.path.getsize(out_path) // 1024
    return stats


def export_avito_xml(
    items: list,
    out_dir: str,
    ost_path: str = "",
    cost_by_key: dict = None,
    min_margin: float = AVITO_MIN_MARGIN_RUB,
    site_origin: str = SITE_ORIGIN,
) -> dict:
    """Формирует локальный XML-фид Avito v.3 (без экипировки, с фото, маржа > 1500 р, без Авито Доставки)."""
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "avito-parts.xml")
    if cost_by_key is None:
        cost_by_key = load_unit_costs_from_ostatki(ost_path)

    ads_xml = []
    stats = {
        "total": 0,
        "truncated_titles": 0,
        "skipped_no_cost": 0,
        "min_price": None,
        "max_price": None,
    }

    for it in items:
        if is_equipment_item(it):
            continue
        price = it.get("price")
        photos = it.get("photos") or []
        if not it.get("has_price") or price is None or price <= 0 or not photos:
            continue

        raw_1c_code = (it.get("code_1c") or it.get("code") or "").strip()
        norm_title = " ".join((it.get("title") or "").split()).lower()
        unit_cost = cost_by_key.get((raw_1c_code, norm_title))
        if unit_cost is None or unit_cost <= 0:
            stats["skipped_no_cost"] += 1
            continue

        margin = float(price) - unit_cost
        if margin <= min_margin:
            continue

        ad_id = xml_esc((it.get("code") or "").strip())
        short_title, lead_full = shorten_avito_title(it.get("title") or "", max_len=50)
        if lead_full:
            stats["truncated_titles"] += 1

        title_xml = xml_esc(short_title)
        descr_xml = xml_esc(build_common_description(it, lead_full_title=lead_full))
        price_int = int(round(float(price)))
        article_raw = (it.get("article") or "").strip()
        oem_xml = xml_esc(article_raw)

        maker = infer_manufacturer(it)
        brand_xml = xml_esc(maker.title() if maker.upper() == "YAMAHA" else maker)
        originality = "Аналог" if any(w in (it.get("title") or "").lower() or w in (it.get("category") or "").lower() for w in ("неогигинал", "неоригинал", "аналог")) else "Оригинал"

        img_tags = "\n".join(
            f'      <Image url="{xml_esc(site_origin + ph)}" />'
            for ph in photos[:10]
        )

        stats["total"] += 1
        stats["min_price"] = price_int if stats["min_price"] is None else min(stats["min_price"], price_int)
        stats["max_price"] = price_int if stats["max_price"] is None else max(stats["max_price"], price_int)

        oem_line = f"\n    <OEM>{oem_xml}</OEM>" if article_raw else ""
        brand_line = f"\n    <Brand>{brand_xml}</Brand>" if brand_xml else ""

        ads_xml.append(
            f"""  <Ad>
    <Id>{ad_id}</Id>
    <Category>Запчасти и аксессуары</Category>
    <GoodsType>Для мототехники</GoodsType>
    <ProductType>Запчасти</ProductType>
    <AdType>Товар приобретен на продажу</AdType>
    <Condition>Новое</Condition>
    <Originality>{originality}</Originality>
    <Availability>В наличии</Availability>
    <Title>{title_xml}</Title>
    <Description>{descr_xml}</Description>
    <Price>{price_int}</Price>{brand_line}{oem_line}
    <Address>{xml_esc(AVITO_ADDRESS)}</Address>
    <ContactPhone>{xml_esc(AVITO_PHONE)}</ContactPhone>
    <ManagerName>{xml_esc(AVITO_MANAGER)}</ManagerName>
    <ContactMethod>По телефону и в сообщениях</ContactMethod>
    <Images>
{img_tags}
    </Images>
  </Ad>"""
        )

    xml_content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Ads formatVersion="3" target="Avito.ru">\n'
        + "\n".join(ads_xml)
        + "\n</Ads>\n"
    )

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(xml_content)

    stats["out_path"] = out_path
    stats["size_kb"] = os.path.getsize(out_path) // 1024
    return stats


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    workspace_root = os.path.dirname(project_root)
    json_path = os.path.join(project_root, "src", "data", "catalog", "parts_and_accessories.json")
    out_dir = os.path.join(workspace_root, "ostatki")
    ost_path = os.path.join(out_dir, "ostatki.xls")

    with open(json_path, encoding="utf-8") as f:
        catalog_items = json.load(f)

    st = export_drom_xml(catalog_items, out_dir)
    print(f"🚗 Drom XML готов: {st['out_path']} ({st['size_kb']} КБ)")
    print(f"   - Всего позиций:         {st['total']} шт.")
    print(f"   - С фото:                {st['with_photo']} шт.")
    print(f"   - С артикулом:           {st['with_article']} шт.")
    print(f"   - Без артикула:          {st['without_article']} шт.")
    print(f"   - С точной применяем.:   {st['with_compat']} шт.")
    print(f"   - Помечено БЕЗ НДС:      {st['no_vat_count']} шт.")

    av_st = export_avito_xml(catalog_items, out_dir, ost_path=ost_path)
    print(f"\n🅰️ Avito XML готов: {av_st['out_path']} ({av_st['size_kb']} КБ)")
    print(f"   - Всего объявлений:      {av_st['total']} шт. (маржа > {int(AVITO_MIN_MARGIN_RUB)} ₽, с фото)")
    print(f"   - Укорочено заголовков:  {av_st['truncated_titles']} шт. (до 50 симв., полный — в описании)")
    print(f"   - Диапазон цен:          {av_st['min_price']} – {av_st['max_price']} ₽")
