/**
 * scripts/replace-urls-imports.mjs:
 * Заменить ВСЕ импорты _urls.astro → urls.ts во ВСЕХ src .astro файлах.
 */
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const ROOT = resolve(__dirname, '..');
const SRC = join(ROOT, 'src');

function walk(dir, list = []) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p, list);
    else if (f.endsWith('.astro')) list.push(p);
  }
  return list;
}

const FILES = walk(SRC);
let changed = 0;
let total = 0;

for (const file of FILES) {
  const src = readFileSync(file, 'utf8');
  if (!src.includes('_urls.astro')) continue;
  // ИЩЕМ ДВА ВИДА импорта:
  // import { u } from '../utils/_urls.astro';
  // import u from '../utils/_urls.astro';
  let out = src.replace(/(import\s*\{[^}]*\bu\b[^}]*\}\s*from\s*)(['"])([^'"]*)_urls\.astro\2/g, (m, prefix, q, path) => {
    return `${prefix}${q}${path}urls.ts${q}`;
  });
  out = out.replace(/(import\s+u\s+from\s*)(['"])([^'"]*)_urls\.astro\2/g, (m, prefix, q, path) => {
    return `${prefix}${q}${path}urls.ts${q}`;
  });
  if (out !== src) {
    writeFileSync(file, out, 'utf8');
    changed++;
  }
  total++;
}

console.log(`Найдено .astro: ${FILES.length}`);
console.log(`Файлов изменено: ${changed} из ${total}`);
console.log('DONE');
