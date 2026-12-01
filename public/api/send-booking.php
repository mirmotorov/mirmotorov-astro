<?php
/**
 * ============================================================
 *   send-booking.php — Обработчик заявок (МНОГОУРОВНЕВАЯ ОТПРАВКА)
 *   Совместимо с PHP 5.6, 7.x, 8.1+
 * ============================================================
 *   ПРИОРИТЕТ ОТПРАВКИ (1 лучший → 4 запасной):
 *   1) ✅ MAX BOT API (platform-api2.max.ru) — мгновенно в MAX менеджеру!
 *        — chat_id=531167069 передаётся как QUERY (?chat_id=...) в URL
 *        — В JSON body только { text, notify, format }
 *        — debug-кнопка #3 max-debug-send.php = этот способ!
 *   2) ⚙️  PHP mail() Sendmail/Exim (локальный MTA Reg.ru)
 *   3) 🔁  8 вариантов SMTP (auto-detect, запасной)
 *   4) ⚠️  Astro fallback: ok=false → алерт клиенту «Позвоните по телефону»
 *        (НЕ ОТКРЫВАЕТ MAX и НЕ КОПИРУЕТ В БУФЕР — пользователь запретил!)
 */

/* ============ НАСТРОЙКИ ИЗ ЛОКАЛЬНОГО booking-secret.php ============ */
$mmSecretPath = __DIR__ . DIRECTORY_SEPARATOR . 'booking-secret.php';
$mmSecrets = file_exists($mmSecretPath) ? include $mmSecretPath : array();
if (!is_array($mmSecrets)) $mmSecrets = array();

define('MAX_BOT_TOKEN',   isset($mmSecrets['maxBotToken']) ? $mmSecrets['maxBotToken'] : (getenv('MAX_BOT_TOKEN') ? getenv('MAX_BOT_TOKEN') : ''));
define('MAX_BOT_CHAT_ID', isset($mmSecrets['maxBotChatId']) ? $mmSecrets['maxBotChatId'] : (getenv('MAX_BOT_CHAT_ID') ? getenv('MAX_BOT_CHAT_ID') : ''));
define('MAX_BOT_API',     'https://platform-api2.max.ru/messages');
define('MAX_BOT_ID_MODE', 'chat_id_query');

/* ============ НАСТРОЙКА 2: SMTP / MAIL ============ */
$GLOBALS['SMTP_HOSTS'] = array(
  array('host'=>'127.0.0.1', 'port'=>2525, 'crypto'=>'none', 'label'=>'127.0.0.1:2525'),
  array('host'=>'127.0.0.1', 'port'=>587,  'crypto'=>'tls',  'label'=>'127.0.0.1:587'),
  array('host'=>'127.0.0.1', 'port'=>2500, 'crypto'=>'none', 'label'=>'127.0.0.1:2500'),
  array('host'=>'localhost', 'port'=>2525, 'crypto'=>'none', 'label'=>'localhost:2525'),
  array('host'=>'localhost', 'port'=>587,  'crypto'=>'tls',  'label'=>'localhost:587'),
  array('host'=>'smtp.reg.ru','port'=>587, 'crypto'=>'tls',  'label'=>'smtp.reg.ru:587'),
  array('host'=>'smtp.reg.ru','port'=>25,  'crypto'=>'none', 'label'=>'smtp.reg.ru:25'),
  array('host'=>'smtp.reg.ru','port'=>465, 'crypto'=>'ssl',  'label'=>'smtp.reg.ru:465'),
);
define('SMTP_USER',   isset($mmSecrets['smtpUser']) ? $mmSecrets['smtpUser'] : (getenv('SMTP_USER') ? getenv('SMTP_USER') : ''));
define('SMTP_PASS',   isset($mmSecrets['smtpPass']) ? $mmSecrets['smtpPass'] : (getenv('SMTP_PASS') ? getenv('SMTP_PASS') : ''));
define('FROM_EMAIL',  isset($mmSecrets['fromEmail']) ? $mmSecrets['fromEmail'] : 'booking@aodes-krasnoyarsk.ru');
define('FROM_NAME',   'Сайт Мир Моторов');
define('TO_EMAIL',    isset($mmSecrets['toEmail']) ? $mmSecrets['toEmail'] : 'booking@aodes-krasnoyarsk.ru');
define('CC_EMAIL',    '');

/* ============ АВТОР: УБИРАЕМ ВСЁ ЛИШНЕЕ ПЕРЕД JSON + ЛОГИ ============ */
error_reporting(0);
@ini_set('display_errors', 0);
@ini_set('html_errors', 0);
if (function_exists('ob_clean')) { @ob_clean(); }
if (function_exists('ob_end_clean')) { while (@ob_end_clean()) {} }
/* ВСПОМОГАТЕЛЬНАЯ PHP 5.6-совместимая функция = замена ?? (не работает на PHP <7.4) */
function mm_get($arr, $key, $default = '') {
    if (is_array($arr) && isset($arr[$key])) { $v = $arr[$key]; return ($v === null) ? $default : $v; }
    return $default;
}
function mm_srv($key, $default = '-') {
    return mm_get($_SERVER, $key, $default);
}
/* Polyfill mb_* если PHP собран без mbstring */
if (!function_exists('mb_substr')) {
    function mb_substr($s, $start, $length = null, $encoding = null) {
        $s = (string)$s; $len = strlen($s); $st = (int)$start;
        if ($st < 0) $st = max(0, $len + $st);
        if ($length === null) $length = $len - $st;
        $length = (int)$length; if ($length < 0) $length = max(0, $len - $st + $length);
        return substr($s, $st, $length);
    }
}
if (!function_exists('mb_strlen')) {
    function mb_strlen($s, $encoding = null) { return strlen((string)$s); }
}
if (function_exists('header_remove')) { foreach (headers_list() as $h) { $parts = explode(':', $h, 2); $p0 = mm_get($parts, 0, ''); $k = trim($p0); if (!in_array(strtolower($k), array('set-cookie','content-type'))) { header_remove($k); } } }
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
$allowedOrigins = array(
    'https://aodes-krasnoyarsk.ru',
    'http://aodes-krasnoyarsk.ru',
    'https://mirmotorov24.ru',
    'http://mirmotorov24.ru',
    'https://www.mirmotorov24.ru',
    'http://www.mirmotorov24.ru',
    'http://127.0.0.1:5173',
    'http://localhost:5173',
);
$safeHost = preg_replace('/[^a-zA-Z0-9.-]/', '', mm_srv('HTTP_HOST', 'mirmotorov24.ru'));
if (!$safeHost) { $safeHost = 'mirmotorov24.ru'; }
$reqOrigin = mm_srv('HTTP_ORIGIN', '');
if ($reqOrigin !== '') {
    if (in_array($reqOrigin, $allowedOrigins, true)) {
        header('Access-Control-Allow-Origin: ' . $reqOrigin);
        header('Vary: Origin');
    } else {
        http_response_code(403);
        echo json_encode(array('ok' => false, 'error' => 'Forbidden origin'));
        exit;
    }
}
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Accept');

/* ============ ЛОГИРОВАНИЕ В api/logs/booking.log ============ */
$MM_LOG_DIR  = __DIR__ . DIRECTORY_SEPARATOR . 'logs';
$MM_LOG_FILE = $MM_LOG_DIR . DIRECTORY_SEPARATOR . 'booking.log';
function mm_ensure_log_dir() {
    global $MM_LOG_DIR;
    if (!is_dir($MM_LOG_DIR)) {
        @mkdir($MM_LOG_DIR, 0755, true);
    }
    $ht = $MM_LOG_DIR . DIRECTORY_SEPARATOR . '.htaccess';
    if (!file_exists($ht)) {
        @file_put_contents($ht, "Options -Indexes\n<IfModule mod_authz_core.c>\n  Require all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\n  Order allow,deny\n  Deny from all\n</IfModule>\n");
    }
}
function mm_log($msg, $extra = null) {
    global $MM_LOG_FILE;
    mm_ensure_log_dir();
    $ts = date('[Y-m-d H:i:s]');
    $line = $ts . ' ' . (is_string($msg) ? $msg : print_r($msg, true));
    if ($extra !== null) $line .= ' | ' . print_r($extra, true);
    @file_put_contents($MM_LOG_FILE, $line . "\n", FILE_APPEND);
}
mm_log('----- BOOKING REQUEST -----', array(
  'REMOTE_ADDR'    => mm_srv('REMOTE_ADDR',    '-'),
  'REQUEST_METHOD' => mm_srv('REQUEST_METHOD', '-'),
  'CONTENT_TYPE'   => mm_srv('CONTENT_TYPE',   '-'),
));

$REQ_METHOD = mm_srv('REQUEST_METHOD', '');
if ($REQ_METHOD === 'OPTIONS') { http_response_code(204); exit; }
if ($REQ_METHOD !== 'POST')    { http_response_code(405); echo json_encode(array('ok'=>false,'error'=>'Only POST')); exit; }

/* ============ АНТИСПАМ: ЛИМИТ ЧАСТОТЫ ЗАПРОСОВ ПО IP ============ */
function mm_check_rate_limit($ip) {
    global $MM_LOG_DIR;
    mm_ensure_log_dir();
    $rlDir = $MM_LOG_DIR . DIRECTORY_SEPARATOR . 'ratelimit';
    if (!is_dir($rlDir)) @mkdir($rlDir, 0755, true);
    $key = md5((string)$ip);
    $file = $rlDir . DIRECTORY_SEPARATOR . $key . '.json';
    $now = time();
    $timestamps = array();
    if (file_exists($file)) {
        $rawRl = @file_get_contents($file);
        $decoded = @json_decode($rawRl, true);
        if (is_array($decoded)) {
            foreach ($decoded as $ts) {
                $ts = (int)$ts;
                if ($ts > ($now - 3600)) $timestamps[] = $ts;
            }
        }
    }
    $recent2m = 0;
    foreach ($timestamps as $ts) {
        if ($ts > ($now - 120)) $recent2m++;
    }
    if ($recent2m >= 6 || count($timestamps) >= 25) {
        return false;
    }
    $timestamps[] = $now;
    @file_put_contents($file, json_encode($timestamps));
    return true;
}

if (!mm_check_rate_limit(mm_srv('REMOTE_ADDR', '0.0.0.0'))) {
    mm_log('RATE LIMIT EXCEEDED for IP ' . mm_srv('REMOTE_ADDR', '-'));
    http_response_code(429);
    echo json_encode(array('ok' => false, 'error' => 'Too many requests, please wait a minute'));
    exit;
}

$raw  = file_get_contents('php://input');
if (strlen($raw) > 65536) {
    http_response_code(413);
    echo json_encode(array('ok' => false, 'error' => 'Payload too large'));
    exit;
}
mm_log('POST raw payload length=' . strlen($raw));
$data = json_decode($raw, true);
if (!$data || !is_array($data)) { mm_log('BAD JSON (parsing failed)'); http_response_code(400); echo json_encode(array('ok'=>false,'error'=>'Bad JSON body')); exit; }
if (trim((string)mm_get($data, 'website', '')) !== '' || trim((string)mm_get($data, 'hp', '')) !== '') {
    mm_log('HONEYPOT TRIGGERED — dropped silently');
    echo json_encode(array('ok' => true, 'transport' => 'accepted'));
    exit;
}
mm_log('Request data (cleaned):', array(
  'type'         => mm_get($data, 'type', '-'),
  'fioLen'       => strlen(mm_get($data, 'fio', '')),
  'phone'        => mm_get($data, 'phone', '-'),
  'productTitle' => mm_get($data, 'productTitle', '-'),
  'itemsCount'   => is_array(mm_get($data, 'items', null)) ? count($data['items']) : 0,
));

/* ===== Нормализация и валидация ===== */
function mm_cleanStr($s, $len = 500) {
    $s = trim((string)$s);
    $s = preg_replace('/[\r\n\t]+/u', ' ', $s);
    return mb_substr($s, 0, $len);
}
function mm_normPhone($p) {
    $p = preg_replace('/[^0-9\+]/', '', (string)$p);
    return (mb_strlen($p) >= 10) ? $p : '';
}

$type         = (mm_get($data, 'type', 'book') === 'cart') ? 'cart' : 'book';
$fio          = mm_cleanStr(mm_get($data, 'fio',    ''), 200);
$phone        = mm_normPhone(mm_get($data, 'phone', ''));
$comment      = mm_cleanStr(mm_get($data, 'comment', ''), 1000);
$productTitle = mm_cleanStr(mm_get($data, 'productTitle', ''), 300);
$productPrice = (int)mm_get($data, 'productPrice', 0);
$productArt   = mm_cleanStr(mm_get($data, 'productArticle', ''), 60);
$items        = is_array(mm_get($data, 'items', null)) ? $data['items'] : array();

if (!$fio || mb_strlen($fio) < 2)    { http_response_code(422); echo json_encode(array('ok'=>false,'error'=>'Fill FIO','field'=>'fio')); exit; }
if (!$phone)                         { http_response_code(422); echo json_encode(array('ok'=>false,'error'=>'Fill phone (10+ digits)','field'=>'phone')); exit; }

/* ===== Формируем тело письма ===== */
$dtNow = date('d.m.Y H:i');
$lines = array(
  '═══════════════════════════════════════════════',
  ($type === 'cart') ? 'ORDER FROM CART' : 'BOOKING',
  'Date:  ' . $dtNow,
  'FIO:   ' . $fio,
  'Phone: ' . $phone,
  'IP:    ' . mm_srv('REMOTE_ADDR', 'unknown'),
  '═══════════════════════════════════════════════',
);
$total = 0;
if ($type === 'book') {
  $lines[] = '';
  $lines[] = 'PRODUCT:';
  $lines[] = '  Title: ' . $productTitle;
  if ($productArt) $lines[] = '  Art:   ' . $productArt;
  $pStr = $productPrice > 0 ? number_format($productPrice, 0, '', ' ') . ' RUB' : 'Ask manager';
  $lines[] = '  Price: ' . $pStr;
} else {
  $count = count($items);
  $lines[] = '';
  $lines[] = 'CART ITEMS (' . $count . '):';
  if ($count > 0) {
    $idx = 1;
    foreach ($items as $it) {
      if (!is_array($it)) continue;
      $t   = mm_cleanStr(mm_get($it, 'title',    ''), 255);
      $q   = max(1, (int)mm_get($it, 'quantity', 1));
      $p   = (int)mm_get($it, 'price',    0);
      $a   = mm_cleanStr(mm_get($it, 'article',  ''), 60);
      $sum = $p * $q;
      $total += $sum;
      $pStr   = $p   > 0 ? number_format($p,   0,'',' ').' RUB' : 'Ask';
      $sumStr = $sum > 0 ? number_format($sum, 0,'',' ').' RUB' : 'Ask';
      $lines[] = "  {$idx}. {$t}";
      if ($a) $lines[] = '     Art: ' . $a;
      $lines[] = '     Qty:   ' . $q . ' pcs';
      $lines[] = '     Price: ' . $pStr;
      $lines[] = '     Sum:   ' . $sumStr;
      $idx++;
    }
  }
  $totalStr = $total > 0 ? number_format($total, 0, '', ' ') . ' RUB' : 'Ask';
  $lines[] = '';
  $lines[] = '═══════════════════════════════════════════════';
  $lines[] = 'TOTAL:      ' . $totalStr;
  $lines[] = 'QTY TOTAL:  ' . $count;
}
if ($comment) {
  $lines[] = '';
  $lines[] = '═══════════════════════════════════════════════';
  $lines[] = 'COMMENT:';
  $lines[] = '  ' . $comment;
}
$lines[] = '';
$lines[] = '═══════════════════════════════════════════════';
$lines[] = 'Site: https://' . $safeHost;
$body = implode("\n", $lines);

/* ===== 📤 УРОВЕНЬ 1: MAX BOT API (если токен заполнен) ===== */
function mm_send_maxbot($text) {
    if (!MAX_BOT_TOKEN || !MAX_BOT_CHAT_ID) return array(false, 'MAX Bot not configured');

    // ===== ОЧЕНЬ ВАЖНО (debug #3 сработал!): =====
    // chat_id передаём КАК QUERY-ПАРАМЕТР В URL, а не в JSON body!
    // (это и есть тот самый рабочий вариант #3 из max-debug-send.php)
    $finalUrl = MAX_BOT_API . '?chat_id=' . urlencode(MAX_BOT_CHAT_ID);

    // В JSON body ОСТАВЛЯЕМ ТОЛЬКО { "text": "..." } — без chat_id!
    $payload = json_encode(array(
        'text'    => $text,
        'notify'  => true,
        'format'  => 'markdown',
    ));

    $headers_arr = array(
        'Authorization: '.MAX_BOT_TOKEN,
        'Content-Type: application/json',
        'Accept: application/json',
        'User-Agent: mm-site-bot/1.1 (working mode=chat_id_query debug#3)',
    );

    // 1. Пробуем CURL (если включён)
    if (function_exists('curl_init')) {
        $ch = curl_init($finalUrl);
        if ($ch) {
            curl_setopt_array($ch, array(
                CURLOPT_POST           => true,
                CURLOPT_POSTFIELDS     => $payload,
                CURLOPT_RETURNTRANSFER => true,
                CURLOPT_TIMEOUT        => 15,
                CURLOPT_CONNECTTIMEOUT => 12,
                CURLOPT_FAILONERROR    => false,
                CURLOPT_SSL_VERIFYPEER => false,
                CURLOPT_SSL_VERIFYHOST => 0,
                CURLOPT_HTTPHEADER     => $headers_arr,
            ));
            $resp = curl_exec($ch);
            $httpCode = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
            $err = curl_error($ch);
            curl_close($ch);
            mm_log('MAX BOT CURL attempt done', array('http'=>$httpCode, 'ok=>(!$err && $httpCode>=200 && $httpCode<=299)'));
            if ($err) return array(false, 'CURL ERR: '.$err);
            if ($httpCode < 200 || $httpCode > 299) return array(false, "HTTP $httpCode: $resp");
            return array(true, $resp);
        }
    }

    // 2. Фоллбэк: file_get_contents + stream context (если curl отключён)
    $ctx_opts = array(
        'http' => array(
            'method'  => 'POST',
            'header'  => implode("\r\n", $headers_arr),
            'content' => $payload,
            'timeout' => 15,
            'ignore_errors' => true,
        ),
        'ssl' => array(
            'verify_peer' => false,
            'verify_peer_name' => false,
            'allow_self_signed' => true,
        ),
    );
    $ctx = @stream_context_create($ctx_opts);
    $resp = @file_get_contents($finalUrl, false, $ctx);
    if ($resp === false) return array(false, 'file_get_contents FAIL (network?)');

    // HTTP code из $http_response_header
    $httpCode = 0;
    if (isset($GLOBALS['http_response_header']) && is_array($GLOBALS['http_response_header'])) {
        foreach ($GLOBALS['http_response_header'] as $line) {
            if (preg_match('/^HTTP\/[0-9.]+\s+(\d{3})/', $line, $m)) { $httpCode = (int)$m[1]; }
        }
    }
    mm_log('MAX BOT FGC attempt done', array('http'=>$httpCode));
    if ($httpCode < 1) $httpCode = 200;
    if ($httpCode < 200 || $httpCode > 299) return array(false, "HTTP $httpCode: $resp");
    return array(true, $resp);
}

/* ===== 📤 УРОВЕНЬ 2: PHP mail() (локальный Sendmail/Exim) ===== */
function mm_phpmail_fallback($from, $to, $subject, $body, $fromName, $cc) {
  @ini_set('sendmail_from', $from);
  $subjEnc = '=?UTF-8?B?'.base64_encode($subject).'?=';
  $fEnc = $fromName ? ('=?UTF-8?B?'.base64_encode($fromName).'?= <'.$from.'>') : '<'.$from.'>';
  $hdr  = "From: $fEnc\r\n";
  if ($cc) $hdr .= "Cc: <$cc>\r\n";
  $hdr .= "Reply-To: $from\r\n";
  $hdr .= "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n";
  return @mail($to, $subjEnc, $body, $hdr, '-f '.$from);
}

/* ===== 📤 УРОВЕНЬ 3: AUTO-DETECT SMTP (8 вариантов) ===== */
function mm_smtp_send_one($cfg, $from, $to, $subject, $body, $fromName, $cc) {
  $host = $cfg['host']; $port = $cfg['port']; $crypto = $cfg['crypto'];
  $user = SMTP_USER;    $pass = SMTP_PASS;

  $ctx = stream_context_create(array('ssl'=>array(
    'verify_peer'=>false,'verify_peer_name'=>false,'allow_self_signed'=>true
  )));
  $transport = ($crypto === 'ssl') ? 'ssl://' : 'tcp://';
  $sock = @stream_socket_client(
    $transport.$host.':'.$port, $eno, $es, 12, STREAM_CLIENT_CONNECT, $ctx
  );
  if (!$sock) return array(false, "CONNECT: $es ($eno)");
  stream_set_timeout($sock, 18);

  function mm_read($s){ $r=''; while(!feof($s)){ $c=fgets($s,515); $r.=$c; if(isset($c[3])&&$c[3]===' ')break;} return trim($r); }
  function mm_wr($s, $cmd, $expect=250){
    fwrite($s,$cmd."\r\n"); $r=mm_read($s); $code=(int)substr($r,0,3);
    if ($expect>0 && $code!==$expect) throw new Exception("[$cmd] $r");
    return array($code,$r);
  }
  try {
    mm_read($sock);
    $helo = preg_replace('/[^a-zA-Z0-9.-]/', '', mm_srv('HTTP_HOST', 'mirmotorov24.ru'));
    if (!$helo) { $helo = 'mirmotorov24.ru'; }
    mm_wr($sock, 'EHLO '.$helo);
    if ($crypto === 'tls') {
      mm_wr($sock, 'STARTTLS', 220);
      stream_socket_enable_crypto($sock, true, STREAM_CRYPTO_METHOD_TLS_CLIENT);
      mm_wr($sock, 'EHLO '.$helo);
    }
    list($ac,) = mm_wr($sock, 'AUTH LOGIN', 0);
    if ((int)$ac === 334) {
      mm_wr($sock, base64_encode($user), 334);
      mm_wr($sock, base64_encode($pass), 235);
    }
    mm_wr($sock, 'MAIL FROM: <'.$from.'>');
    mm_wr($sock, 'RCPT TO: <'.$to.'>');
    if ($cc) mm_wr($sock, 'RCPT TO: <'.$cc.'>');
    mm_wr($sock, 'DATA', 354);

    $subjEnc = '=?UTF-8?B?'.base64_encode($subject).'?=';
    $fEnc = '';
    if ($fromName) $fEnc .= '=?UTF-8?B?'.base64_encode($fromName).'?= ';
    $fEnc .= '<'.$from.'>';

    $hdr  = "Date: ".date('r')."\r\n";
    $hdr .= "From: {$fEnc}\r\n";
    $hdr .= "To: <{$to}>\r\n";
    if ($cc) $hdr .= "Cc: <{$cc}>\r\n";
    $hdr .= "Reply-To: <{$from}>\r\n";
    $hdr .= "Subject: {$subjEnc}\r\n";
    $hdr .= "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n";
    $hdr .= "X-Mailer: mm-smtp-auto (mirmotorov24)\r\n";
    $hdr .= "X-Sender-IP: ".mm_srv('REMOTE_ADDR', '0.0.0.0')."\r\n";

    $bodyS = preg_replace('/^\./m', '..', $body);
    fwrite($sock, $hdr."\r\n".$bodyS."\r\n.\r\n");
    $dr = mm_read($sock);
    if ((int)substr($dr,0,3)!==250) throw new Exception("DATA not accepted: $dr");
    mm_wr($sock, 'QUIT', 221);
    @fclose($sock);
    return array(true, '');
  } catch (Exception $e) {
    if (is_resource($sock)) @fclose($sock);
    return array(false, $e->getMessage());
  }
}

/* ====== ГЛАВНАЯ ФУНКЦИЯ ОЧЕРЕДИ ОТПРАВКИ (4 УРОВНЯ!) ====== */
function mm_smtp_send($from, $to, $subject, $body, $fromName = '', $cc = '') {
  $deliveredBy = array();
  $hadAnyOK    = false;

  /* --------------------------------------------------------------
   *  УРОВЕНЬ 1 🥇 → MAX BOT API (ВСЕГДА ПРОБУЕМ, НЕ ВЫХОДИМ!)
   *  (Даже если MAX доставил — всё равно дублируем заявку на почту!)
   * ------------------------------------------------------------- */
  if (MAX_BOT_TOKEN && MAX_BOT_CHAT_ID) {
    list($ok, $info) = mm_send_maxbot($body);
    mm_log('LEVEL-1 MAX Bot API result:', array('ok'=>$ok, 'info'=>$info));
    if ($ok) {
      $deliveredBy[] = 'MAX Bot API';
      $hadAnyOK = true;
    } else {
      @error_log('MAX Bot FAIL: '.$info);
    }
  } else {
    mm_log('LEVEL-1 MAX Bot SKIP: token or chat_id empty');
  }

  /* --------------------------------------------------------------
   *  УРОВЕНЬ 2 🥈 → PHP mail() Sendmail/Exim (работает у нас!)
   * ------------------------------------------------------------- */
  $mailOK = mm_phpmail_fallback($from, $to, $subject, $body, $fromName, $cc);
  mm_log('LEVEL-2 PHP mail() result = '.($mailOK ? 'TRUE ✅' : 'FALSE ❌'));
  if ($mailOK) {
    $deliveredBy[] = 'PHP mail() Sendmail';
    $hadAnyOK = true;
  }

  /* --------------------------------------------------------------
   *  УРОВЕНЬ 3 🥉 → 8 вариантов SMTP auto-detect
   *  (ТОЛЬКО ЕСЛИ УРОВЕНЬ 2 mail() НЕ СРАБОТАЛ!)
   * ------------------------------------------------------------- */
  if (!$mailOK) {
    $hosts = &$GLOBALS['SMTP_HOSTS'];
    $lastErr = 'SMTP fallback';
    foreach ($hosts as $cfg) {
      list($ok, $err) = mm_smtp_send_one($cfg, $from, $to, $subject, $body, $fromName, $cc);
      mm_log('LEVEL-3 SMTP ['.$cfg['label'].'] result:', array('ok'=>$ok, 'err'=>$err));
      if ($ok) {
        $deliveredBy[] = $cfg['label'];
        $hadAnyOK = true;
        break;
      }
      $lastErr = $cfg['label'].' → '.$err;
      @error_log('SMTP FAIL ['.$cfg['label'].']: '.$err);
    }
  }

  /* --------------------------------------------------------------
   *  ИТОГ: УСПЕХ ЕСЛИ ХОТЯ БЫ ОДИН КАНАЛ ДОСТАВИЛ
   *  (MAX работает 100%, почта — дубль. Если MAX ок но почта нет — всё равно успех!)
   * ------------------------------------------------------------- */
  if ($hadAnyOK) {
    mm_log('FINAL TRANSPORTS: '.implode(', ', $deliveredBy));
    return array(true, implode(' + ', $deliveredBy));
  }

  /* --------------------------------------------------------------
   *  УРОВЕНЬ 4 ⚠️ → ВСЁ СЛОМАЛОСЬ!
   * ------------------------------------------------------------- */
  mm_log('LEVEL-4 FAILED: all transports broken');
  return array(false, 'All 4 levels failed');
}

/* ===== ОТПРАВКА ===== */
$SUBJECT_RU = 'Заявка с сайта ' . $safeHost . ' — ' . $dtNow;
list($ok, $transportInfo) = mm_smtp_send(FROM_EMAIL, TO_EMAIL, $SUBJECT_RU, $body, FROM_NAME, CC_EMAIL);
mm_log('FINAL RESULT: ok='.($ok ? 'TRUE ✅' : 'FALSE ❌').' transport='.$transportInfo);

if (!$ok) {
  http_response_code(500);
  echo json_encode(array(
    'ok'       => false,
    'error'    => 'Temporary notification delivery error',
    'fallback' => true,
  ));
  exit;
}

echo json_encode(array('ok' => true));
