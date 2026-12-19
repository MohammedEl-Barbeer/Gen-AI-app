<?php
session_start();
$isAuthed = !empty($_SESSION["admin_auth"]);
?>
<!doctype html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>الإدارة | منظومة الاستعلام الأكاديمي الموحدة</title>
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230f2942'%3E%3Cpath d='M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z'/%3E%3C/svg%3E">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.rtl.min.css" rel="stylesheet">
    <link href="assets/css/style.css" rel="stylesheet">
</head>
<body class="admin-theme">
<nav class="navbar navbar-dark app-header mb-4">
    <div class="container">
        <span class="navbar-brand fw-semibold mb-0"> الإدارة | منظومة الاستعلام الأكاديمي الموحدة</span>
        <div class="d-flex gap-2">
            <a href="index.php" class="btn btn-sm btn-outline-light">البوابة الطالبية</a>
            <button id="logoutBtn" type="button" class="btn btn-sm btn-warning d-none">Logout</button>
        </div>
    </div>
</nav>
<main class="container pb-5">
    <div id="loginCard" class="card mx-auto <?= $isAuthed ? 'd-none' : '' ?>" style="max-width:430px;">
        <div class="card-body p-4">
            <h5 class="fw-bold mb-2">Admin Access</h5>
            <form id="loginForm">
                <input id="adminCode" type="password" class="form-control mb-3" placeholder="ADMIN_ACCESS_CODE" required>
                <button class="btn btn-primary w-100" type="submit">Unlock Panel</button>
            </form>
        </div>
    </div>

    <div id="panel" class="<?= $isAuthed ? '' : 'd-none' ?>">
        <div class="row g-4 mb-4">
            <div class="col-md-6">
                <div class="card h-100"><div class="card-body p-4">
                        <h6 class="fw-bold mb-2">Upload Knowledge Files</h6>
                        <div class="purpose-note mb-3">الغرض: رفع ملفات اللائحة والمقررات (PDF, DOCX, XLSX, CSV, MD, TXT) إلى <code>data/docs</code> وإعادة الفهرسة.</div>
                        <form id="uploadForm" enctype="multipart/form-data">
                            <input type="file" name="doc_file" accept=".pdf,.docx,.xlsx,.csv,.md,.txt" class="form-control mb-3" required>
                            <button class="btn btn-primary" type="submit">Upload &amp; Re-Index</button>
                        </form>
                        <div id="docsList" class="small mt-3"></div>
                    </div></div>
            </div>
            <div class="col-md-6">
                <div class="card h-100"><div class="card-body p-4">
                        <h6 class="fw-bold mb-2">Token &amp; Cost Controls</h6>
                        <form id="policyForm" class="row g-2">
                            <div class="col-6">
                                <label class="form-label small fw-semibold">max_tokens_per_request</label>
                                <input id="maxTokensReq" type="number" class="form-control" value="1200">
                                <div class="form-text">الحد الأقصى لحجم السياق/الإجابة في الطلب الواحد.</div>
                            </div>
                            <div class="col-6">
                                <label class="form-label small fw-semibold">daily_token_limit</label>
                                <input id="dailyTokens" type="number" class="form-control" value="50000">
                                <div class="form-text">سقف التوكنز اليومي قبل إيقاف الاستعلامات.</div>
                            </div>
                            <div class="col-6">
                                <label class="form-label small fw-semibold">daily_cost_limit_usd</label>
                                <input id="dailyCost" type="number" step="0.05" class="form-control" value="2.00">
                                <div class="form-text">الميزانية التقديرية اليومية بالدولار.</div>
                            </div>
                            <div class="col-6 d-flex align-items-center">
                                <div class="form-check">
                                    <input id="aiEnabled" class="form-check-input" type="checkbox" checked>
                                    <label class="form-check-label small fw-semibold" for="aiEnabled">enabled</label>
                                    <div class="form-text">تشغيل أو إيقاف النظام.</div>
                                </div>
                            </div>
                            <div class="col-12 mt-2"><button class="btn btn-dark w-100" type="submit">Save Policy</button></div>
                        </form>
                    </div></div>
            </div>
        </div>

        <div class="card"><div class="card-body p-4">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <h6 class="fw-bold mb-0">Usage &amp; Token Log</h6>
                    <button id="clearLogsBtn" type="button" class="btn btn-sm btn-outline-danger">Clear Logs</button>
                </div>
                <div id="usageSummary" class="mb-2 fw-medium"></div>
                <div class="progress mb-3" style="height:8px;"><div id="tokenBar" class="progress-bar" style="width:0%;"></div></div>
                <div class="table-responsive">
                    <table class="table table-sm align-middle">
                        <thead><tr><th>Time</th><th>Query</th><th>Status</th><th>Prompt</th><th>Completion</th><th>Total</th><th>Cost</th></tr></thead>
                        <tbody id="logsBody"></tbody>
                    </table>
                </div>
            </div></div>
    </div>
</main>
<script src="assets/js/admin.js"></script>
</body>
</html>