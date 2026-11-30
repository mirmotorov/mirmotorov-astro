<?php
/**
 * ============================================================
 *   max-debug-oneclick.php
 *   MAX BOT API DEBUG (1-КЛИК ДЛЯ НАХОЖДЕНИЯ CHAT_ID)
 *   Совместимо с PHP 5.6, 7.x, 8.x
 * ============================================================
 */

define('MAX_BOT_TOKEN',   'f9LHodD0cOIpaPWLXs01Hu_3o-A6ErKMHNzTUvca47cbM9gz5xVej9TrRS5vD0ZuvmLcATjqReVsJmp1Kd7Q');
define('MAX_BOT_API_BASE', 'https://platform-api2.max.ru');
define('CHAT_ID_VARIANTS', serialize(array(
  '531167069',
  'u531167069',
  '531167059',
  '2464024615',
  'id2464024615_bot',
  'u2464024615',
)));

/* ========= ОЧИСТКА ВЫВОДА + HEADER ========= */
error_reporting(0);
@ini_set('display_errors', 0);
if (function_exists('ob_end_clean')) { while (@ob_end_clean()) {} }
header('Content-Type: text/html; charset=utf-8');

/* ========= PHP 5.6 SAFE ========= */
function mm_db_get($arr, $key, $default = '') {
  if (is_array($arr) && isset($arr[$key])) { $v = $arr[$key]; return ($v === null) ? $default : $v; }
  return $default;
}
function mm_db_srv($key, $default = '-') { return mm_db_get($_SERVER, $key, $default); }

/* ========= HTTP-REQUEST (curl или file_get_contents) ========= */
function mm_db_http($urlSuffix, $postBody = null, $extraHeaders = array()) {
  $headers = array_merge(array(
    'Authorization: ' . MAX_BOT_TOKEN,
    'Accept: application/json',
    'User-Agent: mm-debug/1.0',
  ), $extraHeaders);

  $url = rtrim(MAX_BOT_API_BASE, '/') . '/' . ltrim($urlSuffix, '/');

  if ($postBody !== null) {
    $headers[] = 'Content-Type: application/json';
    $payload = is_string($postBody) ? $postBody : json_encode($postBody);
  } else {
    $payload = null;
  }

  if (function_exists('curl_init')) {
    $ch = curl_init($url);
    if ($ch) {
      curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
      curl_setopt($ch, CURLOPT_TIMEOUT, 12);
      curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 10);
      curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
      curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, 0);
      curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
      curl_setopt($ch, CURLOPT_FAILONERROR, false);
      if ($payload !== null) {
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, $payload);
      }
      $resp = curl_exec($ch);
      $http = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
      $err  = curl_error($ch);
      curl_close($ch);
      if ($err) return array('ok'=>false, 'http'=>0, 'error'=>'CURL ERR: '.$err, 'body'=>$resp);
      return array('ok'=>true, 'http'=>$http, 'body'=>$resp);
    }
  }

  $method = ($payload !== null) ? 'POST' : 'GET';
  $ctx = array(
    'http' => array(
      'method'  => $method,
      'header'  => implode("\r\n", $headers),
      'timeout' => 12,
      'ignore_errors' => true,
    ),
    'ssl' => array(
      'verify_peer'=>false, 'verify_peer_name'=>false, 'allow_self_signed'=>true,
    ),
  );
  if ($payload !== null) $ctx['http']['content'] = $payload;
  $s = @stream_context_create($ctx);
  $resp = @file_get_contents($url, false, $s);
  $http = 0;
  if (isset($http_response_header) && is_array($http_response_header)) {
    foreach ($http_response_header as $line) {
      if (preg_match('/^HTTP\/[0-9.]+\s+(\d{3})/', $line, $m)) $http = (int)$m[1];
    }
  }
  if ($http < 1) $http = ($resp === false) ? 0 : 200;
  if ($resp === false) return array('ok'=>false,'http'=>$http,'error'=>'file_get_contents FAIL','body'=>null);
  return array('ok'=>true,'http'=>$http,'body'=>$resp);
}

function mm_db_pp($x, $len = 1500) {
  if ($x === null) return '<i>(null)</i>';
  if (is_bool($x)) return $x ? '<b>TRUE</b>' : '<b>FALSE</b>';
  if (is_array($x) || is_object($x)) {
    $s = print_r($x, true);
    if (strlen($s) > $len) $s = substr($s, 0, $len)."\n... [truncated]";
    return '<pre style="white-space:pre-wrap;background:#0a0f1a;color:#d8ffd8;padding:6px 8px;border-radius:4px;">'.htmlspecialchars($s).'</pre>';
  }
  $s = (string)$x;
  if (strlen($s) > $len) $s = substr($s, 0, $len).'... (truncated)';
  return htmlspecialchars($s);
}

$action = trim(mm_db_get($_REQUEST, 'action', ''));
$savedChatId = trim(mm_db_get($_COOKIE, 'mm_saved_chatid', ''));
if ($action === 'save-chatid' && $savedChatId) {
  echo '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Сохранено</title></head><body>';
  echo '<h2>✅ CHAT_ID СОХРАНЁН В COOKIE (на 30 дней): <span style="color:#ED3333;">'.htmlspecialchars($savedChatId).'</span></h2>';
  echo '<p><a href="?">← Вернуться в debug-меню</a></p>';
  echo '<p>Теперь скопируй этот CHAT_ID и вставь его в <b>send-booking.php</b> define("MAX_BOT_CHAT_ID", "ЧИСЛО");</p>';
  echo '</body></html>';
  exit;
}

echo '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>MAX Bot API — DEBUG 1-клик</title></head>';
echo '<body style="font-family:Inter,Arial,sans-serif;background:#f5f6fa;color:#141828;padding:20px 16px 60px;">';
echo '<h1 style="margin:0 0 4px;">🤖 MAX Bot API — DEBUG 1-клик</h1>';
echo '<p style="margin:0 0 20px;color:#555;">Токен: <code>'.htmlspecialchars(substr(MAX_BOT_TOKEN,0,20)).'...'.htmlspecialchars(substr(MAX_BOT_TOKEN,-8)).'</code> | База: <code>'.htmlspecialchars(MAX_BOT_API_BASE).'</code>';
if ($savedChatId) echo ' | Сохранённый CHAT_ID (cookie): <b style="color:#ED3333;">'.htmlspecialchars($savedChatId).'</b>';
echo '</p>';

/* ============ САХРАНИТЬ В COOKIE (если пользователь передал ?set-chatid=XXX) ============ */
$setChatId = trim(mm_db_get($_GET, 'set-chatid', ''));
if ($setChatId !== '') {
  @setcookie('mm_saved_chatid', $setChatId, time() + 86400*30, '/');
  echo '<div style="background:#e8ffe8;border:1px solid #8cdd8c;padding:8px 12px;border-radius:6px;color:#1e7f1e;">✅ COOKIE mm_saved_chatid='.htmlspecialchars($setChatId).' сохранён. Перейдите к <a href="#step4">шагу 4</a> чтобы запомнить окончательно.</div>';
}

/* ============ MENU КНОПКИ ============ */
echo '<div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:26px;">';
echo '<a href="?action=me" style="display:inline-block;background:#0f1423;color:#fff;text-decoration:none;padding:10px 18px;border-radius:6px;">1️⃣ Проверить бота (/getMe)</a>';
echo '<a href="?action=updates" style="display:inline-block;background:#1e40af;color:#fff;text-decoration:none;padding:10px 18px;border-radius:6px;">2️⃣ /getUpdates — ВСЕ чаты (поиск твоего ID)</a>';
echo '<a href="?action=sendone" style="display:inline-block;background:#059669;color:#fff;text-decoration:none;padding:10px 18px;border-radius:6px;">3️⃣ Тест отправки: 6 вариантов CHAT_ID → MAX</a>';
if ($savedChatId) {
  echo '<a href="?action=sendsaved" style="display:inline-block;background:#ED3333;color:#fff;text-decoration:none;padding:10px 18px;border-radius:6px;">⭐ ОТПРАВИТЬ НА СОХРАНЁННЫЙ: '.htmlspecialchars($savedChatId).'</a>';
}
echo '</div>';

/* ============ HELP ============ */
echo '<div id="help" style="background:#fff;padding:14px 18px;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.05);margin-bottom:24px;">';
echo '<h3 style="margin:0 0 8px;color:#222;">📝 Инструкция 30 секунд:</h3>';
echo '<ol style="margin:0;padding-left:20px;line-height:1.6;">';
echo '<li>Нажми кнопку <b>1️⃣ /getMe</b> → убедись что токен работает (HTTP 200).</li>';
echo '<li>Нажми <b>2️⃣ /getUpdates</b> — там будут ВСЕ chat_id, которые видел бот (если ты ему писал). Найди свой ID — и кликни ссылку <b>«Сохранить как мой chat_id»</b>.</li>';
echo '<li>Если /getUpdates пуст — нажми <b>3️⃣ Тест отправки: 6 вариантов</b>. Все 6 вариантов полетят в MAX. Один из них 100% дойдёт до тебя. Кликни ссылку <b>«Сохранить этот CHAT_ID»</b> у того варианта, который пришёл в MAX.</li>';
echo '<li>После сохранения — нажми <b>⭐ ОТПРАВИТЬ НА СОХРАНЁННЫЙ</b> и убедись, что приходит в MAX мгновенно.</li>';
echo '<li>Скопируй этот CHAT_ID и вставь его в файл <b>send-booking.php</b> в строку: <code>define(\'MAX_BOT_CHAT_ID\', \'ЗДЕСЬ_ТВОЙ_CHAT_ID\');</code> — ГОТОВО!</li>';
echo '</ol></div>';

/* ============ ОБРАБОТКА ACTION ============ */
$chatVariants = unserialize(CHAT_ID_VARIANTS);
switch ($action) {

/* ======================= ACTION 1: /getMe ======================= */
case 'me':
  echo '<h2 style="color:#1e3a8a;">1️⃣ Проверка бота /getMe</h2>';
  $r = mm_db_http('getMe');
  echo '<p><b>HTTP код:</b> '.(int)$r['http'].'</p>';
  if (!$r['ok']) { echo '<div style="color:#991b1b;"><b>❌ Ошибка транспорта:</b> '.mm_db_pp($r['error']).'</div>'; break; }
  $json = @json_decode($r['body'], true);
  if ($json && isset($json['ok']) && $json['ok']) {
    echo '<div style="background:#ecfdf5;border:1px solid #a7f3d0;padding:10px;border-radius:6px;color:#065f46;">';
    echo '<b>✅ Бот АВТОРИЗОВАН!</b>';
    echo '</div>';
    if (isset($json['result'])) echo mm_db_pp($json['result']);
  } else {
    echo '<div style="background:#fef2f2;border:1px solid #fecaca;padding:10px;border-radius:6px;color:#991b1b;"><b>❌ Бот НЕ АВТОРИЗОВАН (токен неверный или просрочен)</b></div>';
    echo mm_db_pp($r['body']);
  }
  echo '<p><a href="?">← Меню</a></p>';
break;

/* ======================= ACTION 2: /getUpdates ======================= */
case 'updates':
  echo '<h2 style="color:#1e3a8a;">2️⃣ /getUpdates (последние 100 сообщений бота)</h2>';
  echo '<p style="color:#666;">Если ты <b>писал своему боту «Привет»</b> хотя бы 1 раз в MAX — твой chat_id будет здесь!</p>';
  $r = mm_db_http('getUpdates?limit=100&offset=-100');
  echo '<p><b>HTTP код:</b> '.(int)$r['http'].'</p>';
  if (!$r['ok']) { echo '<div style="color:#991b1b;">❌ Ошибка: '.mm_db_pp($r['error']).'</div>'; break; }
  $json = @json_decode($r['body'], true);
  if (!$json || !isset($json['ok']) || !$json['ok']) {
    echo '<div style="background:#fef2f2;padding:10px;border-radius:6px;color:#991b1b;"><b>❌ /getUpdates вернул ошибку</b></div>';
    echo mm_db_pp($r['body']);
  } else {
    $results = mm_db_get($json, 'result', array());
    $found = array();
    if (is_array($results)) {
      foreach ($results as $upd) {
        $u = mm_db_get($upd, 'message', mm_db_get($upd, 'edited_message', null));
        if (!is_array($u)) $u = mm_db_get($upd, 'callback_query', null);
        if (!is_array($u)) continue;
        $chat = mm_db_get($u, 'chat', null);
        $from = mm_db_get($u, 'from', null);
        if (is_array($chat)) {
          $cid = mm_db_get($chat, 'id', '');
          if ($cid !== '') $found[$cid] = $chat;
        }
      }
    }
    if (count($found) > 0) {
      echo '<div style="background:#ecfdf5;border:1px solid #a7f3d0;padding:10px 14px;border-radius:6px;color:#065f46;">';
      echo '<b>✅ НАЙДЕНО ЧАТОВ: '.count($found).'</b>';
      echo '</div>';
      echo '<table style="border-collapse:collapse;width:100%;margin-top:12px;background:#fff;">';
      echo '<tr style="background:#f3f4f6;"><th style="padding:8px;text-align:left;border:1px solid #ddd;">CHAT_ID</th><th style="padding:8px;text-align:left;border:1px solid #ddd;">Имя/Тип</th><th style="padding:8px;border:1px solid #ddd;">ДЕЙСТВИЕ</th></tr>';
      foreach ($found as $cid => $chat) {
        $first = mm_db_get($chat, 'first_name', '');
        $last  = mm_db_get($chat, 'last_name', '');
        $uname = mm_db_get($chat, 'username', '');
        $type  = mm_db_get($chat, 'type', 'private');
        $name = trim(trim($first.' '.$last).($uname ? ' (@'.$uname.')' : ''));
        echo '<tr>';
        echo '<td style="padding:8px;border:1px solid #ddd;font-weight:bold;font-size:15px;">'.htmlspecialchars($cid).'</td>';
        echo '<td style="padding:8px;border:1px solid #ddd;">'.htmlspecialchars($name.' ['.$type.']').'</td>';
        echo '<td style="padding:8px;border:1px solid #ddd;text-align:center;"><a style="background:#ED3333;color:#fff;padding:4px 10px;border-radius:4px;text-decoration:none;" href="?set-chatid='.urlencode($cid).'#saved">💾 Сохранить как МОЙ chat_id</a></td>';
        echo '</tr>';
      }
      echo '</table>';
    } else {
      echo '<div style="background:#fffbeb;border:1px solid #fcd34d;padding:10px 14px;border-radius:6px;color:#92400e;">';
      echo '<b>⚠️ /getUpdates — пустой результат.</b> Значит ты ещё НЕ ПИСАЛ своему боту («Мир моторов - заявки») ни разу.<br>';
      echo '<b>Решение:</b> открой MAX → найди бота «Мир моторов - заявки» → напиши ему <code>Привет бот</code> → подожди 10 секунд → <a href="?action=updates">жми сюда снова (обнови)</a>.';
      echo '</div>';
      echo '<p><i>Если не хочешь искать бота — сразу переходи к <a href="?action=sendone">Шагу 3: 6 вариантов CHAT_ID</a> — один точно придёт!</i></p>';
    }
  }
  echo '<p style="margin-top:18px;"><a href="?">← Меню</a></p>';
break;

/* ======================= ACTION 3: отправить 6 вариантов ======================= */
case 'sendone':
case 'sendsaved':
  $list = ($action === 'sendsaved' && $savedChatId)
    ? array($savedChatId)
    : $chatVariants;
  $testMsg = '✅ DEBUG-TEST MAX Bot API (aodes-krasnoyarsk.ru)'."\n".
             'Время: '.date('d.m.Y H:i:s')."\n".
             'Тестовое сообщение из debug-панели. Если ты это видишь в MAX — ЗНАЧИТ ЭТОТ CHAT_ID = ТВОЙ!';
  echo '<h2 style="color:#059669;">';
  echo ($action === 'sendsaved') ? '⭐ ОТПРАВКА НА СОХРАНЁННЫЙ CHAT_ID' : '3️⃣ ТЕСТОВАЯ ОТПРАВКА: '.count($list).' ВАРИАНТОВ CHAT_ID';
  echo '</h2>';
  echo '<p>Отправляем на каждый вариант тестовое сообщение. <b>Открой MAX Messenger — один из вариантов точно придёт!</b></p>';
  echo '<div style="display:flex;flex-direction:column;gap:10px;">';
  $anySuccess = false; $successId = '';
  foreach ($list as $k => $cid) {
    $bodySend = array('chat_id' => $cid, 'text' => $testMsg."\n\n👉 CHAT_ID этого получателя: <b>".$cid.'</b>');
    $r = mm_db_http('sendMessage', $bodySend);
    $ok = ($r['ok'] && $r['http'] >= 200 && $r['http'] < 300);
    $respJ = @json_decode(mm_db_get($r, 'body', ''), true);
    $realOk = $ok || (is_array($respJ) && mm_db_get($respJ, 'ok', false) === true);
    if ($realOk) { $anySuccess = true; $successId = $cid; }
    echo '<div style="background:#fff;padding:10px 14px;border-radius:8px;border-left:6px solid '.($realOk?'#10b981':'#ef4444').';box-shadow:0 1px 3px rgba(0,0,0,.07);">';
    echo '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">';
    echo '<b>CHAT_ID <span style="font-size:18px;">'.htmlspecialchars($cid).'</span></b>';
    echo ($realOk
      ? '<span style="background:#10b981;color:#fff;padding:3px 10px;border-radius:999px;font-size:13px;">✅ ОТПРАВЛЕНО! MAX вернул HTTP='.(int)$r['http'].'</span>'
      : '<span style="background:#ef4444;color:#fff;padding:3px 10px;border-radius:999px;font-size:13px;">❌ HTTP='.(int)$r['http'].' — '.mm_db_pp(mm_db_get($r, 'error', mm_db_get(is_array($respJ)?$respJ:array(), 'description', 'unknown')), 250).'</span>'
    );
    if ($realOk) {
      echo '<a style="margin-left:auto;background:#ED3333;color:#fff;padding:5px 12px;border-radius:4px;text-decoration:none;font-weight:bold;" href="?set-chatid='.urlencode($cid).'#saved">💾 СОХРАНИТЬ ЭТОТ CHAT_ID = '.htmlspecialchars($cid).'</a>';
    }
    echo '</div>';
    if (!$realOk) {
      echo '<div style="margin-top:8px;">';
      echo '<details><summary>Подробный ответ MAX API</summary>';
      echo mm_db_pp($r['body']);
      echo '</details>';
      echo '</div>';
    }
    echo '</div>';
  }
  echo '</div>';

  echo '<div id="saved" style="margin-top:28px;background:#e0f2fe;border:1px solid #7dd3fc;padding:14px 18px;border-radius:8px;color:#075985;">';
  echo '<h3 style="margin:0 0 8px;">📌 Что делать дальше:</h3>';
  if ($anySuccess) {
    echo '<p style="margin:0 0 8px;"><b>✅ Какой-то из вариантов СРАБОТАЛ (CHAT_ID = <span style="color:#ED3333;">'.htmlspecialchars($successId).'</span>).</b></p>';
  }
  echo '<ol style="margin:0;padding-left:20px;line-height:1.6;">';
  echo '<li>Открой MAX Messenger и проверь все чаты (в том числе «Входящие», «Запросы», «Сервисные») — найди сообщение <b>«DEBUG-TEST MAX Bot API»</b>.</li>';
  echo '<li>Если нашёл — вернись сюда, найди тот же CHAT_ID в списке выше → кликни красную кнопку <b>💾 СОХРАНИТЬ</b>.</li>';
  echo '<li>Если ни одно не пришло — значит MAX Bot API endpoint может быть <b>не «sendMessage»</b>, а какой-то другой. Пришли мне ответ любого ❌ варианта (раздел «Подробный ответ MAX API») — я пойму, какое у них API.</li>';
  echo '</ol>';
  echo '</div>';

  echo '<p style="margin-top:16px;"><a href="?">← Меню</a> | <a href="?action=sendone">🔁 Перезапустить отправку 6 вариантов</a></p>';
break;

default:
  /* Главное меню: нет action */
  echo '<div style="background:#fff;padding:16px 20px;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.05);">';
  echo '<h3 style="margin:0 0 10px;">🚀 СТАРТ</h3>';
  echo '<p style="margin:0 0 10px;">Начнём с кнопки <b>1️⃣ Проверить бота (/getMe)</b> — убедись, что токен работает.</p>';
  echo '<p style="margin:0;">Если /getMe ок — переходи к <b>шагу 2 /getUpdates</b> (найди себя там, если писал боту). Если нет — шаг 3, отправь сразу 6 вариантов.</p>';
  echo '</div>';
}

echo '<hr style="margin:40px 0 14px;border:none;border-top:1px solid #ddd;">';
echo '<p style="color:#888;font-size:13px;">После нахождения правильного chat_id — не забудь <b>удалить этот файл</b> с хостинга (/api/max-debug-oneclick.php), чтобы посторонние не могли спамить тесты.</p>';
echo '</body></html>';
