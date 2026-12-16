
// ===============================================
// Dashboard Statistics
// ===============================================

async function loadDashboardStats() {
    try {
        const response = await fetch("/stats");

        if (!response.ok) {
            throw new Error("Unable to load statistics");
        }

        const data = await response.json();

        document.getElementById("total").innerText =
            data.total_requests ?? 0;

        // Display total PII entities, not just requests containing PII
        document.getElementById("pii").innerText =
            data.total_pii_entities ?? data.pii_found ?? 0;

        document.getElementById("blocked").innerText =
            data.threats_blocked ?? 0;

        document.getElementById("score").innerText =
            (data.security_score ?? 100) + "%";

    } catch (error) {
        console.error("Statistics Error:", error);
    }
}


// ===============================================
// Prompt Scanner
// ===============================================

async function scanPrompt() {

    const prompt = document.getElementById("prompt").value.trim();

    if (!prompt) {
        alert("Please enter a prompt.");
        return;
    }

    try {
        // Your earlier FastAPI route uses Form(...)
        const formData = new FormData();
        formData.append("prompt", prompt);

        const response = await fetch("/scan", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Scan Failed");
            return;
        }

        // Original and redacted prompts
        document.getElementById("originalPrompt").innerText =
            data.original_prompt ?? data.prompt ?? prompt;

        document.getElementById("redactedPrompt").innerText =
            data.redacted_prompt ?? "Not available";

        // PII Detection
        displayPII(data.pii ?? []);

        // Security status: support both response formats
        const security = data.prompt_injection ?? data.status ?? {};
        const safe = security.safe !== false;

        document.getElementById("scanStatus").innerHTML = safe
            ? '<span class="badge bg-success fs-5">🟢 SAFE</span>'
            : '<span class="badge bg-danger fs-5">🔴 BLOCKED</span>';

        // LLM Response
        document.getElementById("llmResponse").innerText =
            data.llm_response ?? "No LLM response available.";

        // Refresh dashboard after scanning
        await refreshDashboard();

    } catch (error) {
        console.error("Scan Error:", error);
        alert("Unable to connect to the server. Check your backend.");
    }
}


// ===============================================
// Display PII Badges
// ===============================================

function displayPII(pii) {

    const container = document.getElementById("piiFound");

    if (!Array.isArray(pii) || pii.length === 0) {
        container.innerHTML =
            '<span class="badge bg-success fs-6">✅ No PII Found</span>';
        return;
    }

    const icons = {
        PERSON: "👤",
        EMAIL_ADDRESS: "📧",
        PHONE_NUMBER: "📞",
        CREDIT_CARD: "💳",
        IP_ADDRESS: "🌐",
        LOCATION: "📍",
        DATE_TIME: "📅",
        URL: "🔗"
    };

    const colors = {
        PERSON: "primary",
        EMAIL_ADDRESS: "info",
        PHONE_NUMBER: "warning",
        CREDIT_CARD: "danger",
        IP_ADDRESS: "dark",
        LOCATION: "success",
        DATE_TIME: "secondary",
        URL: "info"
    };

    container.innerHTML = pii.map(item => {

        const entity = typeof item === "string"
            ? item
            : item.entity_type ?? item.entity ?? item.type ?? "PII";

        const icon = icons[entity] ?? "🔒";
        const color = colors[entity] ?? "secondary";

        return `<span class="badge bg-${color} m-1 fs-6">
                    ${icon} ${entity}
                </span>`;

    }).join("");
}


// ===============================================
// Load Audit Logs
// ===============================================

async function loadLogs() {

    try {
        const response = await fetch("/logs");

        if (!response.ok) {
            throw new Error("Unable to load audit logs");
        }

        const logs = await response.json();

        const table = document.getElementById("historyTable");
        table.innerHTML = "";

        if (!logs.length) {
            table.innerHTML = `
                <tr>
                    <td colspan="5" class="text-center text-muted">
                        No Audit Logs Available
                    </td>
                </tr>`;
            return;
        }

        logs.forEach(log => {

            const row = document.createElement("tr");

            const idCell = document.createElement("td");
            idCell.textContent = log.id;

            const promptCell = document.createElement("td");
            promptCell.textContent = log.prompt;

            const piiCell = document.createElement("td");
            const pii = parsePII(log.pii);

            if (pii.length === 0) {
                piiCell.innerHTML =
                    '<span class="badge bg-success">No PII</span>';
            } else {
                pii.forEach(item => {
                    const entity = typeof item === "string"
                        ? item
                        : item.entity_type ?? item.entity ?? item.type ?? "PII";

                    const badge = document.createElement("span");
                    badge.className = "badge bg-primary m-1";
                    badge.textContent = entity;
                    piiCell.appendChild(badge);
                });
            }

            const statusCell = document.createElement("td");
            const statusBadge = document.createElement("span");

            statusBadge.className =
                log.status === "SAFE"
                    ? "badge bg-success"
                    : "badge bg-danger";

            statusBadge.textContent = log.status ?? "UNKNOWN";
            statusCell.appendChild(statusBadge);

            const timeCell = document.createElement("td");
            timeCell.textContent = log.time ?? "";

            row.append(
                idCell,
                promptCell,
                piiCell,
                statusCell,
                timeCell
            );

            table.appendChild(row);
        });

    } catch (error) {
        console.error("Audit Logs Error:", error);
    }
}


// ===============================================
// Parse PII From Database
// ===============================================

function parsePII(value) {

    if (Array.isArray(value)) {
        return value;
    }

    if (!value || value === "[]") {
        return [];
    }

    try {
        const parsed = JSON.parse(value);
        return Array.isArray(parsed) ? parsed : [];
    } catch {
        try {
            const parsed = value
                .replace(/'/g, '"');

            const result = JSON.parse(parsed);
            return Array.isArray(result) ? result : [];
        } catch {
            return [];
        }
    }
}


// ===============================================
// Download Audit Logs
// ===============================================

function downloadLogs() {
    window.open("/export", "_blank");
}


// ===============================================
// Charts
// ===============================================

let statusChart = null;
let piiChart = null;

async function loadCharts() {

    try {
        const [chartResponse, statsResponse] = await Promise.all([
            fetch("/chart-data"),
            fetch("/stats")
        ]);

        if (!chartResponse.ok || !statsResponse.ok) {
            throw new Error("Unable to load chart data");
        }

        const chartData = await chartResponse.json();
        const statsData = await statsResponse.json();

        // Destroy previous charts before updating
        if (statusChart) statusChart.destroy();
        if (piiChart) piiChart.destroy();

        // Prompt Status Pie Chart
        statusChart = new Chart(
            document.getElementById("statusChart"),
            {
                type: "pie",
                data: {
                    labels: ["SAFE", "BLOCKED"],
                    datasets: [{
                        data: [
                            chartData.safe ?? 0,
                            chartData.blocked ?? 0
                        ],
                        backgroundColor: ["#28a745", "#dc3545"],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: "bottom"
                        }
                    }
                }
            }
        );

        // PII Entity Statistics Bar Chart
        const piiStats = statsData.pii_stats ?? {};

        const piiLabels = Object.keys(piiStats);
        const piiValues = Object.values(piiStats);

        piiChart = new Chart(
            document.getElementById("piiChart"),
            {
                type: "bar",
                data: {
                    labels: piiLabels.length ? piiLabels : ["No PII"],
                    datasets: [{
                        label: "Detected Entities",
                        data: piiLabels.length ? piiValues : [0],
                        backgroundColor: "#0d6efd",
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0
                            }
                        }
                    }
                }
            }
        );

    } catch (error) {
        console.error("Chart Error:", error);
    }
}


// ===============================================
// Search Audit Logs
// ===============================================

function searchLogs() {

    const filter = document
        .getElementById("searchBox")
        .value.toUpperCase();

    const rows = document
        .getElementById("historyTable")
        .getElementsByTagName("tr");

    for (let row of rows) {
        row.style.display =
            row.innerText.toUpperCase().includes(filter)
                ? ""
                : "none";
    }
}


// ===============================================
// Refresh Dashboard
// ===============================================

async function refreshDashboard() {

    await Promise.all([
        loadDashboardStats(),
        loadLogs(),
        loadCharts()
    ]);
}


// ===============================================
// Initialize Dashboard
// ===============================================

document.addEventListener("DOMContentLoaded", () => {
    refreshDashboard();

    // Automatically refresh every 10 seconds
    setInterval(refreshDashboard, 10000);
});
