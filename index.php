<!doctype html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>بوابة الطلاب | منظومة الاستعلام الأكاديمي الموحدة</title>
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230f2942'%3E%3Cpath d='M12 3L1 8l11 5 9-4.09V17h2V8L12 3zm-7 9.18V16c0 2.21 3.13 4 7 4s7-1.79 7-4v-3.82l-7 3.18-7-3.18z'/%3E%3C/svg%3E">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.rtl.min.css" rel="stylesheet">
    <link href="assets/css/style.css" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-dark app-header mb-4">
    <div class="container">
        <div class="d-flex align-items-center gap-2">
      <span class="brand-mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M12 3L1 8l11 5 9-4.09V17h2V8L12 3zm-7 9.18V16c0 2.21 3.13 4 7 4s7-1.79 7-4v-3.82l-7 3.18-7-3.18z"/></svg>
      </span>
            <span class="navbar-brand fw-semibold mb-0">منظومة الاستعلام الأكاديمي الموحدة</span>
        </div>
        <a href="admin.php" class="btn btn-sm btn-outline-light">إدارة المنظومة</a>
    </div>
</nav>

<main class="container pb-5">
    <div class="hero-banner d-flex align-items-center gap-3 mb-4">
        <div class="hero-graphic" aria-hidden="true">
            <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                <path d="M8 7h8M8 11h6"/>
            </svg>
        </div>
        <div>
            <h5 class="fw-bold mb-1">دليل اللائحة والمقررات</h5>
            <p class="text-secondary small mb-0">استعلم عن بنود اللائحة والمقررات الدراسية، أو راجع بيانات طالب تجريبية، مع عرض النتيجة أولاً ثم المواضع المطابقة أسفلها.</p>
        </div>
    </div>

    <div class="row g-4">
        <div class="col-lg-4">
            <div class="card">
                <div class="card-body p-4">
                    <div class="btn-group w-100 mb-3" role="group">
                        <button type="button" class="btn btn-primary active" id="tabRegBtn">اللائحة والمقررات</button>
                        <button type="button" class="btn btn-outline-primary" id="tabStudentBtn">بيانات طالب</button>
                    </div>
                    <div id="modeHint" class="purpose-note mb-3">
                        ابحث باسم المقرر أو كوده أو بند من اللائحة المعتمدة.
                    </div>
                    <form id="queryForm">
                        <label id="queryLabel" for="queryInput" class="form-label fw-semibold">سؤال أو كود مقرر</label>
                        <textarea id="queryInput" class="form-control mb-3" rows="3" placeholder="مثال: CS307 أو الحضور أو الساعات المعتمدة"></textarea>
                        <button id="submitBtn" type="submit" class="btn btn-primary w-100">عرض النتيجة</button>
                    </form>
                </div>
            </div>
        </div>

        <div class="col-lg-8">
            <div id="alertBox" class="alert alert-warning d-none"></div>
            <div id="resultCard" class="card d-none">
                <div class="card-body p-4">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <h6 class="fw-bold mb-0">النتيجة</h6>
                        <span id="statusBadge" class="score-pill"></span>
                    </div>
                    <div id="answerBox" class="answer-box mb-4" dir="auto"></div>

                    <div id="sourcesSection">
                        <h6 class="fw-bold mb-2">المواضع المطابقة في الملفات</h6>
                        <div id="sourcesBox"></div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</main>
<script src="assets/js/student.js"></script>
</body>
</html>