<?php
/**
 * ============================================================
 *   max-debug-send.php v2 — ОТЛАДКА MAX ПО ОФИЦИАЛЬНОЙ ДОКУМЕНТАЦИИ dev.max.ru
 *   Совместимо с PHP 5.6, 7.x
 *
 *   НОВОЕ ПО ДОКУМЕНТАЦИИ:
 *     • user_id (int) — ДЛЯ ЛИЧНЫХ СООБЩЕНИЙ ПОЛЬЗОВАТЕЛЮ (URL web.max.ru/XXXX → это user_id!)
 *     • chat_id (int) — ТОЛЬКО ДЛЯ ГРУПП И КАНАЛОВ (не твой случай!)
 *     • user_id можно передавать как query-параметр в URL, так и в JSON body
 *     • Проверка токена: GET https://platform-api2.max.ru/me  (не /getMe!)
 *
 *   ИСПОЛЬЗОВАНИЕ:
 *     1. Открой /api/max-debug-send.php
 *     2. Сначала кликни КНОПКУ 0: «ПРОВЕРИТЬ ТОКЕН /me» — должен показать «Мир моторов - заявки»
 *     3. Если токен ОК — кликай кнопки 1..9 по очереди → смотри MAX Messenger
 *     4. Какое сообщение пришло → пришли мне его кнопку #N
 * ============================================================
 */

error_reporting(E_ALL);
@ini_set('display_errors', 1);

/* ===== КОНФИГ ===== */
define('MAX_BOT_TOKEN', 'f9LHodD0cOIpaPWLXs01Hu_3o-A6ErKMHNzTUvca47cbM9gz5xVej9TrRS5vD0ZuvmLcATjqReVsJmp1Kd7Q');
define('MAX_API_BASE',  'https://platform-api2.max.ru');

/* ===== PHP 5.6 HELPER ===== */
function mmd_get($arr, $key, $default = '') {
    if (is_array($arr) && isset($arr[$key])) { $v = $arr[$key]; return ($v === null) ? $default : $v; }
    return $default;
}

/* ===== CURL + file_get_contents ===== */
function mmd_req($method, $path, $queryArr = array(), $bodyJson = null) {
    $url = MAX_API_BASE . $path;
    if (is_array($queryArr) && !empty($queryArr)) {
        $qs = http_build_query($queryArr, '', '&');
        $url .= (strpos($url, '?') === false ? '?' : '&') . $qs;
    }
    $headers = array(
        'Authorization: '.MAX_BOT_TOKEN,
        'Accept: application/json',
        'User-Agent: mm-debug-v2/1.0 (dev.max.ru docs)',
    );
    $ch = null; $useCurl = function_exists('curl_init');

    if ($useCurl) {
        $ch = curl_init($url);
        $opts = array(
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT        => 20,
            CURLOPT_CONNECTTIMEOUT => 15,
            CURLOPT_FAILONERROR    => false,
            CURLOPT_SSL_VERIFYPEER => false,
            CURLOPT_SSL_VERIFYHOST => 0,
            CURLOPT_HTTPHEADER     => $headers,
            CURLOPT_CUSTOMREQUEST  => strtoupper($method),
        );
        if ($bodyJson !== null) {
            $opts[CURLOPT_POSTFIELDS] = is_string($bodyJson) ? $bodyJson : json_encode($bodyJson);
            $headers[] = 'Content-Type: application/json';
            $opts[CURLOPT_HTTPHEADER] = $headers;
        }
        curl_setopt_array($ch, $opts);
        $resp     = curl_exec($ch);
        $httpCode = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $err      = curl_error($ch);
        curl_close($ch);
        if ($err) return array(false, 'CURL_ERR: '.$err, $httpCode, '');
        return array(($httpCode>=200 && $httpCode<=299), $resp, $httpCode, $resp);
    }

    // fallback FGC
    $ctxOpts = array(
        'http' => array(
            'method'  => strtoupper($method),
            'header'  => implode("\r\n", $headers) . ($bodyJson!==null ? "\r\nContent-Type: application/json" : ''),
            'content' => is_string($bodyJson) ? $bodyJson : ($bodyJson!==null ? json_encode($bodyJson) : null),
            'timeout' => 20,
            'ignore_errors' => true,
        ),
        'ssl' => array('verify_peer'=>false, 'verify_peer_name'=>false, 'allow_self_signed'=>true),
    );
    $ctx = @stream_context_create($ctxOpts);
    $resp = @file_get_contents($url, false, $ctx);
    $httpCode = 0;
    if (isset($GLOBALS['http_response_header']) && is_array($GLOBALS['http_response_header'])) {
        foreach ($GLOBALS['http_response_header'] as $line) {
            if (preg_match('/^HTTP\/[0-9.]+\s+(\d{3})/', $line, $m)) $httpCode = (int)$m[1];
        }
    }
    if ($httpCode<1 && $resp!==false) $httpCode=200;
    if ($resp===false) return array(false,'FGC FAIL (allow_url_fopen=Off?)',0,'');
    return array(($httpCode>=200 && $httpCode<=299), $resp, $httpCode, $resp);
}

/* ===== ВАРИАНТЫ ОТПРАВКИ ===== */
$MANAGER_ID = '531167069';  // из URL https://web.max.ru/531167069
$BOT_ID_NUM = '2464024615'; // из username id2464024615_bot
$VARIANTS = array(
    1 => array(
        'title' => '#1 user_id ЧЕРЕЗ QUERY (?user_id=531167069) + body.text',
        'desc'  => '📌 ДОКУМЕНТАЦИЯ: user_id = query-параметр (личное сообщение!)',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages',
                array('user_id' => $MANAGER_ID),
                array('text' => '[DEBUG #1] user_id=531167069 В QUERY URL. ЛИЧНОЕ СООБЩЕНИЕ менеджеру! Время: '.date('H:i:s'))
            );
        },
    ),
    2 => array(
        'title' => '#2 user_id В JSON BODY ("user_id":531167069) + body.text',
        'desc'  => 'user_id внутри JSON (тоже допустимо, по аналогии с chat_id)',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages', null,
                array('user_id' => (int)$MANAGER_ID, 'text' => '[DEBUG #2] user_id=531167069 ВНУТРИ JSON body. ЛИЧНОЕ. Time: '.date('H:i:s'))
            );
        },
    ),
    3 => array(
        'title' => '#3 chat_id ЧЕРЕЗ QUERY (?chat_id=531167069)',
        'desc'  => 'Старый вариант, но chat_id для групп — вдруг твой чат имеет тип «чат»',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages',
                array('chat_id' => $MANAGER_ID),
                array('text' => '[DEBUG #3] chat_id=531167069 В QUERY (как группа). Time: '.date('H:i:s'))
            );
        },
    ),
    4 => array(
        'title' => '#4 chat_id В JSON BODY (как раньше было в send-booking.php)',
        'desc'  => 'То, что мы отправляли до этого. Если работало бы — пришло бы раньше',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages', null,
                array('chat_id' => (int)$MANAGER_ID, 'text' => '[DEBUG #4] chat_id=531167069 В JSON (старый вариант). Time: '.date('H:i:s'))
            );
        },
    ),
    5 => array(
        'title' => '#5 user_id=u531167069 в QUERY (с приставкой u строкой)',
        'desc'  => 'MAX иногда ожидает user_id с префиксом u в качестве строки',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages',
                array('user_id' => 'u'.$MANAGER_ID),
                array('text' => '[DEBUG #5] user_id=u531167069 (с u-приставкой) В QUERY. Time: '.date('H:i:s'))
            );
        },
    ),
    6 => array(
        'title' => '#6 user_id=u531167069 в JSON body (строка)',
        'desc'  => 'Вариант с приставкой u в body',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages', null,
                array('user_id' => 'u'.$MANAGER_ID, 'text' => '[DEBUG #6] user_id=u531167069 В JSON (строка). Time: '.date('H:i:s'))
            );
        },
    ),
    7 => array(
        'title' => '#7 chat_id=u531167069 в QUERY',
        'desc'  => 'Группа с приставкой u (на всякий случай)',
        'run'   => function() use ($MANAGER_ID) {
            return mmd_req('POST', '/messages',
                array('chat_id' => 'u'.$MANAGER_ID),
                array('text' => '[DEBUG #7] chat_id=u531167069 В QUERY. Time: '.date('H:i:s'))
            );
        },
    ),
    8 => array(
        'title' => '#8 ОТПРАВИТЬ САМОМУ БОТУ (user_id='.$BOT_ID_NUM.') — проверка токена в действии',
        'desc'  => 'Отправить боту сообщение самому себе — способ проверить, что бот токен живой',
        'run'   => function() use ($BOT_ID_NUM) {
            return mmd_req('POST', '/messages',
                array('user_id' => $BOT_ID_NUM),
                array('text' => '[DEBUG #8] БОТ САМ СЕБЕ: user_id='.$BOT_ID_NUM.' (из username id2464024615_bot). Time: '.date('H:i:s'))
            );
        },
    ),
    9 => array(
        'title' => '#9 user_id='.$BOT_ID_NUM.' (самому боту) в JSON body',
        'desc'  => 'То же, но body вместо query',
        'run'   => function() use ($BOT_ID_NUM) {
            return mmd_req('POST', '/messages', null,
                array('user_id' => (int)$BOT_ID_NUM, 'text' => '[DEBUG #9] user_id='.$BOT_ID_NUM.' В JSON body. Time: '.date('H:i:s'))
            );
        },
    ),
);

/* ===== ОБРАБОТКА POST ===== */
$RESULT = null;
$REQ_METHOD = mmd_get($_SERVER, 'REQUEST_METHOD', '');
if ($REQ_METHOD === 'POST') {
    $act = mmd_get($_POST, 'act', '');
    if ($act === 'checkme') {
        list($ok, $msg, $httpCode, $rawResp) = mmd_req('GET', '/me');
        $RESULT = array('variant' => 0, 'title' => 'ПРОВЕРКА ТОКЕНА: GET /me (по документации!)', 'ok' => $ok, 'httpCode' => $httpCode, 'raw' => $rawResp);
    } elseif ($act === 'send') {
        $n = (int)mmd_get($_POST, 'variant', 0);
        if ($n >= 1 && $n <= 9 && isset($VARIANTS[$n])) {
            $v = $VARIANTS[$n];
            list($ok, $msg, $httpCode, $rawResp) = call_user_func($v['run']);
            $RESULT = array(
                'variant'  => $n,
                'title'    => $v['title'],
                'ok'       => $ok,
                'httpCode' => $httpCode,
                'raw'      => $rawResp,
            );
        }
    } elseif ($act === 'custom') {
        $uid = trim(mmd_get($_POST, 'user_id', ''));
        $cid = trim(mmd_get($_POST, 'chat_id', ''));
        $where = mmd_get($_POST, 'where', 'query'); // query | body
        $text = '[DEBUG CUSTOM] '.date('H:i:s').' user_id='.$uid.' chat_id='.$cid.' where='.$where;
        $queryArr = array();
        $bodyArr  = array('text' => $text);
        if ($where === 'query') {
            if ($uid !== '') $queryArr['user_id'] = $uid;
            if ($cid !== '') $queryArr['chat_id'] = $cid;
        } else {
            if ($uid !== '') $bodyArr['user_id'] = (is_numeric($uid) ? (int)$uid : $uid);
            if ($cid !== '') $bodyArr['chat_id'] = (is_numeric($cid) ? (int)$cid : $cid);
        }
        list($ok, $msg, $httpCode, $rawResp) = mmd_req('POST', '/messages', $queryArr, $bodyArr);
        $RESULT = array(
            'variant' => 'CUSTOM',
            'title'   => 'Custom: user_id='.($uid?:'-').' chat_id='.($cid?:'-').' where='.$where,
            'ok'      => $ok, 'httpCode'=>$httpCode, 'raw'=>$rawResp,
        );
    }
}

/* ===== HTML ===== */
$rawR = ($RESULT && isset($RESULT['raw'])) ? $RESULT['raw'] : '';
if ($rawR === '' || $rawR === null) $rawR = '[ПУСТОЙ ОТВЕТ]';
$prettyR = $rawR;
$decoded = @json_decode($rawR, true);
if (is_array($decoded)) $prettyR = json_encode($decoded, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
?>
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="robots" content="noindex,nofollow">
<title>MAX Debug v2 — по dev.max.ru документации</title>
<style>
* { box-sizing: border-box; }
body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;max-width:1100px;margin:25px auto;padding:0 15px;background:#f7f8fa;color:#111}
h1{color:#0f1423;border-bottom:3px solid #ED3333;padding-bottom:8px}
h2{color:#0f1423;margin-top:25px}
.warn{background:#fff5f5;border-left:4px solid #ED3333;padding:12px 16px;margin:15px 0;border-radius:4px;line-height:1.55}
.good{background:#f0fdf4;border-left:4px solid #16a34a;padding:12px 16px;margin:15px 0;border-radius:4px;line-height:1.55}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:14px 16px;box-shadow:0 1px 3px rgba(0,0,0,.05)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px;margin:18px 0}
.card h3{margin:0 0 4px;font-size:15px;color:#0f1423}
.card .desc{font-size:12.5px;color:#4b5563;margin:6px 0 12px;line-height:1.45}
.btn{display:block;width:100%;padding:10px 14px;background:#ED3333;color:#fff;border:none;border-radius:6px;font-weight:700;cursor:pointer;font-size:14px}
.btn:hover{background:#d12b2b}
.btn-alt{background:#0f1423}.btn-alt:hover{background:#1f2640}
.btn-green{background:#16a34a}.btn-green:hover{background:#15803d}
.result{background:#fff;border:1px solid #d1d5db;border-radius:8px;padding:14px 16px;margin-top:18px;font-family:Consolas,monospace;font-size:12.5px;white-space:pre-wrap;word-break:break-word}
.badge{display:inline-block;padding:3px 10px;border-radius:12px;font-size:12px;font-weight:700;margin-right:8px}
.b-ok{background:#dcfce7;color:#166534}.b-fail{background:#fee2e2;color:#991b1b}.b-warn{background:#fef3c7;color:#92400e}
.custom{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:14px 16px;margin-top:18px}
.custom input[type=text]{padding:8px 10px;border:1px solid #d1d5db;border-radius:6px;font-size:13px;font-family:Consolas,monospace;width:180px;margin-right:8px}
.custom label{font-size:13px;color:#374151;margin-right:8px}
.custom select{padding:7px 9px;border:1px solid #d1d5db;border-radius:6px;font-size:13px;margin-right:8px}
ol{line-height:1.8;color:#374151}code{background:#f3f4f6;padding:2px 6px;border-radius:3px;font-family:Consolas,monospace}
.step-n{display:inline-block;background:#0f1423;color:#fff;width:26px;height:26px;line-height:26px;text-align:center;border-radius:50%;font-weight:700;margin-right:8px}
</style>
</head>
<body>
<h1>🛠️ MAX Debug v2 — ПО ОФИЦИАЛЬНОЙ ДОКУМЕНТАЦИИ dev.max.ru</h1>

<div class="warn">
<b style="font-size:18px;">💡 ВАЖНОЕ ОТКРЫТИЕ ПО ДОКУМЕНТАЦИИ:</b><br>
<span class="step-n">1</span><b><code>user_id</code></b> — используй это поле ДЛЯ <b>ЛИЧНЫХ СООБЩЕНИЙ ПОЛЬЗОВАТЕЛЮ</b> (твой случай: URL <code>web.max.ru/531167069</code> = личный чат менеджера!)<br>
<span class="step-n">2</span><b><code>chat_id</code></b> — ТОЛЬКО ДЛЯ <b>ГРУПП И КАНАЛОВ</b>! (до этого мы всегда использовали только chat_id — это была <b>ОШИБКА №1</b>!)<br>
<span class="step-n">3</span>Оба поля можно передавать как <b>query-параметр URL</b> (в curl-примере доков именно так) <b>ИЛИ</b> внутри JSON body.<br>
<hr style="margin:12px 0;border:none;border-top:1px dashed #aaa">
<b>📋 ЧТО ДЕЛАТЬ:</b>
<ol>
  <li>Сначала кликни <b>«КНОПКА 0: ПРОВЕРИТЬ ТОКЕН /me»</b> ← (теперь мы знаем <b>правильный endpoint проверки</b> по документации!)
  <li>Если показывает <b>HTTP 200</b> и имя бота «Мир моторов - заявки» — токен ОК. Если HTTP 401 — токен протух.</li>
  <li>Далее кликай кнопки <b>#1 → #9</b> по очереди. После каждого клика — жди 2 сек и смотри MAX Messenger.</li>
  <li>Какое сообщение пришло — <b>СКОПИРУЙ НОМЕР КНОПКИ #N И ПРИШЛИ МНЕ</b>.</li>
</ol>
</div>

<?php if ($RESULT): ?>
<h2>📤 Результат последнего запроса</h2>
<div class="result"><?php
$badge = ($RESULT['ok'] ? 'b-ok' : ($RESULT['httpCode']>0 ? 'b-fail' : 'b-warn'));
$txt = ($RESULT['ok'] ? 'HTTP '. (int)$RESULT['httpCode'] .' ✅ УСПЕХ' : 'HTTP '. (int)$RESULT['httpCode'] .' ❌ ОШИБКА');
?><div style="margin-bottom:10px;font-size:15px"><span class="badge <?php echo $badge ?>"><?php echo $txt ?></span><b>Вариант <?php echo htmlspecialchars($RESULT['variant']) ?>:</b> <?php echo htmlspecialchars($RESULT['title']) ?></div>
<hr style="margin:10px 0;border:none;border-top:1px solid #e5e7eb">
<b>Ответ MAX (JSON):</b>
<?php echo "\n".htmlspecialchars($prettyR)."\n"; ?></div>
<?php endif ?>

<!-- КНОПКА 0: ПРОВЕРКА ТОКЕНА -->
<h2>🔑 Шаг 0: ПРОВЕРИТЬ, ЧТО ТОКЕН ЖИВОЙ (GET /me)</h2>
<form method="POST"><input type="hidden" name="act" value="checkme"><button class="btn btn-alt" type="submit" style="max-width:500px">🔍 КНОПКА 0: ПРОВЕРИТЬ ТОКЕН — запрос GET <?php echo htmlspecialchars(MAX_API_BASE) ?>/me</button></form>

<!-- 9 ВАРИАНТОВ ОТПРАВКИ -->
<h2>🚀 Шаг 1: 9 вариантов отправки — кликай по очереди</h2>
<div class="grid">
<?php foreach ($VARIANTS as $n => $v): ?>
  <form class="card" method="POST">
    <input type="hidden" name="act" value="send">
    <input type="hidden" name="variant" value="<?php echo (int)$n ?>">
    <h3><?php echo htmlspecialchars($v['title']) ?></h3>
    <div class="desc"><?php echo htmlspecialchars($v['desc']) ?></div>
    <button type="submit" class="btn <?php echo ($n<=2 || $n===8 || $n===9) ? 'btn-green' : '' ?>">▶ ОТПРАВИТЬ #<?php echo (int)$n ?></button>
  </form>
<?php endforeach ?>
</div>

<!-- CUSTOM -->
<h2>✏️ Свой вариант (если 9 не подошли)</h2>
<div class="custom">
<form method="POST">
  <input type="hidden" name="act" value="custom">
  <label>user_id:<input type="text" name="user_id" placeholder="531167069 / u531167069"></label>
  <label>chat_id:<input type="text" name="chat_id" placeholder="оставь пустым"></label>
  <label>Передавать:
  <select name="where">
    <option value="query">В URL (query)</option>
    <option value="body">В JSON body</option>
  </select></label>
  <button type="submit" class="btn btn-alt" style="display:inline-block;width:auto;padding:8px 16px">Отправить</button>
</form>
</div>

<div class="good" style="margin-top:25px">
<b>✅ ИНФА ИЗ ОФИЦИАЛЬНОЙ ДОКУМЕНТАЦИИ dev.max.ru/docs-api/methods/POST/messages:</b><br>
• Endpoint: <code>POST https://platform-api2.max.ru/messages</code><br>
• Auth header: <code>Authorization: {токен}</code> (не <code>Bot {токен}</code> как у Telegram!)<br>
• Параметры: <code>user_id</code> (int64) — <b>личное сообщение пользователю</b><br>
• Параметры: <code>chat_id</code> (int64) — <b>группы и каналы</b><br>
• Body: <code>{ "text": "...", "format": "markdown|html" }</code><br>
• Проверка токена: <code>GET https://platform-api2.max.ru/me</code> (не /getMe!)
</div>

<div style="margin-top:20px;text-align:center;color:#6b7280;font-size:12px">
Файл содержит токен бота! После диагностики — <b>УДАЛИ max-debug-send.php с хостинга</b>.
</div>
</body>
</html>
