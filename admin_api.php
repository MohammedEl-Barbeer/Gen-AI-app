<?php
session_start();
header("Content-Type: application/json; charset=utf-8");

$baseDir = __DIR__;
$envPath = $baseDir . DIRECTORY_SEPARATOR . ".env";
$adminCode = "admin123";
if (file_exists($envPath)) {
    foreach (file($envPath, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) as $line) {
        if (str_starts_with(trim($line), "ADMIN_ACCESS_CODE=")) {
            $adminCode = trim(substr(trim($line), strlen("ADMIN_ACCESS_CODE=")));
        }
    }
}

$action = $_POST["action"] ?? ($_GET["action"] ?? "summary");

if ($action === "login") {
    $code = (string)($_POST["code"] ?? "");
    if (hash_equals($adminCode, $code)) {
        $_SESSION["admin_auth"] = true;
        echo json_encode(["ok" => true]);
    } else {
        http_response_code(401);
        echo json_encode(["ok" => false, "error" => "رمز الدخول غير صحيح."], JSON_UNESCAPED_UNICODE);
    }
    exit;
}

if ($action === "logout") {
    unset($_SESSION["admin_auth"]);
    echo json_encode(["ok" => true]);
    exit;
}

if (empty($_SESSION["admin_auth"])) {
    http_response_code(401);
    echo json_encode(["ok" => false, "error" => "الجلسة غير مصرح لها."], JSON_UNESCAPED_UNICODE);
    exit;
}

$venvPython = $baseDir . DIRECTORY_SEPARATOR . "venv" . DIRECTORY_SEPARATOR . "Scripts" . DIRECTORY_SEPARATOR . "python.exe";
$pythonExe = file_exists($venvPython) ? $venvPython : "python";

function run_py(string $pythonExe, string $baseDir, string $code): array {
    $cmd = escapeshellarg($pythonExe) . " -X utf8 -c " . escapeshellarg($code);
    $descriptors = [0 => ["pipe", "r"], 1 => ["pipe", "w"], 2 => ["pipe", "w"]];
    $proc = proc_open($cmd, $descriptors, $pipes, $baseDir);
    if (!is_resource($proc)) return ["ok" => false, "error" => "تعذر تشغيل بايثون."];
    fclose($pipes[0]);
    $out = stream_get_contents($pipes[1]);
    $err = stream_get_contents($pipes[2]);
    fclose($pipes[1]);
    fclose($pipes[2]);
    proc_close($proc);
    $json = json_decode($out, true);
    return is_array($json) ? $json : ["ok" => false, "error" => trim($err) ?: "خطأ في بايثون"];
}

if ($action === "upload_pdf") {
    if (!isset($_FILES["doc_file"]) || $_FILES["doc_file"]["error"] !== UPLOAD_ERR_OK) {
        http_response_code(400);
        echo json_encode(["ok" => false, "error" => "اختر ملفاً صالحاً."], JSON_UNESCAPED_UNICODE);
        exit;
    }
    $safeName = preg_replace("/[^A-Za-z0-9._-]/", "_", basename($_FILES["doc_file"]["name"]));
    $ext = strtolower(pathinfo($safeName, PATHINFO_EXTENSION));
    if (!in_array($ext, ["pdf", "md", "txt", "csv", "docx", "xlsx"], true)) {
        http_response_code(400);
        echo json_encode(["ok" => false, "error" => "الصيغ المسموحة: PDF, DOCX, XLSX, CSV, MD, TXT"], JSON_UNESCAPED_UNICODE);
        exit;
    }
    $docsDir = $baseDir . DIRECTORY_SEPARATOR . "data" . DIRECTORY_SEPARATOR . "docs";
    if (!is_dir($docsDir)) mkdir($docsDir, 0777, true);
    move_uploaded_file($_FILES["doc_file"]["tmp_name"], $docsDir . DIRECTORY_SEPARATOR . $safeName);

    $pyCode = "import sys, json; sys.path.insert(0, 'python_engine'); from ingest_pdf import rebuild_index; print(json.dumps(rebuild_index(), ensure_ascii=False))";
    echo json_encode(["ok" => true, "data" => run_py($pythonExe, $baseDir, $pyCode)], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($action === "delete_doc") {
    $file = basename((string)($_POST["file"] ?? ""));
    $target = $baseDir . DIRECTORY_SEPARATOR . "data" . DIRECTORY_SEPARATOR . "docs" . DIRECTORY_SEPARATOR . $file;
    if ($file !== "" && is_file($target)) unlink($target);
    $pyCode = "import sys, json; sys.path.insert(0, 'python_engine'); from ingest_pdf import rebuild_index; print(json.dumps(rebuild_index(), ensure_ascii=False))";
    echo json_encode(["ok" => true, "data" => run_py($pythonExe, $baseDir, $pyCode)], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($action === "clear_logs") {
    $pyCode = "import sys, json; sys.path.insert(0, 'python_engine'); from cost_tracker import clear_logs; print(json.dumps(clear_logs(), ensure_ascii=False))";
    echo json_encode(["ok" => true, "data" => run_py($pythonExe, $baseDir, $pyCode)], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($action === "save_policy") {
    $enabled = ($_POST["enabled"] ?? "1") === "1" ? "True" : "False";
    $maxReq = (int)($_POST["max_tokens_per_request"] ?? 1200);
    $dailyTok = (int)($_POST["daily_token_limit"] ?? 50000);
    $dailyCost = (float)($_POST["daily_cost_limit_usd"] ?? 2.0);
    $pyCode = "import sys, json; sys.path.insert(0, 'python_engine'); from cost_tracker import save_policy; print(json.dumps(save_policy({'enabled': $enabled, 'max_tokens_per_request': $maxReq, 'daily_token_limit': $dailyTok, 'daily_cost_limit_usd': $dailyCost})))";
    echo json_encode(["ok" => true, "data" => run_py($pythonExe, $baseDir, $pyCode)], JSON_UNESCAPED_UNICODE);
    exit;
}

$pyCode = "import sys, json; sys.path.insert(0, 'python_engine'); from cost_tracker import get_usage_summary; from pathlib import Path; docs=[p.name for p in Path('data/docs').glob('*') if p.is_file()]; print(json.dumps({'usage': get_usage_summary(), 'docs': docs}, ensure_ascii=False))";
echo json_encode(["ok" => true, "data" => run_py($pythonExe, $baseDir, $pyCode)], JSON_UNESCAPED_UNICODE);