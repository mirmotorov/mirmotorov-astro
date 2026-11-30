// scripts/deploy-config.mjs — Загрузка FTP и deploy настроек из .env (без хранения паролей в Git)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
export const PROJECT_ROOT = path.resolve(__dirname, '..');

export function loadEnvFile(envPath = path.join(PROJECT_ROOT, '.env')) {
  if (!fs.existsSync(envPath)) return;
  const raw = fs.readFileSync(envPath, 'utf8');
  for (const line of raw.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eqIdx = trimmed.indexOf('=');
    if (eqIdx === -1) continue;
    const key = trimmed.slice(0, eqIdx).trim();
    let val = trimmed.slice(eqIdx + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.slice(1, -1);
    }
    if (!(key in process.env)) {
      process.env[key] = val;
    }
  }
}

export function getDeployConfig() {
  loadEnvFile();

  const host = process.env.FTP_HOST || '';
  const port = Number(process.env.FTP_PORT || 21);
  const user = process.env.FTP_USER || '';
  const password = process.env.FTP_PASS || '';
  const remoteDir = process.env.FTP_REMOTE_DIR || '';
  const deployUrl = process.env.DEPLOY_URL || '';
  const deployToken = process.env.DEPLOY_TOKEN || '';

  const missing = [];
  if (!host) missing.push('FTP_HOST');
  if (!user) missing.push('FTP_USER');
  if (!password) missing.push('FTP_PASS');
  if (!remoteDir) missing.push('FTP_REMOTE_DIR');

  if (missing.length > 0) {
    throw new Error(
      `Не заданы настройки выгрузки (${missing.join(', ')}). Создайте файл .env на основе .env.example.`
    );
  }

  return {
    ftp: {
      host,
      port,
      user,
      password,
      secure: false,
      secureOptions: { rejectUnauthorized: false },
    },
    remoteDir,
    deployUrl,
    deployToken,
  };
}

