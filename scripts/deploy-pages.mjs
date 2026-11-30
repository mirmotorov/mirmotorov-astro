// scripts/deploy-pages.mjs — Мгновенная выгрузка основных страниц сайта (15–30 секунд)
import { Client } from 'basic-ftp';
import path from 'node:path';
import fs from 'node:fs';
import { getDeployConfig, PROJECT_ROOT } from './deploy-config.mjs';

const LOCAL_DIST = path.join(PROJECT_ROOT, 'dist');
const { ftp: FTP_CONFIG, remoteDir: REMOTE_DIR } = getDeployConfig();

// Список ключевых страниц для мгновенного обновления
const PAGE_FOLDERS = [
  'service',
  'aboutus',
  'promos',
  'leasing',
  'credit',
  'dostavka-i-oplata',
  'parts', // главная страница раздела запчастей
  'catalog',
  'catalog-aksessuary',
  'accessories',
  'odezhda-i-ehkipirovka',
  'cart',
  'policy',
  'search',
  'tuning',
  'paper',
  'about',
];

async function main() {
  const startTime = Date.now();
  const client = new Client();
  client.ftp.timeout = 30000;
  client.ftp.verbose = false;

  try {
    console.log('🔌 Подключение к FTP:', FTP_CONFIG.host);
    await client.access(FTP_CONFIG);
    await client.ensureDir(REMOTE_DIR);
    await client.cd(REMOTE_DIR);
    console.log('✅ Подключено успешно.\n');

    let uploaded = 0;

    // 1. Корневые файлы
    const rootFiles = ['index.html', '404.html', 'robots.txt', 'placeholder.jpg', 'search-index.json'];
    console.log('📄 Выгрузка корневых файлов...');
    for (const f of rootFiles) {
      const localFile = path.join(LOCAL_DIST, f);
      if (fs.existsSync(localFile)) {
        await client.uploadFrom(localFile, f);
        uploaded++;
        console.log(`  ✓ ${f}`);
      }
    }

    // 2. Стили и скрипты _astro
    console.log('\n🎨 Выгрузка стилей и скриптов (_astro)...');
    const astroLocalDir = path.join(LOCAL_DIST, '_astro');
    if (fs.existsSync(astroLocalDir)) {
      await client.ensureDir(`${REMOTE_DIR}/_astro`);
      await client.cd(`${REMOTE_DIR}/_astro`);
      const astroRemoteList = await client.list();
      const remoteSizes = new Map(astroRemoteList.map(item => [item.name, item.size]));

      const astroFiles = fs.readdirSync(astroLocalDir);
      for (const af of astroFiles) {
        const lp = path.join(astroLocalDir, af);
        const stat = fs.statSync(lp);
        if (stat.isFile()) {
          if (remoteSizes.get(af) === stat.size) continue;
          await client.uploadFrom(lp, af);
          uploaded++;
          console.log(`  ✓ _astro/${af}`);
        }
      }
      await client.cd(REMOTE_DIR);
    }

    // 3. Основные страницы разделов
    console.log('\n📑 Выгрузка страниц разделов сайта...');
    for (const folder of PAGE_FOLDERS) {
      const pageFile = path.join(LOCAL_DIST, folder, 'index.html');
      if (fs.existsSync(pageFile)) {
        await client.ensureDir(`${REMOTE_DIR}/${folder}`);
        await client.uploadFrom(pageFile, `${REMOTE_DIR}/${folder}/index.html`);
        uploaded++;
        console.log(`  ✓ /${folder}/index.html`);
      }
    }

    // 4. Страницы каталога техники и брендов (300 страниц)
    console.log('\n🚜 Выгрузка страниц каталога техники и брендов...');
    const catalogDir = path.join(LOCAL_DIST, 'catalog');
    if (fs.existsSync(catalogDir)) {
      function getHtmlFiles(dir) {
        let results = [];
        const list = fs.readdirSync(dir);
        for (const file of list) {
          const fp = path.join(dir, file);
          const stat = fs.statSync(fp);
          if (stat.isDirectory()) {
            results = results.concat(getHtmlFiles(fp));
          } else if (file.endsWith('.html')) {
            results.push(fp);
          }
        }
        return results;
      }
      const catHtmls = getHtmlFiles(catalogDir);
      for (const ch of catHtmls) {
        const rel = path.relative(LOCAL_DIST, ch).replace(/\\/g, '/');
        const remoteTarget = `${REMOTE_DIR}/${rel}`;
        await client.ensureDir(path.posix.dirname(remoteTarget));
        await client.uploadFrom(ch, remoteTarget);
        uploaded++;
      }
      console.log(`  ✓ Выгружено страниц техники и брендов: ${catHtmls.length}`);
    }

    const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
    console.log(`\n🎉 СТРАНИЦЫ САЙТА УСПЕШНО ОБНОВЛЕНЫ НА ХОСТИНГЕ!`);
    console.log(`⏱️ Время: ${elapsed} сек.`);
    console.log(`✅ Загружено файлов: ${uploaded}`);
  } catch (err) {
    console.error('\n❌ Ошибка выгрузки:', err.message);
    process.exitCode = 1;
  } finally {
    client.close();
  }
}

main();
