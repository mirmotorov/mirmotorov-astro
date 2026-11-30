// scripts/postbuild-copy-extra.mjs
// ============================================================
//  Post-build: копирует то, что Astro иногда теряет из public/
//   • public/api/*.php            →  dist/api/
//   • public/... (добавляй сюда что нужно)
// ============================================================
import { existsSync, mkdirSync, cpSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadEnvFile } from './deploy-config.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const ROOT = resolve(__dirname, '..');
const PUBLIC = join(ROOT, 'public');
const DIST = join(ROOT, 'dist');

function copyDir(src, dst) {
  if (!existsSync(src)) { console.log('  ! skip (not found):', src); return; }
  mkdirSync(dst, { recursive: true });
  for (const name of readdirSync(src)) {
    const s = join(src, name);
    const d = join(dst, name);
    const st = statSync(s);
    if (st.isDirectory()) copyDir(s, d);
    else { cpSync(s, d, { recursive: false }); console.log('  + copy:', s.replace(ROOT, '').slice(1), '→', d.replace(ROOT, '').slice(1)); }
  }
}

console.log('\n📦 [postbuild] Копирование дополнительных файлов в dist/...\n');

// 1) PHP API
copyDir(join(PUBLIC, 'api'), join(DIST, 'api'));

// 2) Локальные секреты для PHP API (из .env, не хранятся в Git)
loadEnvFile();
const phpEscape = (v) => String(v || '').replace(/\\/g, '\\\\').replace(/'/g, "\\'");

const deployToken = process.env.DEPLOY_TOKEN || '';
if (deployToken) {
  const secretPhpPath = join(DIST, 'api', 'deploy-secret.php');
  mkdirSync(dirname(secretPhpPath), { recursive: true });
  writeFileSync(secretPhpPath, `<?php\nreturn '${phpEscape(deployToken)}';\n`, 'utf8');
  console.log('  + write: dist/api/deploy-secret.php (из .env)');
}

const bookingSecrets = {
  maxBotToken: process.env.MAX_BOT_TOKEN || '',
  maxBotChatId: process.env.MAX_BOT_CHAT_ID || '',
  smtpUser: process.env.SMTP_USER || '',
  smtpPass: process.env.SMTP_PASS || '',
  fromEmail: process.env.BOOKING_FROM_EMAIL || process.env.SMTP_USER || '',
  toEmail: process.env.BOOKING_TO_EMAIL || process.env.SMTP_USER || '',
};
if (bookingSecrets.maxBotToken || bookingSecrets.smtpPass) {
  const bookingPhpPath = join(DIST, 'api', 'booking-secret.php');
  mkdirSync(dirname(bookingPhpPath), { recursive: true });
  const content = [
    '<?php',
    'return array(',
    `  'maxBotToken' => '${phpEscape(bookingSecrets.maxBotToken)}',`,
    `  'maxBotChatId' => '${phpEscape(bookingSecrets.maxBotChatId)}',`,
    `  'smtpUser' => '${phpEscape(bookingSecrets.smtpUser)}',`,
    `  'smtpPass' => '${phpEscape(bookingSecrets.smtpPass)}',`,
    `  'fromEmail' => '${phpEscape(bookingSecrets.fromEmail)}',`,
    `  'toEmail' => '${phpEscape(bookingSecrets.toEmail)}',`,
    ');',
    '',
  ].join('\n');
  writeFileSync(bookingPhpPath, content, 'utf8');
  console.log('  + write: dist/api/booking-secret.php (из .env)');
}

console.log('\n✅ [postbuild] Готово!\n');
