<?php
// public/api/tilda-redirect.php — Быстрый 301-маршрутизатор для старых /tproduct/ и /tpost/ URL Тильды
$reqUri = isset($_SERVER['REQUEST_URI']) ? $_SERVER['REQUEST_URI'] : '/';
$qPos = strpos($reqUri, '?');
$path = ($qPos !== false) ? substr($reqUri, 0, $qPos) : $reqUri;
$path = rawurldecode($path);
$path = '/' . ltrim($path, '/');
if ($path !== '/' && substr($path, -1) === '/') {
    $path = rtrim($path, '/');
}

$mapFile = __DIR__ . DIRECTORY_SEPARATOR . 'tilda-redirect-map.json';
$map = file_exists($mapFile) ? @json_decode(@file_get_contents($mapFile), true) : null;

$target = '';

if (is_array($map)) {
    // 0. Старые ссылки вида /parts/<1C-код> -> 301 на новый ЧПУ /parts/<артикул>
    if ($target === '' && strpos($path, '/parts/') === 0 && isset($map['old_codes'])) {
        $partSeg = substr($path, 7);
        if ($partSeg !== '' && strpos($partSeg, '/') === false && isset($map['old_codes'][$partSeg])) {
            $target = '/parts/' . $map['old_codes'][$partSeg];
        }
    }

    // 1. Точное совпадение URL карточки товара с Тильды -> конкретная запчасть /parts/[slug]
    if ($target === '' && isset($map['tp_exact'][$path])) {
        $target = $map['tp_exact'][$path];
    }

    // 2. Поиск OEM-артикула прямо в слаге /tproduct/NNN-NNN-артикул-...
    if ($target === '' && strpos($path, '/tproduct/') !== false && isset($map['articles'])) {
        $partsArr = explode('/tproduct/', $path, 2);
        $slug = isset($partsArr[1]) ? $partsArr[1] : '';
        $rest = preg_replace('/^\d+-\d+-/', '', $slug);
        $tokens = explode('-', strtolower($rest));
        $articles = $map['articles'];
        foreach (array(3, 2, 1) as $n) {
            if (count($tokens) >= $n) {
                $cand = preg_replace('/[^a-z0-9]/', '', implode('', array_slice($tokens, 0, $n)));
                if (strlen($cand) >= 4 && isset($articles[$cand])) {
                    $target = '/parts/' . $articles[$cand];
                    break;
                }
            }
        }
    }

    // 3. Поиск по самому длинному подходящему префиксу раздела/бренда
    if ($target === '' && isset($map['prefixes']) && is_array($map['prefixes'])) {
        $bestLen = -1;
        foreach ($map['prefixes'] as $pref => $dst) {
            $plen = strlen($pref);
            if ($plen > $bestLen && ($path === $pref || strpos($path, $pref . '/') === 0)) {
                $bestLen = $plen;
                $target = $dst;
            }
        }
    }
}

if ($target === '') {
    $target = '/catalog';
}

// Безопасное percent-кодирование кириллицы в пути для заголовка Location
$tQPos = strpos($target, '?');
$tPath = ($tQPos !== false) ? substr($target, 0, $tQPos) : $target;
$tQuery = ($tQPos !== false) ? substr($target, $tQPos) : '';
$segments = explode('/', $tPath);
$encodedPath = implode('/', array_map('rawurlencode', $segments));
if ($encodedPath === '') $encodedPath = '/';

$scheme = 'https';
$host = isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : '';
$location = ($host !== '') ? ($scheme . '://' . $host . $encodedPath . $tQuery) : ($encodedPath . $tQuery);

header('HTTP/1.1 301 Moved Permanently');
header('Location: ' . $location, true, 301);
exit;
