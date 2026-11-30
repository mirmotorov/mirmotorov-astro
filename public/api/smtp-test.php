<?php
/**
 * smtp-test.php — МУЛЬТИ SMTP-ТЕСТ (Reg.ru shared)
 * Совместимо с PHP 5.6+ | После проверки — УДАЛИ!
 * Пробует 8+ вариантов SMTP подряд + PHP mail() fallback
 */
header('Content-Type: text/plain; charset=UTF-8');

/* ============ ОБЩИЕ НАСТРОЙКИ ============ */
define('SMTP_USER',  'booking@aodes-krasnoyarsk.ru');
define('SMTP_PASS',  'vfr4-bgt5-VFR4');
define('FROM_EMAIL', 'booking@aodes-krasnoyarsk.ru');
define('FROM_NAME',  'SMTP Test aodes-krasnoyarsk.ru');
define('TO_EMAIL',   'booking@aodes-krasnoyarsk.ru');

/* ============ СПИСОК SMTP-ХОСТОВ ДЛЯ ПЕРЕБОРА ============ */
$SMTP_HOSTS = array(
  array('host'=>'127.0.0.1', 'port'=>2525, 'crypto'=>'none', 'label'=>'127.0.0.1:2525 [NO AUTH]'),
  array('host'=>'127.0.0.1', 'port'=>587,  'crypto'=>'tls',  'label'=>'127.0.0.1:587 STARTTLS'),
  array('host'=>'127.0.0.1', 'port'=>2500, 'crypto'=>'none', 'label'=>'127.0.0.1:2500 alt'),
  array('host'=>'localhost', 'port'=>2525, 'crypto'=>'none', 'label'=>'localhost:2525 Exim alt'),
  array('host'=>'localhost', 'port'=>587,  'crypto'=>'tls',  'label'=>'localhost:587 submission'),
  array('host'=>'smtp.reg.ru','port'=>587, 'crypto'=>'tls',  'label'=>'smtp.reg.ru:587 tls'),
  array('host'=>'smtp.reg.ru','port'=>25,  'crypto'=>'none', 'label'=>'smtp.reg.ru:25 plain'),
  array('host'=>'smtp.reg.ru','port'=>465, 'crypto'=>'ssl',  'label'=>'smtp.reg.ru:465 ssl'),
);

echo "==========================================================\n";
echo " M U L T I   S M T P   T E S T — aodes-krasnoyarsk.ru\n";
echo "==========================================================\n";
echo " FROM:   ".FROM_EMAIL."\n";
echo " TO:     ".TO_EMAIL."\n\n";

/* ============ SMTP-отправитель процедурный ============ */
function mm_try_smtp($cfg, $from, $to, $subject, $body, $fromName='') {
  $host = $cfg['host']; $port = $cfg['port']; $crypto = $cfg['crypto'];
  $user = SMTP_USER; $pass = SMTP_PASS;

  $ctx = stream_context_create(array('ssl'=>array(
    'verify_peer'=>false,'verify_peer_name'=>false,'allow_self_signed'=>true
  )));
  if ($crypto === 'ssl') $transport = 'ssl://';
  else                   $transport = 'tcp://'; // none/tls

  $sock = @stream_socket_client(
    $transport.$host.':'.$port, $eno, $es, 15, STREAM_CLIENT_CONNECT, $ctx
  );
  if (!$sock) {
    echo "   ✗ CONNECT FAIL → $es (err $eno)\n";
    return false;
  }
  stream_set_timeout($sock, 18);

  function mm_r($s){ $r=''; while(!feof($s)){ $c=fgets($s,515); $r.=$c; if(isset($c[3])&&$c[3]===' ')break;} return trim($r); }
  function mm_w($s,$c,$expect=250){
    fwrite($s,$c."\r\n"); $r=mm_r($s); $code=(int)substr($r,0,3);
    echo "   << $c\n   >> $r\n";
    if ($expect>0 && $code!==$expect) { throw new Exception("expected $expect got $code: $r"); }
    return array($code,$r);
  }

  try {
    mm_r($sock);
    mm_w($sock, 'EHLO aodes-krasnoyarsk.ru');
    if ($crypto === 'tls') {
      mm_w($sock, 'STARTTLS', 220);
      stream_socket_enable_crypto($sock, true, STREAM_CRYPTO_METHOD_TLS_CLIENT);
      mm_w($sock, 'EHLO aodes-krasnoyarsk.ru');
    }
    // AUTH LOGIN — только если попросил 334
    list($ac,) = mm_w($sock, 'AUTH LOGIN', 0);
    if ($ac === 334) {
      mm_w($sock, base64_encode($user), 334);
      mm_w($sock, base64_encode($pass), 235);
    }
    mm_w($sock, 'MAIL FROM: <'.$from.'>');
    mm_w($sock, 'RCPT TO: <'.$to.'>');
    mm_w($sock, 'DATA', 354);

    $subjEnc = '=?UTF-8?B?'.base64_encode($subject).'?=';
    $fEnc = $fromName ? ('=?UTF-8?B?'.base64_encode($fromName).'?= <'.$from.'>') : '<'.$from.'>';
    $hdr  = "Date: ".date('r')."\r\n";
    $hdr .= "From: $fEnc\r\nTo: <$to>\r\nSubject: $subjEnc\r\n";
    $hdr .= "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n";
    $bodyS = preg_replace('/^\./m', '..', $body);
    fwrite($sock, $hdr."\r\n".$bodyS."\r\n.\r\n");
    $er = mm_r($sock); echo "   << . (DATA END)\n   >> $er\n";
    if ((int)substr($er,0,3)!==250) throw new Exception('DATA: '.$er);
    mm_w($sock, 'QUIT', 221);
    @fclose($sock);
    return true;
  } catch (Exception $e) {
    echo "   ✗ FAIL: ".$e->getMessage()."\n";
    if (is_resource($sock)) @fclose($sock);
    return false;
  }
}

/* ============ Фоллбэк: PHP mail() ============ */
function mm_try_phpmail($from, $to, $subject, $body, $fromName='') {
  echo "  → пробуем PHP mail()…\n";
  @ini_set('sendmail_from', $from);
  $subjEnc = '=?UTF-8?B?'.base64_encode($subject).'?=';
  $fEnc = $fromName ? ('=?UTF-8?B?'.base64_encode($fromName).'?= <'.$from.'>') : '<'.$from.'>';
  $hdr  = "From: $fEnc\r\n";
  $hdr .= "Reply-To: $from\r\n";
  $hdr .= "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n";
  $ok = @mail($to, $subjEnc, $body, $hdr, '-f '.$from);
  if ($ok) { echo "   ✅ PHP mail() вернул TRUE (письмо передано Sendmail/Exim)\n"; return true; }
  echo "   ✗ PHP mail() вернул FALSE\n";
  return false;
}

/* ============ MAIN LOOP — перебираем все варианты ============ */
$okIdx = -1; $usedLabel = '';
$SUBJ = 'SMTP MULTI-тест aodes-krasnoyarsk.ru '.date('H:i:s');
$BODY = "Это тестовое письмо с сайта aodes-krasnoyarsk.ru\nВремя: ".date('d.m.Y H:i:s')."\nЕсли ты это читаешь — ОДИН ИЗ SMTP ВАРИАНТОВ РАБОТАЕТ ✅\n\nПотом не забудь УДАЛИТЬ /api/smtp-test.php с хостинга!";

foreach ($SMTP_HOSTS as $i=>$cfg) {
  $n = $i+1;
  echo "[$n] ПРОБУЕМ: ".$cfg['label']."\n";
  $res = mm_try_smtp($cfg, FROM_EMAIL, TO_EMAIL, $SUBJ, $BODY, FROM_NAME);
  if ($res) { $okIdx = $i; $usedLabel = $cfg['label']; break; }
  echo "   — вариант не подошёл, идём дальше\n\n";
}

if ($okIdx === -1) {
  echo "———————————————————————————————————\n";
  echo "[".(count($SMTP_HOSTS)+1)."] ФОЛЛБЭК — PHP mail()\n";
  $mailOK = mm_try_phpmail(FROM_EMAIL, TO_EMAIL, $SUBJ, $BODY, FROM_NAME);
  if ($mailOK) { $usedLabel = 'PHP mail() (Sendmail/Exim)'; $okIdx = 999; }
}

echo "\n==========================================================\n";
echo "                Р Е З У Л Ь Т А Т\n";
echo "==========================================================\n";
if ($okIdx !== -1) {
  echo "✅ УСПЕХ! Рабочий вариант: $usedLabel\n\n";
  echo "→ Через 30–60 сек проверь ВХОДЯЩИЕ (или СПАМ) booking@aodes-krasnoyarsk.ru\n";
  echo "→ Если в СПАМ — открой → «Не спам»\n\n";
  echo "👉 СООБЩИ МНЕ ЭТУ СТРОЧКУ: $usedLabel\n";
  echo "   (я поставлю этот вариант первым в send-booking.php)\n\n";
  echo "⚠️  После проверки УДАЛИ smtp-test.php с хостинга!\n";
} else {
  echo "❌ ВСЕ 9 ВАРИАНТОВ НЕ СРАБОТАЛИ\n\n";
  echo "Что нужно сделать (одно из):\n";
  echo " a) ISPmanager → сайты → aodes-krasnoyarsk.ru → «Доступ по SMTP» → включи\n";
  echo " b) ISPmanager → Почта → booking@ → «SMTP-инструкции» → там будет ТОЧНЫЙ SMTP-сервер/порт\n";
  echo " c) Если там «localhost:2525» / «localhost:25» / AUTH нет — пришли мне скрин/текст\n";
  echo " d) Альтернатива — Formspree.io (100 заявок/мес бесплатно, без SMTP, только fetch)\n";
}
