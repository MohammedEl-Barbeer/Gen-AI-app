document.addEventListener("DOMContentLoaded", () => {
    const loginCard = document.getElementById("loginCard");
    const panel = document.getElementById("panel");
    const logoutBtn = document.getElementById("logoutBtn");

    async function refreshSummary() {
        const res = await fetch("admin_api.php?action=summary");
        if (res.status === 401) {
            loginCard.classList.remove("d-none");
            panel.classList.add("d-none");
            logoutBtn.classList.add("d-none");
            return;
        }
        const json = await res.json();
        if (!json.ok) return;

        loginCard.classList.add("d-none");
        panel.classList.remove("d-none");
        logoutBtn.classList.remove("d-none");

        const { usage, docs } = json.data;
        const p = usage.policy;
        document.getElementById("maxTokensReq").value = p.max_tokens_per_request;
        document.getElementById("dailyTokens").value = p.daily_token_limit;
        document.getElementById("dailyCost").value = p.daily_cost_limit_usd;
        document.getElementById("aiEnabled").checked = Boolean(p.enabled);

        const docsBox = document.getElementById("docsList");
        docsBox.innerHTML = "";
        if (!docs || docs.length === 0) docsBox.textContent = "Indexed files: None";
        else docs.forEach((name) => {
            const badge = document.createElement("span");
            badge.className = "badge text-bg-light border me-1 mb-1";
            badge.innerHTML = `${name} <button type="button" class="btn-close ms-1" style="font-size:0.65rem;" data-file="${name}"></button>`;
            docsBox.appendChild(badge);
        });

        const t = usage.today;
        document.getElementById("usageSummary").textContent =
            `Requests: ${t.requests} | Prompt: ${t.prompt_tokens} | Completion: ${t.completion_tokens} | Total: ${t.total_tokens} | Est. Cost: $${Number(t.cost_usd).toFixed(4)}`;

        const pct = Math.min(100, Math.round((t.total_tokens / Math.max(1, p.daily_token_limit)) * 100));
        const bar = document.getElementById("tokenBar");
        bar.style.width = `${pct}%`;
        bar.className = `progress-bar ${pct >= 90 ? "bg-danger" : (pct >= 70 ? "bg-warning" : "bg-primary")}`;

        const tbody = document.getElementById("logsBody");
        tbody.innerHTML = "";
        (usage.recent_logs || []).forEach((r) => {
            tbody.innerHTML +=
                `<tr><td>${String(r.timestamp || "").slice(11, 19)}</td><td>${r.query}</td><td>${r.status}</td>` +
                `<td>${r.prompt_tokens}</td><td>${r.completion_tokens}</td><td>${r.total_tokens}</td>` +
                `<td>$${Number(r.cost_usd).toFixed(4)}</td></tr>`;
        });
    }

    document.getElementById("docsList").addEventListener("click", async (e) => {
        const btn = e.target.closest("button[data-file]");
        if (!btn) return;
        const fd = new FormData();
        fd.append("action", "delete_doc");
        fd.append("file", btn.getAttribute("data-file"));
        await fetch("admin_api.php", { method: "POST", body: fd });
        refreshSummary();
    });

    document.getElementById("clearLogsBtn").addEventListener("click", async () => {
        const fd = new FormData();
        fd.append("action", "clear_logs");
        await fetch("admin_api.php", { method: "POST", body: fd });
        refreshSummary();
    });

    logoutBtn.addEventListener("click", async () => {
        const fd = new FormData();
        fd.append("action", "logout");
        await fetch("admin_api.php", { method: "POST", body: fd });
        refreshSummary();
    });

    document.getElementById("loginForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const fd = new FormData();
        fd.append("action", "login");
        fd.append("code", document.getElementById("adminCode").value);
        const res = await fetch("admin_api.php", { method: "POST", body: fd });
        if (res.ok) refreshSummary();
        else alert("Invalid access code.");
    });

    document.getElementById("uploadForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const fd = new FormData(e.target);
        fd.append("action", "upload_pdf");
        const res = await fetch("admin_api.php", { method: "POST", body: fd });
        const json = await res.json();
        alert(json.ok ? `Indexed ${json.data.chunks_count} chunks.` : json.error);
        refreshSummary();
    });

    document.getElementById("policyForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const fd = new FormData();
        fd.append("action", "save_policy");
        fd.append("max_tokens_per_request", document.getElementById("maxTokensReq").value);
        fd.append("daily_token_limit", document.getElementById("dailyTokens").value);
        fd.append("daily_cost_limit_usd", document.getElementById("dailyCost").value);
        fd.append("enabled", document.getElementById("aiEnabled").checked ? "1" : "0");
        await fetch("admin_api.php", { method: "POST", body: fd });
        refreshSummary();
    });

    refreshSummary();
});