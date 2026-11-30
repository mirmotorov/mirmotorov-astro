// src/utils/cart-store.ts
// Корзина в localStorage — SSG Astro (без backend) = только клиент.

export interface CartItem {
  id: string;             // уникальный ключ = brandSlug/modelSlug или article
  modelSlug?: string;
  brandSlug?: string;
  categorySlug?: string;   // mainCatSlug для ссылки
  title: string;
  price: number;          // 0 если цена не указана
  quantity: number;
  maxQuantity?: number;
  article?: string;
  photo?: string;         // относительный путь или url
  url?: string;
}

const CART_KEY = 'mm24_cart_v1';
const MAX_CONTACT_URL = 'https://max.ru/u/f9LHodD0cOJwxjTwFjiYGmw-7-IKUHrY51ckflv-5ztQpp_hbzETMyTMJIo';

export const MAX_URL = MAX_CONTACT_URL;

function read(): CartItem[] {
  try {
    if (typeof window === 'undefined') return [];
    const raw = window.localStorage.getItem(CART_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function write(items: CartItem[]) {
  try {
    if (typeof window === 'undefined') return;
    window.localStorage.setItem(CART_KEY, JSON.stringify(items));
    window.dispatchEvent(new CustomEvent('mm24:cart-change', { detail: { items, count: countItems(items), total: calcTotal(items) } }));
  } catch {}
}

export function countItems(items: CartItem[]): number {
  return items.reduce((s, it) => s + (it.quantity || 0), 0);
}

export function calcTotal(items: CartItem[]): number {
  return items.reduce((s, it) => s + (it.price || 0) * (it.quantity || 0), 0);
}

export function getCart(): CartItem[] {
  return read();
}

export function addToCart(item: Omit<CartItem, 'quantity'> & { quantity?: number }): CartItem[] {
  const items = read();
  const qty = item.quantity || 1;
  const idx = items.findIndex((x) => x.id === item.id);
  if (idx >= 0) {
    items[idx].quantity += qty;
  } else {
    items.push({ ...item, quantity: qty });
  }
  write(items);
  return items;
}

export function removeFromCart(id: string): CartItem[] {
  const items = read().filter((x) => x.id !== id);
  write(items);
  return items;
}

export function updateQuantity(id: string, qty: number): CartItem[] {
  const items = read();
  const idx = items.findIndex((x) => x.id === id);
  if (idx < 0) return items;
  if (qty <= 0) {
    items.splice(idx, 1);
  } else {
    items[idx].quantity = Math.max(1, Math.floor(qty));
  }
  write(items);
  return items;
}

export function clearCart(): CartItem[] {
  write([]);
  return [];
}

// ====== СООБЩЕНИЕ ДЛЯ MAX МЕНЕДЖЕРА ======

function fmtRur(n: number): string {
  if (n <= 0) return 'Цена уточняется';
  return n.toLocaleString('ru-RU') + ' ₽';
}

export function buildBookingMessage(opts: {
  type: 'book' | 'cart';
  fio: string;
  phone: string;
  item?: CartItem;
  items?: CartItem[];
  comment?: string;
}): string {
  const lines: string[] = [];
  const ts = new Date();
  const pad = (n: number) => String(n).padStart(2, '0');
  const dateStr = `${pad(ts.getDate())}.${pad(ts.getMonth() + 1)}.${ts.getFullYear()} ${pad(ts.getHours())}:${pad(ts.getMinutes())}`;

  if (opts.type === 'book') {
    lines.push('🔴 НОВАЯ ЗАЯВКА: БРОНИРОВАНИЕ ТОВАРА');
    lines.push('');
    lines.push('📅 Дата/время: ' + dateStr);
    lines.push('👤 ФИО: ' + (opts.fio || 'не указано'));
    lines.push('📞 Телефон: ' + (opts.phone || 'не указан'));
    lines.push('');
    lines.push('🛒 ТОВАР:');
    if (opts.item) {
      lines.push('  • ' + opts.item.title);
      if (opts.item.article) lines.push('  • Артикул: ' + opts.item.article);
      lines.push('  • Цена: ' + fmtRur(opts.item.price));
    }
  } else {
    const its = opts.items || [];
    const total = calcTotal(its);
    lines.push('🔴 НОВАЯ ЗАЯВКА: ОФОРМЛЕНИЕ КОРЗИНЫ');
    lines.push('');
    lines.push('📅 Дата/время: ' + dateStr);
    lines.push('👤 ФИО: ' + (opts.fio || 'не указано'));
    lines.push('📞 Телефон: ' + (opts.phone || 'не указан'));
    lines.push('');
    lines.push(`🛒 ТОВАРОВ В КОРЗИНЕ: ${countItems(its)} шт.`);
    lines.push('');
    its.forEach((it, i) => {
      lines.push(`${i + 1}. ${it.title}`);
      if (it.article) lines.push('    Артикул: ' + it.article);
      lines.push('    Кол-во: ' + it.quantity + ' шт. × ' + fmtRur(it.price));
      const sum = (it.price || 0) * it.quantity;
      if (sum > 0) lines.push('    Сумма: ' + fmtRur(sum));
      lines.push('');
    });
    lines.push('💰 ИТОГО: ' + fmtRur(total));
  }
  if (opts.comment) {
    lines.push('');
    lines.push('📝 Комментарий клиента:');
    lines.push(opts.comment);
  }
  return lines.join('\n');
}

// ====== ОТПРАВКА В MAX (обходной путь для статики: копируем в буфер + открываем MAX) ======
export async function sendToMax(message: string): Promise<{ ok: boolean; copied: boolean }> {
  let copied = false;
  try {
    if (typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(message);
      copied = true;
    }
  } catch {}
  try {
    if (typeof window !== 'undefined') {
      window.open(MAX_CONTACT_URL, '_blank', 'noopener,noreferrer');
    }
  } catch {}
  return { ok: true, copied };
}
