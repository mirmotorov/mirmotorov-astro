// scripts/deploy-smart.mjs — Быстрая умная выгрузка (4 режима) через ZIP + серверную распаковку api/deploy.php
import { Client } from 'basic-ftp';
import { execFileSync } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { getDeployConfig, PROJECT_ROOT } from './deploy-config.mjs';

const DIST_DIR = path.join(PROJECT_ROOT, 'dist');
const MANIFEST_PATH = path.join(PROJECT_ROOT, '.deploy-manifest.json');

const MODE_LABELS = {
  pages: '1 — Общие страницы (главная, о нас, сервис, доставка, баннеры, стили)',
  technique: '2 — Техника (каталог техники, характеристики, фото, поиск)',
  parts: '3 — Запчасти, аксессуары, масла (остатки, прайс, новые/изменённые фото, YML)',
  full: '4 — Полная перезапись всего сайта',
};

const GENERAL_ROOT_FILES = new Set([
  '.htaccess',
  'index.html',
  '404.html',
  'robots.txt',
  'llms.txt',
  'favicon.ico',
  'favicon.svg',
  'placeholder.jpg',
  'search-index.json',
]);

const GENERAL_DIRS = new Set([
  'about',
  'aboutus',
  'cart',
  'credit',
  'dostavka-i-oplata',
  'leasing',
  'paper',
  'policy',
  'promos',
  'search',
  'service',
  'tuning',
]);

const PARTS_ALWAYS_REFRESH_DIRS = new Set([
  'accessories',
  'catalog-aksessuary',
  'odezhda-i-ehkipirovka',
]);

const PARTS_ROOT_FILES = new Set([
  'index.html',
  'search-index.json',
  'yandex-market.xml',
]);

function parseMode() {
  for (const arg of process.argv.slice(2)) {
    if (arg.startsWith('--mode=')) {
      return arg.slice('--mode='.length).trim().toLowerCase();
    }
  }
  return 'pages';
}

function walkFiles(dir, baseDir = dir) {
  const results = [];
  if (!fs.existsSync(dir)) return results;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const absPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...walkFiles(absPath, baseDir));
    } else if (entry.isFile()) {
      const relPath = path.relative(baseDir, absPath).replace(/\\/g, '/');
      results.push({ absPath, relPath });
    }
  }
  return results;
}

function sha256File(filePath) {
  const hash = crypto.createHash('sha256');
  const buf = fs.readFileSync(filePath);
  hash.update(buf);
  return hash.digest('hex');
}

function loadManifest() {
  if (!fs.existsSync(MANIFEST_PATH)) return {};
  try {
    return JSON.parse(fs.readFileSync(MANIFEST_PATH, 'utf8'));
  } catch {
    return {};
  }
}

function saveManifest(manifest) {
  fs.writeFileSync(MANIFEST_PATH, JSON.stringify(manifest, null, 2), 'utf8');
}

function selectFilesForMode(mode, allFiles) {
  const selected = [];

  for (const file of allFiles) {
    const rel = file.relPath;
    const top = rel.includes('/') ? rel.slice(0, rel.indexOf('/')) : '';

    if (mode === 'full') {
      selected.push({ ...file, force: true });
      continue;
    }

    // Скрипты и карты API синхронизируем по хэшу при необходимости
    if (top === 'api') {
      selected.push({ ...file, force: false });
      continue;
    }

    if (mode === 'pages') {
      if (!top && (GENERAL_ROOT_FILES.has(rel) || /^sitemap.*\.xml$/i.test(rel) || /^yandex_[a-f0-9]+\.html$/i.test(rel))) {
        selected.push({ ...file, force: true });
      } else if (GENERAL_DIRS.has(top)) {
        selected.push({ ...file, force: true });
      } else if (top === '_astro') {
        selected.push({ ...file, force: false });
      } else if (top === 'images' && !rel.startsWith('images/parts/')) {
        selected.push({ ...file, force: false });
      }
      continue;
    }

    if (mode === 'technique') {
      if (top === 'catalog') {
        selected.push({ ...file, force: true });
      } else if (rel === 'index.html' || rel === 'search-index.json' || rel === 'search/index.html' || (!top && /^sitemap.*\.xml$/i.test(rel))) {
        selected.push({ ...file, force: true });
      } else if (top === '_astro') {
        selected.push({ ...file, force: false });
      } else if (top === 'images' && !rel.startsWith('images/parts/')) {
        selected.push({ ...file, force: false });
      }
      continue;
    }

    if (mode === 'parts') {
      if (!top && (PARTS_ROOT_FILES.has(rel) || /^sitemap.*\.xml$/i.test(rel))) {
        selected.push({ ...file, force: true });
      } else if (rel === 'parts/index.html' || rel === 'search/index.html') {
        selected.push({ ...file, force: true });
      } else if (PARTS_ALWAYS_REFRESH_DIRS.has(top)) {
        selected.push({ ...file, force: true });
      } else if (top === 'parts') {
        selected.push({ ...file, force: false });
      } else if (rel.startsWith('images/parts/')) {
        selected.push({ ...file, force: false });
      } else if (top === '_astro') {
        selected.push({ ...file, force: false });
      }
      continue;
    }
  }

  return selected;
}

async function connectFtp(ftpConfig, remoteDir) {
  const client = new Client();
  client.ftp.timeout = 120000;
  client.ftp.verbose = false;
  await client.access(ftpConfig);
  await client.ensureDir(remoteDir);
  await client.cd(remoteDir);
  return client;
}

async function uploadWithRetry(ftpConfig, remoteDir, localPath, remoteName, retries = 4) {
  for (let attempt = 1; attempt <= retries; attempt++) {
    let client;
    try {
      client = await connectFtp(ftpConfig, remoteDir);
      await client.uploadFrom(localPath, remoteName);
      return;
    } catch (err) {
      console.warn(`  ⚠️ Ошибка FTP (${remoteName}, попытка ${attempt}/${retries}): ${err.message}`);
      if (attempt >= retries) throw err;
      await new Promise((r) => setTimeout(r, 2500));
    } finally {
      try {
        client?.close();
      } catch {}
    }
  }
}

async function ensureDeployEndpoint(ftpConfig, remoteDir) {
  const apiFiles = ['deploy.php', 'deploy-secret.php'];
  const client = await connectFtp(ftpConfig, `${remoteDir}/api`);
  try {
    for (const f of apiFiles) {
      const lp = path.join(DIST_DIR, 'api', f);
      if (fs.existsSync(lp)) {
        await client.uploadFrom(lp, f);
        console.log(`  ✓ Обновлён /api/${f}`);
      }
    }
  } finally {
    try {
      client.close();
    } catch {}
  }
}

async function triggerRemoteUnzip(deployUrl, deployToken) {
  const sep = deployUrl.includes('?') ? '&' : '?';
  const url = `${deployUrl}${sep}token=${encodeURIComponent(deployToken)}`;
  const res = await fetch(url, { method: 'GET', signal: AbortSignal.timeout(310000) });
  const text = await res.text();
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    throw new Error(`Некорректный ответ deploy.php (HTTP ${res.status}): ${text.slice(0, 300)}`);
  }
  if (!res.ok || json.error) {
    const err = new Error(`Ошибка распаковки (HTTP ${res.status}): ${json.error || text}`);
    err.status = res.status;
    throw err;
  }
  return json;
}

async function main() {
  const mode = parseMode();
  if (!MODE_LABELS[mode]) {
    console.error(`❌ Неизвестный режим: "${mode}". Допустимые: pages, technique, parts, full.`);
    process.exit(1);
  }

  if (!fs.existsSync(DIST_DIR)) {
    console.error('❌ Папка dist/ не найдена. Сначала выполните сборку (npm run build).');
    process.exit(1);
  }

  const config = getDeployConfig();
  if (!config.deployUrl || !config.deployToken) {
    console.error('❌ В .env не указаны DEPLOY_URL или DEPLOY_TOKEN для быстрой распаковки.');
    process.exit(1);
  }

  const startTime = Date.now();
  console.log(`\n🚀 РЕЖИМ ВЫГРУЗКИ: ${MODE_LABELS[mode]}`);
  console.log(`🌐 Сервер: ${config.ftp.host} (${config.remoteDir})`);
  console.log(`📦 Распаковка: ${config.deployUrl}\n`);

  console.log('🔍 Анализ файлов в dist/...');
  const allFiles = walkFiles(DIST_DIR);
  const candidates = selectFilesForMode(mode, allFiles);

  const manifest = mode === 'full' ? {} : loadManifest();
  const hasManifest = Object.keys(manifest).length > 0;
  if (!hasManifest && mode !== 'full') {
    console.log('ℹ️ Локальный кэш .deploy-manifest.json создаётся впервые — файлы этого раздела будут синхронизированы и запомнены для мгновенных последующих обновлений.');
  }

  const toUpload = [];
  const pendingHashes = {};

  for (const item of candidates) {
    const hash = sha256File(item.absPath);
    pendingHashes[item.relPath] = hash;
    if (item.force || manifest[item.relPath] !== hash) {
      toUpload.push({ absPath: item.absPath, relPath: item.relPath });
    }
  }

  if (toUpload.length === 0) {
    console.log('✅ Изменений не обнаружено — на сервере уже актуальная версия.');
    return;
  }

  console.log(`📊 Отобрано к выгрузке: ${toUpload.length} из ${candidates.length} файлов раздела.`);

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'mm24-deploy-'));
  try {
    if (mode === 'parts' || mode === 'full') {
      const distPartsDir = path.join(DIST_DIR, 'parts');
      if (fs.existsSync(distPartsDir)) {
        const keepMap = {};
        for (const ent of fs.readdirSync(distPartsDir, { withFileTypes: true })) {
          if (ent.isDirectory()) keepMap[ent.name] = 1;
        }
        const pruneFile = path.join(tmpDir, '_prune_parts.json');
        fs.writeFileSync(pruneFile, JSON.stringify(keepMap), 'utf8');
        toUpload.push({ absPath: pruneFile, relPath: '_prune_parts.json' });
      }
    }

    const listPath = path.join(tmpDir, 'files.json');
    fs.writeFileSync(listPath, JSON.stringify(toUpload), 'utf8');

    const pyScript = path.join(PROJECT_ROOT, 'scripts', 'make_zip_chunks.py');
    const metaPath = execFileSync('python', [pyScript, listPath, tmpDir], {
      encoding: 'utf8',
    }).trim();

    const chunks = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
    console.log(`🗜️ Сформировано архивов для загрузки: ${chunks.length}\n`);

    let totalExtracted = 0;
    let endpointChecked = false;

    for (let i = 0; i < chunks.length; i++) {
      const ch = chunks[i];
      const zipMb = (ch.zipSize / (1024 * 1024)).toFixed(2);
      console.log(`⬆️ [${i + 1}/${chunks.length}] Загрузка deploy_package.zip (${ch.relPaths.length} файлов, ${zipMb} МБ)...`);
      await uploadWithRetry(config.ftp, config.remoteDir, ch.zipPath, 'deploy_package.zip');

      console.log(`📂 [${i + 1}/${chunks.length}] Распаковка на сервере...`);
      let unzipRes;
      try {
        unzipRes = await triggerRemoteUnzip(config.deployUrl, config.deployToken);
      } catch (err) {
        if (!endpointChecked && (err.status === 403 || err.status === 404)) {
          endpointChecked = true;
          console.log('🔧 Обновляю серверный скрипт /api/deploy.php и повторяю распаковку...');
          await ensureDeployEndpoint(config.ftp, config.remoteDir);
          unzipRes = await triggerRemoteUnzip(config.deployUrl, config.deployToken);
        } else {
          throw err;
        }
      }

      totalExtracted += Number(unzipRes.files_extracted || ch.relPaths.length);
      console.log(`  ✅ Распаковано файлов: ${unzipRes.files_extracted || ch.relPaths.length}`);

      // Фиксируем успешный чанк в манифест сразу после распаковки
      for (const rel of ch.relPaths) {
        if (pendingHashes[rel]) {
          manifest[rel] = pendingHashes[rel];
        }
      }
      saveManifest(manifest);
    }

    const sec = ((Date.now() - startTime) / 1000).toFixed(1);
    console.log(`\n🎉 ВЫГРУЗКА УСПЕШНО ЗАВЕРШЕНА за ${sec} сек!`);
    console.log(`✅ Обновлено на сервере: ${totalExtracted} файлов.`);
  } finally {
    try {
      fs.rmSync(tmpDir, { recursive: true, force: true });
    } catch {}
  }
}

main().catch((err) => {
  console.error('\n❌ ОШИБКА БЫСТРОЙ ВЫГРУЗКИ:', err.message);
  process.exit(1);
});

