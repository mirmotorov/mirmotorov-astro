// src/utils/booking-client.ts — Единый клиентский обработчик отправки форм в /api/send-booking.php

export interface BindBookingOptions {
  formSelector: string;
  successSelector: string;
  errorSelector: string;
  productTitle: string | (() => string);
  commentPrefix?: string;
  onSuccess?: (form: HTMLFormElement) => void;
}

export function bindBookingForm(opts: BindBookingOptions): void {
  const form = document.querySelector<HTMLFormElement>(opts.formSelector);
  if (!form || form.dataset.mmBound === '1') return;
  form.dataset.mmBound = '1';

  const submitBtn = form.querySelector<HTMLButtonElement>('button[type="submit"]');
  const successEl = document.querySelector<HTMLElement>(opts.successSelector);
  const errorEl = document.querySelector<HTMLElement>(opts.errorSelector);
  const origBtnText = submitBtn ? submitBtn.textContent || 'Отправить' : 'Отправить';

  const showError = (msg: string) => {
    if (successEl) successEl.style.display = 'none';
    if (errorEl) {
      errorEl.textContent = msg;
      errorEl.style.display = 'block';
    }
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (successEl) successEl.style.display = 'none';
    if (errorEl) errorEl.style.display = 'none';

    const fd = new FormData(form);
    const fio = String(fd.get('fio') || fd.get('name') || '').trim();
    const phone = String(fd.get('phone') || '').trim();
    const userComment = String(fd.get('comment') || '').trim();
    const partInfo = String(fd.get('part_info') || '').trim();
    const website = String(fd.get('website') || '').trim();

    if (fio.length < 2) {
      showError('Пожалуйста, укажите имя (минимум 2 символа).');
      return;
    }
    if (phone.replace(/\D/g, '').length < 10) {
      showError('Введите корректный номер телефона (минимум 10 цифр).');
      return;
    }

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Отправляем заявку...';
    }

    const titleVal = typeof opts.productTitle === 'function'
      ? opts.productTitle()
      : (partInfo || opts.productTitle);

    const commentParts = [opts.commentPrefix || '', userComment].filter(Boolean);

    try {
      const resp = await fetch('/api/send-booking.php', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({
          type: 'book',
          fio,
          phone,
          website,
          comment: commentParts.join(' — ') || 'Заявка с сайта',
          productTitle: titleVal || 'Консультация / обратный звонок',
          productPrice: 0,
          productArticle: '',
        }),
      });

      const rawText = await resp.text();
      let json: any = null;
      try {
        json = JSON.parse(rawText);
      } catch {}

      if (json && json.ok) {
        if (successEl) successEl.style.display = 'block';
        form.reset();
        opts.onSuccess?.(form);
      } else {
        const errMsg = json && json.error ? String(json.error) : 'Не удалось отправить заявку.';
        showError(`Не удалось отправить (${errMsg}). Позвоните нам: +7 (391) 272-05-55`);
      }
    } catch {
      showError('Сетевая ошибка. Пожалуйста, позвоните нам: +7 (391) 272-05-55');
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = origBtnText;
      }
    }
  });
}
