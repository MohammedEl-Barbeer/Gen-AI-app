<?php
header("Content-Type: application/json; charset=utf-8");

if ($_SERVER["REQUEST_METHOD"] !== "POST") {
    http_response_code(405);
    echo json_encode(["ok" => false, "error" => "الطريقة غير مسموحة."], JSON_UNESCAPED_UNICODE);
    exit;
}

$input = json_decode(file_get_contents("php://input"), true);
$mode = trim((string)($input["mode"] ?? "regulations"));
$query = trim((string)($input["query"] ?? ""));

if ($query === "") {
    http_response_code(400);
    echo json_encode(["ok" => false, "error" => "يرجى إدخال نص الاستعلام أو كود الطالب."], JSON_UNESCAPED_UNICODE);
    exit;
}

$baseDir = __DIR__;
$venvPython = $baseDir . DIRECTORY_SEPARATOR . "venv" . DIRECTORY_SEPARATOR . "Scripts" . DIRECTORY_SEPARATOR . "python.exe";
$pythonExe = file_exists($venvPython) ? $venvPython : "python";
$scriptPath = $baseDir . DIRECTORY_SEPARATOR . "python_engine" . DIRECTORY_SEPARATOR . "assistant.py";

$cmd = escapeshellarg($pythonExe) . " -X utf8 " . escapeshellarg($scriptPath);
$descriptors = [
    0 => ["pipe", "r"],
    1 => ["pipe", "w"],
    2 => ["pipe", "w"],
];

$proc = proc_open($cmd, $descriptors, $pipes, $baseDir);
if (!is_resource($proc)) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "تعذر تشغيل محرك بايثون."], JSON_UNESCAPED_UNICODE);
    exit;
}

fwrite($pipes[0], json_encode(["mode" => $mode, "query" => $query], JSON_UNESCAPED_UNICODE));
fclose($pipes[0]);

$stdout = stream_get_contents($pipes[1]);
$stderr = stream_get_contents($pipes[2]);
fclose($pipes[1]);
fclose($pipes[2]);
$exitCode = proc_close($proc);

$decoded = json_decode($stdout, true);
if (!is_array($decoded)) {
    http_response_code(500);
    echo json_encode([
        "ok" => false,
        "error" => "مخرج بايثون غير صالح.",
        "details" => trim($stderr) ?: (trim($stdout) ?: "Exit code: " . $exitCode),
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

echo json_encode($decoded, JSON_UNESCAPED_UNICODE);