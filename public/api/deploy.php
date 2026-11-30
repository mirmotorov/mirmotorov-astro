<?php
// public/api/deploy.php — Быстрая серверная распаковка обновлений сайта Мир Моторов
ini_set('display_errors', 1);
error_reporting(E_ALL);
set_time_limit(300);

header('Content-Type: application/json; charset=utf-8');

function mm_safe_equals($expected, $actual) {
    if (function_exists('hash_equals')) {
        return hash_equals($expected, $actual);
    }
    if (strlen($expected) !== strlen($actual)) {
        return false;
    }
    $diff = 0;
    for ($i = 0; $i < strlen($expected); $i++) {
        $diff |= ord($expected[$i]) ^ ord($actual[$i]);
    }
    return $diff === 0;
}

$secretFile = __DIR__ . '/deploy-secret.php';
$SECRET_TOKEN = file_exists($secretFile) ? trim((string)(include $secretFile)) : (getenv('DEPLOY_TOKEN') ? getenv('DEPLOY_TOKEN') : '');
if ($SECRET_TOKEN === '' || !isset($_GET['token']) || !mm_safe_equals($SECRET_TOKEN, (string)$_GET['token'])) {
    http_response_code(403);
    echo json_encode(['error' => 'Invalid token']);
    exit;
}

$rootDir = realpath(__DIR__ . '/..');
$zipFile = $rootDir . '/deploy_package.zip';
$tarFile = $rootDir . '/deploy_package.tar';

$result = ['status' => 'ok', 'files_extracted' => 0];

if (file_exists($zipFile)) {
    if (class_exists('ZipArchive')) {
        $zip = new ZipArchive();
        if ($zip->open($zipFile) === TRUE) {
            $result['files_extracted'] = $zip->numFiles;
            $zip->extractTo($rootDir);
            $zip->close();
            @unlink($zipFile);
            $result['format'] = 'zip';
            echo json_encode($result);
            exit;
        } else {
            http_response_code(500);
            echo json_encode(['error' => 'Failed to open zip archive']);
            exit;
        }
    } else {
        // Fallback to shell unzip
        @exec("unzip -o '$zipFile' -d '$rootDir'", $output, $ret);
        @unlink($zipFile);
        echo json_encode(['status' => 'ok', 'format' => 'unzip_shell', 'ret' => $ret]);
        exit;
    }
} elseif (file_exists($tarFile)) {
    try {
        $phar = new PharData($tarFile);
        $result['files_extracted'] = $phar->count();
        $phar->extractTo($rootDir, null, true);
        @unlink($tarFile);
        $result['format'] = 'tar';
        echo json_encode($result);
        exit;
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(['error' => $e->getMessage()]);
        exit;
    }
} else {
    echo json_encode(['error' => 'No deploy_package.zip or deploy_package.tar found in root directory']);
    exit;
}
