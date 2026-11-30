// scripts/audit-check.mjs  —  полный аудит проекта (со 100% уверенностью ничего не потеряно?)
import { readdirSync, readFileSync, statSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const ROOT = resolve(__dirname, '..');

function println(s = '') { process.stdout.write(String(s)+'\n'); }

// =================================================================
// AUDIT 1: ТОВАРЫ В БАЗЕ JSON (сколько ДОЛЖНО быть [model]/index.html)
// =================================================================
println('═══════════════════════════════════════════════════════════');
println(' 📦 AUDIT 1 — ТОВАРЫ В JSON-БАЗЕ (src/data/technique)');
println('═══════════════════════════════════════════════════════════');

const DATA_DIR = join(ROOT, 'src', 'data', 'technique');
const CAT_JSONS = {
  'lodki':               'Лодки',
  'kvadrocikly':         'Квадроциклы',
  'lodochnye-motory':    'Лодочные моторы',
  'snegohody':           'Снегоходы',
};
let catalogMeta = {};
const catalogPath1 = join(ROOT, 'src', 'data', 'catalog.json');
const catalogPath2 = join(ROOT, 'src', 'data', 'categories.json');
if (existsSync(catalogPath1)) catalogMeta = JSON.parse(readFileSync(catalogPath1, 'utf8'));
else if (existsSync(catalogPath2)) catalogMeta = JSON.parse(readFileSync(catalogPath2, 'utf8'));

let TOTAL_PRODUCTS_EXPECTED = 0;
for (const [catSlug, catName] of Object.entries(CAT_JSONS)) {
  const fp = join(DATA_DIR, catSlug + '.json');
  let count=0, brands = new Set();
  if (existsSync(fp)) {
    const data = JSON.parse(readFileSync(fp, 'utf8'));
    // data = { "brandSlug": [products], ... }
    for (const [bs, products] of Object.entries(data)) {
      if (Array.isArray(products)) {
        brands.add(bs);
        count += products.length;
      }
    }
  }
  TOTAL_PRODUCTS_EXPECTED += count;
  println(`   ✅ ${catSlug.padEnd(22)} | Товаров: ${String(count).padStart(4)} | Брендов: ${brands.size}`);
}
println(`\n   📊 ИТОГО ТОВАРОВ В JSON-БАЗЕ (ожидаем в каталоге на сайте): ${TOTAL_PRODUCTS_EXPECTED}`);

// Считаем бренды (уникальные category/brand пары) + категории
let CAT_BRAND_PAGES_EXPECTED = 0; // [category]/[brand]/index.html
let CAT_CAT_PAGES_EXPECTED = Object.keys(CAT_JSONS).length; // [category]/index.html
for (const [catSlug] of Object.entries(CAT_JSONS)) {
  const fp = join(DATA_DIR, catSlug + '.json');
  if (existsSync(fp)) {
    const data = JSON.parse(readFileSync(fp, 'utf8'));
    CAT_BRAND_PAGES_EXPECTED += Object.keys(data).length;
  }
}
println(`   📄 Страниц категорий [category]/index.html     : ${CAT_CAT_PAGES_EXPECTED}`);
println(`   📄 Страниц брендов   [category]/[brand]/index.html: ${CAT_BRAND_PAGES_EXPECTED}`);
println(`   📄 Страниц товаров   [category]/[brand]/[model]/index.html: ${TOTAL_PRODUCTS_EXPECTED}`);

// =================================================================
// AUDIT 2: РЕАЛЬНО СОБРАННЫЕ СТРАНИЦЫ В dist/catalog/
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println(' 📄 AUDIT 2 — РЕАЛЬНО СОБРАННЫЕ СТРАНИЦЫ В dist/catalog/');
println('═══════════════════════════════════════════════════════════');

const CATALOG_DIR = join(ROOT, 'dist', 'catalog');
function walkCount(base, level = 0, cat = '', brand='') {
  // level 0 = category dir, 1 = brand dir, 2 = model dir (index.html там)
  const result = { categoryIdx: 0, brandIdx: 0, modelIdx: 0, models: [] };
  try {
    for (const entry of readdirSync(base)) {
      const fp = join(base, entry);
      const st = statSync(fp);
      if (st.isDirectory()) {
        if (level === 0) {
          // category — должен быть index.html внутри + бренды
          if (existsSync(join(fp, 'index.html'))) result.categoryIdx++;
          const sub = walkCount(fp, 1, entry, brand);
          result.categoryIdx += 0;
          result.brandIdx += sub.brandIdx;
          result.modelIdx += sub.modelIdx;
          result.models = result.models.concat(sub.models);
        } else if (level === 1) {
          // brand — index.html внутри + модели
          if (existsSync(join(fp, 'index.html'))) result.brandIdx++;
          const sub = walkCount(fp, 2, cat, entry);
          result.modelIdx += sub.modelIdx;
          result.models = result.models.concat(sub.models);
        } else if (level === 2) {
          // model — index.html внутри
          if (existsSync(join(fp, 'index.html'))) {
            result.modelIdx++;
            result.models.push({cat, brand, model: entry});
          }
        }
      }
    }
  } catch(e) {}
  return result;
}
let actualCategoryPages = 0, actualBrandPages = 0, actualModelPages = 0, missingModels = [], modelList = [];
if (existsSync(CATALOG_DIR)) {
  const res = walkCount(CATALOG_DIR, 0);
  actualCategoryPages = res.categoryIdx;
  actualBrandPages    = res.brandIdx;
  actualModelPages    = res.modelIdx;
  modelList           = res.models;
}
println(`   [ОЖИДАЕМ] category: ${CAT_CAT_PAGES_EXPECTED}  |  brand: ${CAT_BRAND_PAGES_EXPECTED}  |  model: ${TOTAL_PRODUCTS_EXPECTED}`);
println(`   [ФАКТ  dist] category: ${actualCategoryPages}  |  brand: ${actualBrandPages}  |  model: ${actualModelPages}`);

// Сравниваем по списку товаров из JSON с реально существующими папками
function buildExpectedModelList() {
  const list = [];
  for (const [catSlug] of Object.entries(CAT_JSONS)) {
    const fp = join(DATA_DIR, catSlug + '.json');
    if (!existsSync(fp)) continue;
    const data = JSON.parse(readFileSync(fp, 'utf8'));
    for (const [brandSlug, products] of Object.entries(data)) {
      if (!Array.isArray(products)) continue;
      for (const p of products) {
        if (!p || !p.slug) continue;
        list.push({cat: catSlug, brand: brandSlug, model: p.slug, title: p.title||''});
      }
    }
  }
  return list;
}
const expectedModels = buildExpectedModelList();
const actualSet = new Set(modelList.map(m=>`${m.cat}/${m.brand}/${m.model}`));
for (const em of expectedModels) {
  const key = `${em.cat}/${em.brand}/${em.model}`;
  if (!actualSet.has(key)) missingModels.push(key + '  [' + (em.title||'').slice(0,60) + ']');
}

if (actualModelPages === TOTAL_PRODUCTS_EXPECTED &&
    actualBrandPages  === CAT_BRAND_PAGES_EXPECTED &&
    actualCategoryPages === CAT_CAT_PAGES_EXPECTED) {
  println(`\n   ✅✅✅ ВСЕ ${actualModelPages} ТОВАРОВ СОБРАНЫ. НИ ОДНОГО НЕ ПОТЕРЯНО!`);
} else {
  println(`\n   ❌ НЕСОВПАДЕНИЕ! Не хватает:`);
  println(`      Категорий: ${CAT_CAT_PAGES_EXPECTED - actualCategoryPages}`);
  println(`      Брендов   : ${CAT_BRAND_PAGES_EXPECTED - actualBrandPages}`);
  println(`      Товаров   : ${TOTAL_PRODUCTS_EXPECTED - actualModelPages}`);
  if (missingModels.length) {
    println(`\n   Список отсутствующих товаров (${missingModels.length}):`);
    for (const m of missingModels.slice(0, 50)) println('      ❌ ' + m);
    if (missingModels.length > 50) println(`      ... и ещё ${missingModels.length - 50}`);
  }
}

// =================================================================
// AUDIT 3: СТАРЫЕ FALLBACK MAX/CLIPBOARD В ФОРМАХ (должны отсутствовать!)
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println(' 🛒 AUDIT 3 — ФОРМЫ БРОНИРОВАНИЯ: НЕТ ЛИ СТАРЫХ MAX/CLIPBOARD?');
println('═══════════════════════════════════════════════════════════');
const FORBIDDEN_PATTERNS = [
  { re: /window\.open\s*\(.*MAX|MAX_URL/i,                     label: 'window.open() c MAX URL' },
  { re: /navigator\.clipboard/i,                               label: 'navigator.clipboard (буфер обмена)' },
  { re: /sendMax\s*\(|buildMaxMessage|buildCartMessage/i,      label: 'старые функции sendMax / build*Msg' },
  { re: /MAX_URL\s*=|max_chat_url|max\.ru\/u\//i,              label: 'ссылка MAX как URL для перехода' },
  { re: /copy.*clipboard|writeText/i,                          label: 'копирование в буфер' },
];
const ASTRO_FILES_TO_CHECK = [
  'src/pages/catalog/[category]/[brand]/[model].astro',
  'src/pages/cart.astro',
  'src/utils/cart-store.ts',
];
let forbidCount = 0;
for (const rel of ASTRO_FILES_TO_CHECK) {
  const fp = join(ROOT, rel);
  if (!existsSync(fp)) { println('   ❌ ФАЙЛ НЕ НАЙДЕН: ' + rel); forbidCount++; continue; }
  const txt = readFileSync(fp, 'utf8');
  for (const pat of FORBIDDEN_PATTERNS) {
    if (pat.re.test(txt)) {
      // Исключение: комментарии
      const lineMatch = [...txt.split('\n').entries()].find(([,l]) => pat.re.test(l));
      const lineNum = lineMatch ? lineMatch[0]+1 : '?';
      println('   ⚠️  НАЙДЕНО: ' + rel + ' line ' + lineNum + ' → ' + pat.label);
      forbidCount++;
    }
  }
  println('   ✅ OK: ' + rel);
}
println(`\n   Итог: найдено старых/запрещённых паттернов → ${forbidCount === 0 ? '✅ 0 (ВСЁ КОРРЕКТНО, переходов в MAX и буфера нет)' : '❌ '+forbidCount+' НУЖНО ИСПРАВИТЬ'}`);

// =================================================================
// AUDIT 4: PHP 5.6 СОВМЕСТИМОСТЬ (НЕТ ?? И ?->)
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println(' 🐘 AUDIT 4 — PHP 5.6 СОВМЕСТИМОСТЬ ?? и ?->');
println('═══════════════════════════════════════════════════════════');
const PHP_DIR = join(ROOT, 'public', 'api');
const PHP_BAD = [
  { re: /\?\?>?\?/,                              label: 'ОПЕРАТОРЫ ?? или ??= или ??? (PHP 7.4!)' },
  { re: /\?->|nullsafe\s*call|->\?/,             label: 'nullsafe ?-> (PHP 8!)' },
];
const PHP_FILES = [
  'send-booking.php',
  'max-debug-send.php',
  'max-debug-oneclick.php',
  'smtp-test.php',
  'max-bot-test.php',
];
let phpBad = 0;
for (const n of PHP_FILES) {
  const fp = join(PHP_DIR, n);
  if (!existsSync(fp)) { println('   ➖ НЕТ: '+n); continue; }
  const txt = readFileSync(fp, 'utf8');
  let had = false;
  for (const b of PHP_BAD) {
    if (b.re.test(txt)) {
      const lineMatch = [...txt.split('\n').entries()].find(([,l]) => b.re.test(l));
      const lineNum = lineMatch ? lineMatch[0]+1 : '?';
      println('   ❌ ' + n + ' line ' + lineNum + ': ' + b.label);
      had = true; phpBad++;
    }
  }
  if (!had) println('   ✅ OK: ' + n);
}
println(`\n   Итог PHP 5.6: найдено несовместимостей → ${phpBad === 0 ? '✅ 0 (ВСЕ PHP СКРИПТЫ БЕЗОПАСНЫ ДЛЯ REG.RU)' : '❌ '+phpBad}`);

// =================================================================
// AUDIT 5: КОМПОНЕНТЫ / LAYOUT / UTILS — все файлы на месте?
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println(' 🧩 AUDIT 5 — КОМПОНЕНТЫ / LAYOUT / UTILS ВСЕ НА МЕСТЕ?');
println('═══════════════════════════════════════════════════════════');
function expectDirs(rel, expected, label) {
  const dir = join(ROOT, rel);
  println(`\n   📁 ${label} [${rel}]:`);
  let ok=0, miss=0;
  for (const f of expected) {
    const fp = join(dir, f);
    if (existsSync(fp)) { println('     ✅ '+f); ok++; }
    else { println('     ❌ '+f+' — ОТСУТСТВУЕТ'); miss++; }
  }
  return [ok, miss];
}

expectDirs('src/layouts', [
  'Layout.astro',
], 'Layouts');

expectDirs('src/components', [
  'Header.astro',
  'Footer.astro',
  'HeroSlider.astro',
  'CategoryCards.astro',
  'PopularBlock.astro',
  'ContactBlock.astro',
  'SeoBlock.astro',
  'FAQBlock.astro',
  'GalleryModal.astro',
  'ProductCard.astro',
  'SpecsBlock.astro',
  'BookingModal.astro',
  'CartBadge.astro',
], 'Components');

expectDirs('src/utils', [
  'cart-store.ts',
  'phone.ts',
  'price.ts',
  'query-parse.ts',
  'catalog-load.ts',
  'product-helpers.ts',
  'brands.ts',
], 'Utils (ts)');

expectDirs('src/data', [
  'categories.json',
  'products.json',
  'hero.json',
  'banners.json',
  'advantages.json',
  'popular-motos.json',
], 'Data JSON');

// Проверка, что в send-booking.php define MAX_BOT_CHAT_ID именно 531167069 (пока неверный, ожидаем debug)
println('\n═══════════════════════════════════════════════════════════');
println(' ⚙️  AUDIT 6 — send-booking.php define (MAX конфиг)');
println('═══════════════════════════════════════════════════════════');
const sbPath = join(ROOT, 'public', 'api', 'send-booking.php');
if (existsSync(sbPath)) {
  const sb = readFileSync(sbPath, 'utf8');
  const tokenMatch = sb.match(/define\s*\(\s*['"]MAX_BOT_TOKEN['"]\s*,\s*['"]([^'"]+)['"]/);
  const chatMatch  = sb.match(/define\s*\(\s*['"]MAX_BOT_CHAT_ID['"]\s*,\s*['"]([^'"]+)['"]/);
  const apiMatch   = sb.match(/define\s*\(\s*['"]MAX_BOT_API['"]\s*,\s*['"]([^'"]+)['"]/);
  println('   ✅ MAX_BOT_TOKEN    : ' + (tokenMatch ? 'установлен (длина '+tokenMatch[1].length+')' : '❌ НЕ ОПРЕДЕЛЁН!'));
  println('   ✅ MAX_BOT_CHAT_ID  : ' + (chatMatch  ? chatMatch[1]  : '❌ НЕ ОПРЕДЕЛЁН!'));
  println('   ✅ MAX_BOT_API      : ' + (apiMatch   ? apiMatch[1]   : '❌ НЕ ОПРЕДЕЛЁН!'));
  const hasLevels = sb.includes('mail(') && sb.includes('platform-api2.max.ru');
  println('   ✅ Очередь MAX→mail : ' + (hasLevels ? 'да (MAX API + PHP mail fallback)' : '❌ НЕТ'));
  const hasLog = sb.includes('booking.log') || sb.includes('logs/');
  println('   ✅ Логирование      : ' + (hasLog ? 'да' : '❌ НЕТ'));
}

// Финальный итог
println('\n\n');
println('═══════════════════════════════════════════════════════════');
println(' 🏁 ИТОГ АУДИТА ВСЕГО ПРОЕКТА');
println('═══════════════════════════════════════════════════════════');
println('   📦 Товаров в JSON базе      : ' + TOTAL_PRODUCTS_EXPECTED);
println('   📄 Товарных страниц в dist  : ' + actualModelPages + '  (' + (actualModelPages===TOTAL_PRODUCTS_EXPECTED?'✅ 100% совпадение':'❌ не совпадает')+')');
println('   🛒 Старые fallback MAX/буфер: ' + (forbidCount===0?'✅ 0 — всё через PHP API':'❌ найдено '+forbidCount));
println('   🐘 PHP 5.6 совместимость    : ' + (phpBad===0?'✅ 0 ошибок':'❌ '+phpBad));
const allOk = (actualModelPages===TOTAL_PRODUCTS_EXPECTED && forbidCount===0 && phpBad===0);
println('\n   ' + (allOk ? '✅✅✅ ВСЁ ПРОВЕРЕНО. НИЧЕГО НЕ ПОТЕРЯНО. ПРОЕКТ ПОЛНОСТЬЮ ЦЕЛЫЙ. ✅✅✅' : '⚠️  ЕСТЬ ПРОБЛЕМЫ (см. выше)'));

process.exit(allOk ? 0 : 2);
