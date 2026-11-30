/**
 * scripts/fix-missing-imports.mjs
 *
 * ФИКС: многие .astro файлы используют вызов u('/xxx') но НЕ ИМЕЮТ import { u } from urls.ts.
 * Скрипт:
 *   1. Находит ВСЕ src/**\/*.astro файлы
 *   2. Проверяет: упоминается ли u( в содержимом? (используется ли helper)
 *   3. Проверяет: есть ли import { ... u ... } из ...urls.ts (или _urls.astro)?
 *   4. Если нет — АВТОМАТИЧЕСКИ добавляет import в frontmatter.
 */
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { join, resolve, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const ROOT = resolve(__dirname, '..');
const SRC = join(ROOT, 'src');
const TARGET_MODULE_BASENAME = 'urls.ts'; // импортируем из urls.ts

function walk(dir, list = []) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p, list);
    else if (f.endsWith('.astro')) list.push(p);
  }
  return list;
}

function normPathForImport(file, targetFile) {
  const d = dirname(file);
  let rel = relative(d, targetFile);
  rel = rel.replace(/\\/g, '/');
  if (!rel.startsWith('.')) rel = './' + rel;
  if (rel.endsWith('.ts')) return rel;
  return rel;
}

const FILES = walk(SRC);
const TARGET_FILE = join(SRC, 'utils', 'urls.ts');
let fixed = 0;
let hasU = 0;

for (const file of FILES) {
  const src = readFileSync(file, 'utf8');
  // Ищем u( — или href={u(...)} или to={u(...)}
  if (!/\bu\s*\(/.test(src)) continue; // не использует u() — ПРОПУСКАЕМ
  hasU++;

  // Проверяем import urls.ts?
  const hasImport = new RegExp(`import\\s*(?:\\{[^}]*\\bu\\b[^}]*\\}|u)\\s*from\\s*["'][^"']*urls\\.ts["']`).test(src) ||
                     new RegExp(`import\\s*(?:\\{[^}]*\\bu\\b[^}]*\\}|u)\\s*from\\s*["'][^"']*_urls\\.astro["']`).test(src);
  if (hasImport) continue; // уже есть

  // ИДЁМ ДОБАВЛЯТЬ IMPORT
  // 1. Найти frontmatter opening --- и closing ---
  const fm = src.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!fm) {
    console.error('  ⚠️', file, '— нет frontmatter, невозможно добавить import.');
    continue;
  }
  const fmContent = fm[1];
  const importPath = normPathForImport(file, TARGET_FILE);
  const IMPORT_LINE = `import { u } from '${importPath}';`;
  // Вставить import. Лучше всего после последнего import, или если нет импортов — В КОНЕЦ fmContent.
  let newFm;
  const lastImportMatch = fmContent.match(/(import\s+(?:type\s+)?(?:\{[^}]*\}|\w+)\s+from\s*["'][^"']*["']\s*;?\s*\n)(?![\s\S]*import\s+(?:type\s+)?(?:\{[^}]*\}|\w+)\s+from)/);
  if (lastImportMatch) {
    newFm = fmContent.replace(lastImportMatch[0], lastImportMatch[1] + IMPORT_LINE + '\n');
  } else {
    // Добавить import в самый конец fmContent
    newFm = fmContent + (fmContent.endsWith('\n') ? '' : '\n') + IMPORT_LINE + '\n';
  }
  const newSrc = src.replace(fm[0], '---\n' + newFm + '---');
  writeFileSync(file, newSrc, 'utf8');
  fixed++;
  console.log('✅ FIX import added to:', relative(SRC, file));
}

console.log('\nИтог:');
console.log('  Всего .astro файлов:', FILES.length);
console.log('  Файлов, использующих u():', hasU);
console.log('  Исправлено (добавлен import):', fixed);
