function escapeHtml(text) {
    return String(text || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

document.addEventListener("DOMContentLoaded", () => {
    let currentMode = "regulations";
    const tabRegBtn = document.getElementById("tabRegBtn");
    const tabStudentBtn = document.getElementById("tabStudentBtn");
    const modeHint = document.getElementById("modeHint");
    const queryLabel = document.getElementById("queryLabel");
    const queryInput = document.getElementById("queryInput");
    const form = document.getElementById("queryForm");
    const alertBox = document.getElementById("alertBox");
    const resultCard = document.getElementById("resultCard");
    const submitBtn = document.getElementById("submitBtn");

    function setMode(mode) {
        currentMode = mode;
        if (mode === "student") {
            tabStudentBtn.classList.replace("btn-outline-primary", "btn-primary");
            tabRegBtn.classList.replace("btn-primary", "btn-outline-primary");
            modeHint.textContent = "مراجعة المتوسط والتقدير وحالة الطالب التجريبية من السجلات المتاحة.";
            queryLabel.textContent = "رقم الطالب أو الاسم";
            queryInput.rows = 1;
            queryInput.placeholder = "مثال: S103 أو Omar Hassan";
        } else {
            tabRegBtn.classList.replace("btn-outline-primary", "btn-primary");
            tabStudentBtn.classList.replace("btn-primary", "btn-outline-primary");
            modeHint.textContent = "ابحث باسم المقرر أو كوده أو بند من اللائحة المعتمدة.";
            queryLabel.textContent = "سؤال أو كود مقرر";
            queryInput.rows = 3;
            queryInput.placeholder = "مثال: CS307 أو الحضور أو الساعات المعتمدة";
        }
    }

    tabRegBtn.addEventListener("click", () => setMode("regulations"));
    tabStudentBtn.addEventListener("click", () => setMode("student"));

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        alertBox.classList.add("d-none");
        submitBtn.disabled = true;

        try {
            const res = await fetch("api.php", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ mode: currentMode, query: queryInput.value }),
            });
            const json = await res.json();
            if (!res.ok || !json.ok) {
                throw new Error(json.error || "تعذر إتمام الطلب.");
            }

            const d = json.data || {};
            const badgeMap = {
                matched: "من الملفات المعتمدة",
                not_found: "غير متوفر في الملفات",
                quota_blocked: "الخدمة متوقفة مؤقتاً",
            };
            document.getElementById("statusBadge").textContent = badgeMap[d.status] || "";

            const rawText = (d.summary_card && d.summary_card.text) || d.answer || "";
            const friendlyText = d.status === "not_found"
                ? "لا توجد معلومة مطابقة لهذا الاستعلام في الملفات المعتمدة حالياً."
                : rawText;

            document.getElementById("answerBox").innerHTML = escapeHtml(friendlyText).replace(/\n/g, "<br>");

            const sourcesSection = document.getElementById("sourcesSection");
            const sourcesBox = document.getElementById("sourcesBox");
            sourcesBox.innerHTML = "";

            if (currentMode === "regulations" && Array.isArray(d.sources) && d.sources.length > 0) {
                sourcesSection.classList.remove("d-none");
                d.sources.forEach((s, idx) => {
                    const div = document.createElement("div");
                    div.className = "source-chip";
                    div.innerHTML =
                        `<div class="d-flex justify-content-between align-items-center mb-1">` +
                        `<strong>موضع ${idx + 1} — ${escapeHtml(s.source)} (صفحة ${escapeHtml(s.page)})</strong>` +
                        `<span class="score-pill">تطابق ${escapeHtml(s.score)}</span></div>` +
                        `<div class="text-secondary" dir="auto">${escapeHtml(s.text)}</div>`;
                    sourcesBox.appendChild(div);
                });
            } else {
                sourcesSection.classList.add("d-none");
            }

            resultCard.classList.remove("d-none");
        } catch (err) {
            alertBox.textContent = err.message;
            alertBox.classList.remove("d-none");
        } finally {
            submitBtn.disabled = false;
        }
    });
});