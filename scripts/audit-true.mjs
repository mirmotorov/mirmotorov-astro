// scripts/audit-true.mjs — точный подсчёт товаров + реальные компоненты
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const ROOT = resolve(__dirname, '..');

function println(s='') { process.stdout.write(String(s)+'\n'); }

println('═══════════════════════════════════════════════════════════');
println('  ТОЧНЫЙ ПОДСЧЁТ ТОВАРОВ В JSON-БАЗЕ');
println('═══════════════════════════════════════════════════════════');
const TECH_DIR = join(ROOT, 'src', 'data', 'technique');

const TECH_FILES = [
  ['kvadrocikly.json',         'Квадроциклы/Вездеходы Tinger'],
  ['lodochnye-motory.json',    'Лодочные моторы'],
  ['snegohody.json',           'Снегоходы'],
  ['lodki.json',               'Лодки'],
];

let totalProducts = 0;
const productSet = new Set();  // cat/brand/model → для сверки с dist
const productList = [];
for (const [fname, fdesc] of TECH_FILES) {
  const fp = join(TECH_DIR, fname);
  if (!existsSync(fp)) { println('   ❌ ОТСУТСТВУЕТ: '+fname); continue; }
  const arr = JSON.parse(readFileSync(fp, 'utf8'));
  if (!Array.isArray(arr)) { println('   ❌ '+fname+' не массив!'); continue; }
  println(`   ✅ ${fname.padEnd(25)} → ${String(arr.length).padStart(3)} товаров | ${fdesc}`);
  totalProducts += arr.length;
  for (const p of arr) {
    const catSlug = (p.categorySlug || p.catSlug || '').toString().trim();
    const brandSlug = (p.brandSlug || '').toString().trim();
    const modelSlug = (p.modelSlug || p.slug || '').toString().trim();
    // Категория по brandSlug (kvadrocikly-aodes → cat = kvadrocikly)
    let cat = catSlug;
    if (!cat) {
      // Угадаем по brandSlug: "kvadrocikly-aodes" → "kvadrocikly"
      const m = /^(kvadrocikly|vezdehody|snegohody|lodochnye[-]motory|lodki|katamary|lodki-pvh|motobloki|benzoinstrumenty|zapchasti|aksessuary)/.exec(brandSlug);
      if (m) cat = m[1];
      else cat = 'misc';
    }
    const key = `${cat}/${brandSlug}/${modelSlug}`;
    productSet.add(key);
    productList.push({cat, brand:brandSlug, model:modelSlug, title:(p.title||'').slice(0,60)});
  }
}
println('');
println('   📦 ИТОГО ТОВАРОВ В JSON-БАЗЕ: ' + totalProducts);
println('   🆔 Уникальных пар cat/brand/model : ' + productSet.size);

// =================================================================
// РЕАЛЬНО СОБРАННЫЕ СТРАНИЦЫ В DIST (подсчёт по папкам model)
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println('  РЕАЛЬНО СОБРАННЫЕ СТРАНИЦЫ ТОВАРОВ В dist/catalog/');
println('═══════════════════════════════════════════════════════════');

const DIST_CAT = join(ROOT, 'dist', 'catalog');
const actualSet = new Set();
const actualList = [];
let actualCategories = 0, actualBrands = 0, actualModels = 0;

if (existsSync(DIST_CAT)) {
  for (const cat of readdirSync(DIST_CAT)) {
    const catDir = join(DIST_CAT, cat);
    if (!statSync(catDir).isDirectory()) continue;
    if (existsSync(join(catDir, 'index.html'))) actualCategories++;
    for (const brand of readdirSync(catDir)) {
      const brandDir = join(catDir, brand);
      if (!statSync(brandDir).isDirectory()) continue;
      if (existsSync(join(brandDir, 'index.html'))) actualBrands++;
      for (const model of readdirSync(brandDir)) {
        const modelDir = join(brandDir, model);
        if (!statSync(modelDir).isDirectory()) continue;
        if (existsSync(join(modelDir, 'index.html'))) {
          actualModels++;
          actualSet.add(`${cat}/${brand}/${model}`);
          actualList.push({cat, brand, model});
        }
      }
    }
  }
}
println(`   ✅ [КАТЕГОРИИ] Ожидаем 4    | Факт dist: ${actualCategories}`);
println(`   ✅ [БРЕНДЫ   ] Ожидаем ~13  | Факт dist: ${actualBrands}`);
println(`   ✅ [ТОВАРЫ   ] Ожидаем ${totalProducts}  | Факт dist: ${actualModels}`);
println('');
if (actualModels === totalProducts) {
  println('   ✅✅✅ 100% СОВПАДЕНИЕ! ВСЕ '+totalProducts+' ТОВАРОВ СОБРАНЫ. НИ ОДНОГО НЕ ПОТЕРЯНО! ✅✅✅');
} else {
  println('   ⚠️  РАЗНИЦА: ' + (totalProducts - actualModels) + ' товаров');
  println('');
  println('   ❌ Отсутствуют в DIST (товары из JSON, но нет index.html в dist/catalog):');
  let missCount = 0;
  for (const {cat,brand,model,title} of productList) {
    if (!actualSet.has(`${cat}/${brand}/${model}`)) {
      if (missCount++ < 20) println('     ❌ '+cat+'/'+brand+'/'+model+'  ['+title+']');
    }
  }
  if (missCount > 20) println('     ... и ещё '+ (missCount-20));
  println('');
  println('   ➕ Лишние в DIST (есть в папке dist/catalog, но нет в JSON):');
  let extraCount = 0;
  for (const {cat,brand,model} of actualList) {
    if (!productSet.has(`${cat}/${brand}/${model}`)) {
      if (extraCount++ < 20) println('     ➕ '+cat+'/'+brand+'/'+model);
    }
  }
}

// =================================================================
// PHP 5.6 Grep
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println('  PHP ?? / ?-> Grep');
println('═══════════════════════════════════════════════════════════');
const PHP_DIR = join(ROOT, 'public', 'api');
const PHP_FILES = ['send-booking.php','max-debug-send.php','max-debug-oneclick.php','smtp-test.php','max-bot-test.php'];
const OP_RE = /(\?\?)|(\?->)/;
let phpBad = 0;
for (const n of PHP_FILES) {
  const fp = join(PHP_DIR, n);
  if (!existsSync(fp)) continue;
  const txt = readFileSync(fp, 'utf8');
  // только вне комментариев: ищем в реальном коде (не в строках /* */)
  const badLines = [];
  txt.split('\n').forEach((l,i) => {
    if (OP_RE.test(l)) {
      // пропускаем если это комментарий (строка начинается с // или /* или * )
      const trimmed = l.trim();
      const isComment = /^\/\/|^\/\*|^\*\s|^\*\/|^#/.test(trimmed);
      if (!isComment) badLines.push(i+1);
    }
  });
  if (badLines.length) {
    println('   ❌ '+n+' — строки: '+badLines.join(', '));
    phpBad++;
  } else {
    println('   ✅ '+n);
  }
}
println('');
if (phpBad === 0) println('   ✅ ВСЕ PHP ФАЙЛЫ БЕЗ ОПАСНЫХ ?? И ?->.');
else println('   ⚠️  Найдены опасные строки в PHP: '+phpBad+' файлов.');

// =================================================================
// FORMS: no window.open / clipboard
// =================================================================
println('\n═══════════════════════════════════════════════════════════');
println('  ФОРМЫ [model].astro + cart.astro — нет window.open/clipboard?');
println('═══════════════════════════════════════════════════════════');
const FORMS = [
  'src/pages/catalog/[category]/[brand]/[model].astro',
  'src/pages/cart.astro',
];
const DANGER = [
  { re:/window\.open\s*\(/,  name:'window.open() (открывает новую вкладку!)' },
  { re:/navigator\.clipboard/,name:'navigator.clipboard (буфер обмена!)' },
  { re:/MAX_URL|max\.ru\/u\//,name:'MAX_URL ссылка на переход' },
  { re:/sendMax\s*\(/,       name:'sendMax() — старая функция отправки' },
];
let fBad = 0;
for (const rel of FORMS) {
  const fp = join(ROOT, rel);
  if (!existsSync(fp)) { println('   ❌ ФАЙЛ НЕ НАЙДЕН: '+rel); fBad++; continue; }
  const txt = readFileSync(fp, 'utf8');
  let had = false;
  for (const {re,name} of DANGER) {
    if (re.test(txt)) {
      const ln = txt.split('\n').findIndex(l => re.test(l)) + 1;
      println('   ❌ '+rel+' строка '+ln+' → '+name);
      had = true; fBad++;
    }
  }
  if (!had) println('   ✅ '+rel+' — БЕЗ ОПАСНЫХ ОПЕРАЦИЙ (только fetch PHP API)');
}
println('');
if (fBad === 0) println('   ✅ ВСЕ ФОРМЫ БЕЗ ПЕРЕХОДОВ В MAX И БЕЗ БУФЕРА ОБМЕНА.');

println('\n═══════════════════════════════════════════════════════════');
println('  ФАЙЛЫ КОМПОНЕНТОВ / УТИЛИТ (реальный список)');
println('═══════════════════════════════════════════════════════════');
for (const [rel, label] of [['src/layouts', 'Layouts'],['src/components','Components'],['src/utils','Utils .ts'],['src/data technique','Data JSON technique/'],['src/pages','Pages .astro']]) {
  let dir;
  if (rel === 'src/data technique') dir = join(ROOT, 'src','data','technique');
  else dir = join(ROOT, rel);
  if (!existsSync(dir)) { println('   ❌ '+label+' нет директории'); continue; }
  const items = readdirSync(dir).sort();
  println('');
  println('   📁 '+label+' ('+rel+') → '+items.length+' файлов:');
  for (const it of items) println('     • '+it);
}

println('\n\n🏁 ИТОГО:');
println('   📦 Товаров в JSON: '+totalProducts);
println('   📄 Товарных страниц в dist: '+actualModels+' → '+(totalProducts===actualModels?'✅ 100%':'❌ НЕ СОВПАДАЕТ'));
println('   🐘 PHP 5.6 безопасность: '+(phpBad===0?'✅ ВСЁ ХОРОШО':'❌ ЕСТЬ ОШИБКИ'));
println('   🛒 Формы без MAX/буфера: '+(fBad===0?'✅ ВСЁ ХОРОШО':'❌ ЕСТЬ ОПАСНОСТИ'));
