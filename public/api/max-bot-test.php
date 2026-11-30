<?php
/**
 * max-bot-test.php — Одноразовый тест MAX Bot API
 * Совместимо с PHP 5.6+. После проверки — УДАЛИ ФАЙЛ!
 *
 * ИНСТРУКЦИЯ:
 *  1. Открой MAX → поищи @MasterBot → команда /newbot
 *  2. Создай бот: ник (заканчивается на _bot), имя («Мир Моторов Заявки»)
 *  3. Скопируй TOKEN (формат: 1234567890:AAHBOweik9ai9aiL_some...)
 *  4. ДОБАВЬ ЭТОГО БОТА В СВОЙ ЧАТ MAX (или «Сохранённые / Мне»)
 *  5. Напиши этому боту ЛЮБОЕ СООБЩЕНИЕ в чате (чтобы появился chat_id)
 *  6. Заполни ↓↓↓ TOKEN и CHAT_ID ниже (если не знаешь CHAT_ID — сначала запусти с заполненным TOKEN, скрипт выведет последние chat_id)
 *  7. Открой: https://aodes-krasnoyarsk.ru/api/max-bot-test.php
 */
header('Content-Type: text/plain; charset=UTF-8');

/* =========================== ЗАПОЛНИ ЭТИ ДВА ПОЛЯ =========================== */
define('MAX_BOT_TOKEN',   'f9LHodD0cOIpaPWLXs01Hu_3o-A6ErKMHNzTUvca47cbM9gz5xVej9TrRS5vD0ZuvmLcATjqReVsJmp1Kd7Q');   // ✅ Токен вставлен (MAX для бизнеса, «Мир моторов - заявки»)
define('MAX_BOT_CHAT_ID', '');   // ← потом впиши свой CHAT_ID (скрипт сам его найдёт ниже!)
/* ============================================================================= */

define('MAX_API', 'https://platform-api2.max.ru');

echo "======================================================\n";
echo " MAX BOT API TEST\n";
echo "======================================================\n";
echo " Token set:   ".(MAX_BOT_TOKEN ? '✅ '.mb_substr(MAX_BOT_TOKEN,0,8).'...' : '❌ пустой')."\n";
echo " Chat ID set: ".(MAX_BOT_CHAT_ID ? '✅ '.MAX_BOT_CHAT_ID : '❌ пустой')."\n\n";

if (!MAX_BOT_TOKEN) {
  echo "❌ СНАЧАЛА ВПИШИ MAX_BOT_TOKEN (получи у @MasterBot в MAX через /newbot)\n";
  exit(1);
}

/* ---------------- 1) Проверка бота (GET /me) ---------------- */
echo "[1] ПРОВЕРКА АВТОРИЗАЦИИ /me...\n";
$resp = mm_max_curl('GET', '/me');
echo "   HTTP: {$resp['http']} | Body: ".mb_substr($resp['body'],0,300)."\n\n";
if ($resp['http'] < 200 || $resp['http'] > 299) {
  echo "❌ Токен неверный! Проверь ещё раз у @MasterBot\n";
  exit(1);
}
echo "✅ Бот авторизован!\n\n";

/* ---------------- 2) Пытаемся узнать CHAT_ID (АВТО-ОТПРАВКА ТЕСТА ВО ВСЕ ID!) ---------------- */
if (!MAX_BOT_CHAT_ID) {
  echo "[2] CHAT_ID ПУСТОЙ. Авто-определение...\n\n";

  $upd = mm_max_curl('GET', '/updates?limit=20');
  echo "   HTTP /updates: {$upd['http']}\n\n";

  $ids = mm_extract_chat_ids($upd['body']);
  if (empty($ids)) {
    echo "⚠️  Пока в истории бота НИКАКИХ сообщений нет — НЕЧЕГО ИЗВЛЕЧЬ!\n";
    echo "👉 СДЕЛАЙ ЭТО СЕЙЧАС:\n";
    echo "   1) Зайди в MAX Messenger\n";
    echo "   2) Поиск → «Мир моторов - заявки» (твой бот)\n";
    echo "   3) Напиши ему любое сообщение: «привет, ищу chat id»\n";
    echo "   4) Жди 10 секунд\n";
    echo "   5) Вернись сюда и НАЖМИ ОБНОВИТЬ (F5)!\n\n";
    echo "После этого скрипт найдёт твой chat id и сам отправит на него тест.\n";
    exit(0);
  }

  echo "✅ НАЙДЕНЫ ВОЗМОЖНЫЕ CHAT_ID (всего: ".count($ids)."):\n";
  foreach ($ids as $cid) echo "   → $cid\n";
  echo "\n";

  echo "-----------------------------------------------------------\n";
  echo " 🚀 АВТО-ОТПРАВКА ТЕСТОВОГО СООБЩЕНИЯ НА КАЖДЫЙ ID...\n";
  echo "-----------------------------------------------------------\n\n";
  $foundMyId = null;
  foreach ($ids as $cid) {
    $payload = json_encode(array(
      'chat_id' => $cid,
      'text'    => "✅ MAX БОТ — ТВОЙ CHAT_ID:\n\n".
                  "Если ты это видишь в MAX — ЭТОТ ID — ТВОЙ CHAT_ID:\n".
                  "CHAT_ID = $cid\n\n".
                  "👉 Чтобы бот нашёл тебя, пришли мне ЭТУ ЦИФРУ (ТОЛЬКО ЦИФРЫ) в чат с программисту!\n".
                  "Время: ".date('d.m.Y H:i:s')."\n".
                  "Бот: Мир моторов - заявки"
    ));
    $send = mm_max_curl('POST', '/messages', $payload);
    $code = $send['http'];
    if ($code >= 200 && $code <= 299) {
      echo "   ✅ [$cid] ОТПРАВЛЕНО (HTTP $code) — ЭТО ВОЗМОЖНО ТВОЙ ID!\n";
      $foundMyId = $cid;
    } else {
      echo "   ❌ [$cid] ОШИБКА HTTP $code: ".mb_substr($send['body'],0,200)."\n";
    }
  }
  echo "\n";

  echo "🎉 ЕСЛИ ТЫ ВИДИШЬ В MAX СООБЩЕНИЕ «ТВОЙ CHAT_ID: ...» —\n";
  if ($foundMyId) {
    echo "   → СКОПИРУЙ ЭТУ ЦИФРУ ИЗ ТЕБЯ CHAT_ID:\n";
    echo "   👉  CHAT_ID = $foundMyId\n\n";
  } else {
    echo "   НИ ОДИН НЕ ОТПРАВИЛСЯ. ПОПРОБУЙ ЕЩЁ РАЗ:\n";
    echo "   - Напиши БОТУ СНОВА «привет» + жди 10 сек → обнови страницу!\n\n";
  }
  echo "👉 Дальше: пришли мне ТОЛЬКО ЦИФРЫ CHAT_ID сюда в чат — я вставлю их в send-booking.php!\n";
  exit(0);
}

/* ---------------- 3) Отправляем тестовое сообщение ---------------- */
echo "[3] CHAT_ID = ".MAX_BOT_CHAT_ID." → ОТПРАВКА ТЕСТА...\n";
$testText = "✅ MAX БОТ РАБОТАЕТ!\n\n".
  "Если ты это видишь в MAX — значит бот настроен.\n".
  "Время: ".date('d.m.Y H:i:s')."\n".
  "Следующий шаг: впиши TOKEN и CHAT_ID в send-booking.php\n";
$payload = json_encode(array(
  'chat_id' => MAX_BOT_CHAT_ID,
  'text'    => $testText,
));
$send = mm_max_curl('POST', '/messages', $payload);
echo "   HTTP: {$send['http']} | Body: ".mb_substr($send['body'],0,500)."\n\n";

if ($send['http'] >= 200 && $send['http'] <= 299) {
  echo "🎉 ✅ УСПЕХ! Тестовое сообщение отправлено в MAX!\n\n";
  echo "👉 СЛЕДУЮЩИЙ ШАГ:\n";
  echo "   1) Открой файл send-booking.php\n";
  echo "   2) Найди строчки:\n";
  echo "      define('MAX_BOT_TOKEN',   '')\n";
  echo "      define('MAX_BOT_CHAT_ID', '')\n";
  echo "   3) Впиши туда свои значения ТОЧНО ТАК ЖЕ как здесь!\n";
  echo "   4) Сохрани → пересобери npm run build → перезалей dist/api/send-booking.php\n";
  echo "   5) УДАЛИ max-bot-test.php с хостинга!\n\n";
  echo "🎉 ПОСЛЕ ЭТОГО ВСЕ ЗАЯВКИ САЙТА БУДУТ ПРИХОДИТЬ К ТЕБЕ В MAX МГНОВЕННО!";
} else {
  echo "❌ Ошибка отправки!\n";
  echo "   Возможно CHAT_ID неверный, или бот не добавлен в чат.\n";
  echo "   Попробуй в MAX отправить боту ещё одно сообщение → обнови страницу,\n";
  echo "   проверь правильный CHAT_ID из шага 2.";
}

/* =========================================================
 *   УТИЛИТЫ
 * ========================================================= */
function mm_max_curl($method, $path, $post = null) {
  $ch = curl_init(MAX_API . $path);
  $headers = array(
    'Authorization: '.MAX_BOT_TOKEN,
    'Accept: application/json',
    'User-Agent: mm-max-bot-test/1.0',
  );
  $curlOpts = array(
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 15,
    CURLOPT_CONNECTTIMEOUT => 10,
    CURLOPT_FAILONERROR    => false,
    CURLOPT_SSL_VERIFYPEER => true,
    CURLOPT_SSL_VERIFYHOST => 2,
  );
  if ($method === 'POST') {
    $curlOpts[CURLOPT_POST] = true;
    if (is_string($post)) {
      $curlOpts[CURLOPT_POSTFIELDS] = $post;
      $headers[] = 'Content-Type: application/json';
    } else {
      $curlOpts[CURLOPT_POSTFIELDS] = $post;
    }
  }
  $curlOpts[CURLOPT_HTTPHEADER] = $headers;
  curl_setopt_array($ch, $curlOpts);
  $body = curl_exec($ch);
  $http = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
  $err  = curl_error($ch);
  curl_close($ch);
  return array('http' => $http, 'body' => $body, 'error' => $err);
}

function mmbt_get($arr, $key, $def = null) {
  if (is_array($arr) && isset($arr[$key])) { $v = $arr[$key]; return ($v === null) ? $def : $v; }
  return $def;
}
function mm_extract_chat_ids($jsonBody) {
  $data = @json_decode($jsonBody, true);
  $ids = array();
  if (!is_array($data)) return $ids;
  $msgs = mmbt_get($data, 'messages', mmbt_get($data, 'items', mmbt_get($data, 'updates', array())));
  if (is_array($msgs)) {
    foreach ($msgs as $m) {
      if (is_array($m)) {
        $chat  = mmbt_get($m, 'chat', array());
        $fpeer = mmbt_get($m, 'from_peer', array());
        $cid = mmbt_get($m, 'chat_id',
                 mmbt_get($chat, 'id',
                   mmbt_get($fpeer, 'id',
                     mmbt_get($m, 'peer_id', null))));
        if ($cid) $ids[] = (string)$cid;
      }
    }
  }
  return array_unique($ids);
}
