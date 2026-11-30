// scripts/ftp-deploy.mjs — Умная выгрузка на FTP с поддержкой быстрого режима и авто-переподключения
import { Client } from 'basic-ftp';
import path from 'node:path';
import fs from 'node:fs';
import { getDeployConfig, PROJECT_ROOT } from './deploy-config.mjs';

const LOCAL_DIST = path.join(PROJECT_ROOT, 'dist');
const { ftp: FTP_CONFIG, remoteDir: REMOTE_DIR } = getDeployConfig();

// Проверяем флаги запуска
const args = process.argv.slice(2);
const IS_FAST_MODE = args.includes('--fast') || args.includes('--quick');

let uploadedCount = 0;
let skippedCount = 0;
let totalBytesUploaded = 0;
let currentRemotePath = REMOTE_DIR;

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function connectClient(client) {
  client.ftp.timeout = 45000;
  client.ftp.verbose = false;
  await client.access(FTP_CONFIG);
  await client.ensureDir(REMOTE_DIR);
  await client.cd(REMOTE_DIR);
  currentRemotePath = REMOTE_DIR;
}

async function withRetry(client, actionFn, contextDesc = '', retries = 5) {
  for (let attempt = 1; attempt <= retries; attempt++) {
    try {
      return await actionFn();
    } catch (err) {
      console.warn(`\n  ⚠️ Обрыв FTP соединения при [${contextDesc}]: ${err.message}`);
      if (attempt >= retries) {
        throw err;
      }
      console.log(`  🔄 Переподключение к FTP (попытка ${attempt}/${retries})...`);
      await sleep(2500);
      try {
        client.close();
      } catch (_) {}
      try {
        await connectClient(client);
        console.log(`  ✅ Связь восстановлена! Продолжаем выгрузку.`);
      } catch (connErr) {
        console.warn(`  ❌ Ошибка переподключения: ${connErr.message}`);
      }
    }
  }
}

async function syncDirIncremental(client, localDir, remoteSub = '') {
  let localEntries = fs.readdirSync(localDir, { withFileTypes: true });

  // В быстром режиме пропускаем гигантские папки запчастей и картинок
  if (IS_FAST_MODE && !remoteSub) {
    localEntries = localEntries.filter(e => e.name !== 'parts' && e.name !== 'images');
  }

  // Приоритизация: файлы и важные папки (_astro, service, aboutus) обрабатываем ПЕРВЫМИ, а parts — в самом конце
  localEntries.sort((a, b) => {
    if (a.name === 'parts') return 1;
    if (b.name === 'parts') return -1;
    if (!a.isDirectory() && b.isDirectory()) return -1;
    if (a.isDirectory() && !b.isDirectory()) return 1;
    return a.name.localeCompare(b.name);
  });

  // Получаем список файлов и папок в текущей директории
  let remoteMap = new Map();
  await withRetry(client, async () => {
    try {
      const remoteList = await client.list();
      remoteMap.clear();
      for (const item of remoteList) {
        remoteMap.set(item.name, item);
      }
    } catch (err) {
      console.warn(`  ⚠️ Не удалось получить список для ${remoteSub || '/'}: ${err.message}`);
    }
  }, `list ${remoteSub || '/'}`);

  for (const entry of localEntries) {
    const localPath = path.join(localDir, entry.name);
    const displayPath = remoteSub ? `${remoteSub}/${entry.name}` : entry.name;

    if (entry.isDirectory()) {
      await withRetry(client, async () => {
        const remoteDirItem = remoteMap.get(entry.name);
        if (!remoteDirItem) {
          await client.ensureDir(entry.name);
        } else {
          await client.cd(entry.name);
        }
      }, `cd ${entry.name}`);

      await syncDirIncremental(client, localPath, displayPath);

      await withRetry(client, async () => {
        await client.cd('..');
      }, `cd ..`);
    } else if (entry.isFile()) {
      const stat = fs.statSync(localPath);
      const remoteItem = remoteMap.get(entry.name);

      // Пропуск файла одинакового размера
      if (remoteItem && remoteItem.size === stat.size) {
        skippedCount++;
        if (skippedCount % 500 === 0) {
          process.stdout.write(`  ⏩ Проверено и пропущено (без изменений): ${skippedCount} файлов...\r`);
        }
        continue;
      }

      // Загрузка измененного файла
      const sizeKb = Math.round(stat.size / 1024);
      uploadedCount++;
      totalBytesUploaded += stat.size;
      console.log(`  ⬆️ [${uploadedCount}] Загрузка: ${displayPath} (${sizeKb} КБ)`);

      await withRetry(client, async () => {
        await client.uploadFrom(localPath, entry.name);
      }, `upload ${displayPath}`);
    }
  }
}

async function main() {
  const startTime = Date.now();
  const client = new Client();

  try {
    console.log('🔌 Подключаемся к FTP:', FTP_CONFIG.host);
    await connectClient(client);
    console.log('✅ Подключено успешно.');

    if (IS_FAST_MODE) {
      console.log('\n⚡ РЕЖИМ: БЫСТРОЕ ОБНОВЛЕНИЕ СТРАНИЦ САЙТА');
      console.log('   (Обновляются: Главная, Сервис, О нас, Доставка, Акции, Лизинг, Кредит, стили _astro, шапка и подвал)');
      console.log('   (Папки запчастей и тяжелых картинок пропускаются для максимальной скорости)\n');
    } else {
      console.log('\n📦 РЕЖИМ: ПОЛНАЯ СИНХРОНИЗАЦИЯ ВСЕГО САЙТА');
      console.log('   (С авто-переподключением при обрывах связи)\n');
    }

    await syncDirIncremental(client, LOCAL_DIST, '');

    const durationSec = ((Date.now() - startTime) / 1000).toFixed(1);
    const totalMb = (totalBytesUploaded / (1024 * 1024)).toFixed(2);

    console.log(`\n🎉 СИНХРОНИЗАЦИЯ УСПЕШНО ЗАВЕРШЕНА!`);
    console.log(`⏱️ Время: ${durationSec} сек.`);
    console.log(`✅ Загружено / обновлено: ${uploadedCount} файлов (${totalMb} МБ)`);
    console.log(`⏩ Пропущено без изменений: ${skippedCount} файлов`);
  } catch (err) {
    console.error('\n❌ ОШИБКА ВЫГРУЗКИ FTP:', err.message);
    process.exitCode = 1;
  } finally {
    try {
      client.close();
    } catch (_) {}
  }
}

main();
