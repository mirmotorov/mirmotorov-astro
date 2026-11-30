// src/utils/urls.ts
// Helper для внутренних ссылок сайта — добавляет BASE_URL (astro.config base:) и
// гарантирует trailing slash (или нет — зависит от astro.config).
//
// ВАЖНО:
// На GitHub Pages base='/mirmotorov-astro/' → u('/catalog') → '/mirmotorov-astro/catalog/'
// На основном домене (base='/' или без base) → u('/catalog') → '/catalog/' или '/catalog'
// Внешние / mailto / tel / hash возвращаются как есть.

// Получаем BASE_URL из import.meta.env — работает В .ts ФАЙЛАХ В Astro SSG!
// (РЕФЕРЕНС: https://docs.astro.build/en/guides/environment-variables/#default-environment-variables)
const BASE_URL_RAW: string =
  (typeof import.meta !== 'undefined' && import.meta?.env?.BASE_URL as string) ||
  // Fallback для runtime где import.meta может быть не определён (SSR edge)
  '/';

function normBase(raw: string): string {
  const r = (raw || '').trim();
  if (!r || r === '/') return '';
  return r.endsWith('/') ? r.slice(0, -1) : r;
}

const B = normBase(BASE_URL_RAW);

export interface UrlOptions {
  trailingSlash?: boolean | undefined;
}

/**
 * @param rawPath Внутренний путь '/catalog' или '/catalog/kvadrocikly'
 * @param options Опции (trailingSlash: undefined => default astro config trailingSlash)
 */
export function u(rawPath: string | undefined | null, options?: UrlOptions): string {
  if (rawPath === undefined || rawPath === null) return B ? B + '/' : '/';
  const p = String(rawPath).trim();

  // Внешние / особые ссылки — возвращаем как есть
  if (!p) return B ? B + '/' : '/';
  if (p.startsWith('http:') || p.startsWith('https:') ||
      p.startsWith('//') || p.startsWith('mailto:') || p.startsWith('tel:') ||
      p.startsWith('javascript:') || p.startsWith('data:') || p.startsWith('#')) {
    return p;
  }

  // Главная
  if (p === '/' || p === '') return B ? B + '/' : '/';

  const [pathPart, queryPart] = p.split(/(?=[?#])/, 2) as [string, string?];
  let normalized = pathPart.startsWith('/') ? pathPart : '/' + pathPart;

  // Trailing slash: если options.trailingSlash явно false → убираем; если true → добавляем; иначе astro.config ignore => не трогаем
  if (options?.trailingSlash === true) {
    if (!normalized.endsWith('/')) normalized += '/';
  } else if (options?.trailingSlash === false) {
    while (normalized.length > 1 && normalized.endsWith('/')) normalized = normalized.slice(0, -1);
  }
  // astro.config сейчас: trailingSlash: ignore => не трогаем

  const full = B + normalized;
  return queryPart ? full + queryPart : full;
}

export const to = u;
export const buildUrl = u;
export default u;
