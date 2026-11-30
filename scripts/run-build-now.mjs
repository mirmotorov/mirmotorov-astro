// scripts/run-build-now.mjs  v2 (execSync)
import { execSync } from 'node:child_process';
import { existsSync, writeFileSync, mkdirSync, readdirSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const ROOT = resolve(__dirname, '..');
const LOG_FILE = join(ROOT, 'build-now-log.txt');

let log = '';
function println(s = '') { console.log(s); log += String(s) + '\n'; }
function flush() { writeFileSync(LOG_FILE, log, 'utf8'); }

println('=== BUILD START: ' + new Date().toLocaleString() + ' ===');
println('ROOT = ' + ROOT);
println('Node v' + process.version);
flush();

// Проверяем node_modules/astro
const astroPkg = join(ROOT, 'node_modules', 'astro', 'package.json');
println('\n=== Проверка зависимостей ===');
println('  astro в node_modules: ' + (existsSync(astroPkg) ? '✅ ДА' : '❌ НЕТ (запусти npm install!)'));
flush();

println('\n=== Запуск: astro build ===');
try {
  const t0 = Date.now();
  // Запускаем через shell
  const stdout = execSync('npx --no-install astro build', {
    cwd: ROOT,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
    maxBuffer: 100 * 1024 * 1024,
    timeout: 20 * 60 * 1000,
    windowsHide: true,
  });
  const t1 = Date.now();
  println('--- stdout build ---');
  println(stdout);
  println(`Build прошёл за ${((t1-t0)/1000).toFixed(1)} сек ✅`);
} catch(e) {
  println('❌ Build УПАЛ с ошибкой:');
  if (e.stdout) println('STDOUT: ' + e.stdout);
  if (e.stderr) println('STDERR: ' + e.stderr);
  println('Message: ' + e.message);
  flush();
  process.exit(1);
}
flush();

println('\n=== Запуск postbuild-copy-extra.mjs ===');
try {
  const out = execSync('node scripts/postbuild-copy-extra.mjs', {
    cwd: ROOT, encoding: 'utf8', stdio: ['ignore','pipe','pipe'],
    maxBuffer: 20*1024*1024, windowsHide: true,
  });
  println(out);
} catch(e) {
  println('❌ postbuild УПАЛ:');
  if (e.stdout) println(e.stdout);
  if (e.stderr) println(e.stderr);
}
flush();

// ===== Финальная проверка dist =====
println('\n=== 4) ИТОГОВАЯ ПРОВЕРКА dist/ ===');
function check(p, label) {
  const ok = existsSync(join(ROOT, p));
  println('  ' + (ok?'✅':'❌') + ' ' + label + '  [' + p + ']');
  return ok;
}
const d0 = check('dist',                    'Папка dist существует');
const d1 = check('dist/index.html',         'Главная страница index.html');
const d2 = check('dist/404.html',           '404.html');
const d3 = check('dist/robots.txt',         'robots.txt');
const d4 = check('dist/api',                'Папка dist/api/');
const d5 = check('dist/api/send-booking.php',         'send-booking.php');
const d6 = check('dist/api/max-debug-send.php',       'max-debug-send.php');
const d7 = check('dist/cart/index.html',    'cart/index.html');
const d8 = check('dist/about/index.html',   'about/index.html');

// Количество HTML файлов
let htmlCount = 0;
function countHtml(dir) {
  try {
    const items = readdirSync(dir);
    for (const n of items) {
      const fp = join(dir, n);
      const st = statSync(fp);
      if (st.isDirectory()) countHtml(fp);
      else if (n.endsWith('.html')) htmlCount++;
    }
  } catch(e) {}
}
if (d0) { countHtml(join(ROOT, 'dist')); }
println('  📄 Всего HTML-файлов в dist: ' + htmlCount + ' шт.');

// PHP файлы в dist/api
if (d4) {
  try {
    const { readdirSync } = await import('node:fs');
    const php = readdirSync(join(ROOT, 'dist', 'api')).filter(f=>f.endsWith('.php'));
    println('  🐘 PHP в dist/api/: ' + php.join(', '));
  } catch(e) {}
}

println('\n=== BUILD FINISHED: ' + new Date().toLocaleString() + ' ===');
flush();
console.log('\n✅ Лог: ' + LOG_FILE);
process.exit(0);
