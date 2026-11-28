function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
        "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;"
    }[c]));
}

function listHTML(items) {
    if (!items || !items.length) return "<li>No specific items detected.</li>";
    return items.map(x => `<li>${esc(x)}</li>`).join("");
}

function apiSummary(name, data) {
    let status = data?.status || "unknown";
    let detail = "";

    if (name === "VirusTotal") {
        const s = data.last_analysis_stats || {};
        detail = `Malicious: ${s.malicious ?? 0}, Suspicious: ${s.suspicious ?? 0}`;
    } else if (name === "AbuseIPDB") {
        detail = `Abuse score: ${data.abuse_confidence_score ?? "—"}%`;
    } else if (name === "PhishTank") {
        detail = `Database: ${data.in_database ?? "—"}, Verified: ${data.verified ?? "—"}`;
    } else if (name === "Safe Browsing") {
        detail = data.matches?.length ? `${data.matches.length} threat match(es)` : "No match returned";
    } else if (name === "URLhaus") {
        detail = `Threat: ${data.threat ?? "—"}, URL status: ${data.url_status ?? "—"}`;
    }

    return `<div class="api-card"><strong>${esc(name)}</strong><span>${esc(status)}</span><br><small>${esc(detail)}</small></div>`;
}

async function analyzeMessage() {
    const message = document.getElementById("message").value.trim();
    const url = document.getElementById("url").value.trim();
    const btn = document.getElementById("analyzeBtn");
    const error = document.getElementById("error");
    const result = document.getElementById("result");
    const spinner = document.getElementById("spinner");

    error.textContent = "";
    if (!message) {
        error.textContent = "Please enter a message.";
        return;
    }

    btn.disabled = true;
    spinner.classList.remove("hidden");

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({message, url})
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Analysis failed.");

        const a = data.assessment;
        document.getElementById("classification").textContent = a.classification;
        document.getElementById("score").textContent = a.risk_score;
        document.getElementById("reasons").innerHTML = listHTML(a.reasons);
        document.getElementById("phrases").innerHTML = listHTML(a.suspicious_phrases);
        document.getElementById("explanation").textContent = a.explanation;
        document.getElementById("recommendation").textContent = "⚠️ " + a.recommendation;

        const apis = data.apis;
        document.getElementById("apiCards").innerHTML =
            apiSummary("Safe Browsing", apis.safe_browsing) +
            apiSummary("VirusTotal", apis.virustotal) +
            apiSummary("AbuseIPDB", apis.abuseipdb) +
            apiSummary("PhishTank", apis.phishtank) +
            apiSummary("URLhaus", apis.urlhaus);

        result.classList.remove("hidden");
        result.scrollIntoView({behavior: "smooth"});
    } catch (e) {
        error.textContent = e.message;
    } finally {
        btn.disabled = false;
        spinner.classList.add("hidden");
    }
}
