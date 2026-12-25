"""Dark-mode interactive HTML funnel page for /eu-ai-act-checker."""
from __future__ import annotations

EU_CHECKER_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Free EU AI Act Article 50 &amp; EmpCo Anti-Greenwashing Checker | F Labs</title>
  <meta name="description" content="Instant website pre-screening for EU AI Act Article 50 (enforced Aug 2, 2026) and EU EmpCo anti-greenwashing rules (enforced Sept 27, 2026). Fines up to EUR 15M or 4% turnover." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#facc15; --ok:#34d399; --bad:#f87171; --cy:#38bdf8; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:960px; margin:0 auto; padding:28px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#2b2410; color:var(--acc); font-size:12px; font-weight:700; letter-spacing:.04em; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 18px; color:var(--mut); }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:12px; }
    input[type=text], textarea { width:100%; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:10px; padding:10px 12px; font-size:14px; }
    textarea { min-height:110px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:14px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--acc); color:#111827; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    .btn-ok { background:#10b981; color:#052e16; font-weight:700; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; }
    .scorebox { display:flex; align-items:center; gap:18px; flex-wrap:wrap; }
    .big { font-size:44px; font-weight:800; line-height:1; }
    .flag { padding:9px 12px; border-radius:8px; background:#1f1419; border-left:4px solid var(--bad); margin-top:8px; font-size:14px; }
    .cta { background:linear-gradient(135deg,#1f1c10,#111d30); border:1px solid #facc1544; }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--cy); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">EU 2026 ENFORCEMENT &middot; ARTICLE 50 + EMPCO/ECGT</span>
    <h1>EU AI Act &amp; Anti-Greenwashing Website Checker</h1>
    <p class="sub">Screen any public URL (or raw HTML) for <b>EU AI Act Article 50</b> chatbot/synthetic media transparency rules (enforced Aug 2, 2026; up to EUR 15M / 3% fine) and <b>EU EmpCo Directive 2024/825</b> banned green claims (enforced Sept 27, 2026; at least 4% fine).</p>

    <div class="card">
      <div class="row">
        <input id="urlInput" type="text" placeholder="https://example.com (leave empty to audit HTML below)" style="flex:1;min-width:240px;" />
        <button class="btn-pri" onclick="runAudit()">Run Free Audit</button>
      </div>
      <div class="row">
        <span style="font-size:13px;color:var(--mut);">Or test sample HTML:</span>
        <button class="btn-sec" onclick="loadRisky()">High-Risk Chatbot + Greenwashing</button>
        <button class="btn-sec" onclick="loadClean()">Compliant EU Website</button>
      </div>
      <textarea id="htmlInput" placeholder="Optional raw HTML snippet (audited directly without fetching)..."></textarea>
      <div id="err" style="color:var(--bad);font-size:13px;margin-top:6px;"></div>
    </div>

    <div id="result" style="display:none;">
      <div class="card">
        <div class="scorebox">
          <div id="scoreBig" class="big">--</div>
          <div>
            <div id="gradeText" style="font-size:18px;font-weight:700;"></div>
            <div id="riskText" style="color:var(--mut);font-size:14px;"></div>
          </div>
          <div style="margin-left:auto;display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn-ok" onclick="downloadEuShareCard()">Download Share Card (PNG)</button>
            <button class="btn-sec" onclick="copyMd()">Copy Markdown Report</button>
          </div>
        </div>
      </div>

      <div class="grid">
        <div class="card">
          <h3 style="margin:0 0 6px;">EU AI Act Article 50</h3>
          <div id="aiSummary" style="font-size:14px;color:#cbd5e1;"></div>
        </div>
        <div class="card">
          <h3 style="margin:0 0 6px;">EU EmpCo Anti-Greenwashing</h3>
          <div id="empcoSummary" style="font-size:14px;color:#cbd5e1;"></div>
        </div>
      </div>

      <div class="card">
        <h3 style="margin:0 0 6px;">Critical Compliance Flags</h3>
        <div id="flagsBox"></div>
      </div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--acc);">Need Bulk URL Scanning, Scheduled CI/CD Audits, or MCP Access?</h3>
      <p style="margin:0 0 12px;color:#cbd5e1;font-size:14px;">Run automated scans across 500+ product pages or integrate directly into Claude / Cursor / n8n / Make.</p>
      <div class="row" style="margin-bottom:0;">
        <a class="btn btn-ok" href="https://apify.com/deft_pumice/eu-ai-act-article50-auditor" target="_blank" rel="noopener">Apify: EU AI Act Actor ($0.02/URL) &rarr;</a>
        <a class="btn btn-ok" href="https://apify.com/deft_pumice/eu-empco-greenwashing-auditor" target="_blank" rel="noopener">Apify: EmpCo Actor ($0.02/URL) &rarr;</a>
        <a class="btn btn-sec" href="https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api" target="_blank" rel="noopener">RapidAPI ($19/mo)</a>
      </div>
    </div>

    <footer>Automated technical pre-screening only &middot; Not formal legal advice &middot; <a href="/">F Labs Hub</a> &middot; <a href="/site-audit">5-in-1 Site Audit</a></footer>
  </div>

<script>
let lastMd = "";
let lastAuditData = null;
let lastTargetLabel = "Sample HTML";

function loadRisky() {
  document.getElementById("urlInput").value = "";
  document.getElementById("htmlInput").value = '<html><head><script src="https://www.chatbase.co/embed.min.js"><\\/script></head><body><h1>100% Carbon Neutral Eco-Friendly Store</h1><p>Climate neutral shipping via tree planting carbon offsets.</p></body></html>';
  runAudit();
}

function loadClean() {
  document.getElementById("urlInput").value = "";
  document.getElementById("htmlInput").value = '<html><body><h1>Standard EU Industrial Supplier</h1><p>ISO 14001 certified manufacturing. Transparent technical datasheets and human customer support.</p></body></html>';
  runAudit();
}

async function runAudit() {
  const err = document.getElementById("err");
  err.textContent = "";
  const url = document.getElementById("urlInput").value.trim();
  const html = document.getElementById("htmlInput").value.trim();
  const body = url ? { url, check_linked_pages: true, compact_output: true } : { url: "inline://html", html, compact_output: true };
  if (!url && !html) { err.textContent = "Enter a public URL or click a sample HTML button."; return; }
  try {
    const res = await fetch("/v1/free/eu-audit", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body) });
    const d = await res.json();
    if (!res.ok) { err.textContent = d.detail || "Audit error."; return; }
    const sc = d.overall_compliance_score;
    const sb = document.getElementById("scoreBig");
    sb.textContent = sc;
    sb.style.color = sc >= 75 ? "var(--ok)" : (sc >= 55 ? "var(--acc)" : "var(--bad)");
    document.getElementById("gradeText").textContent = "Grade " + d.overall_grade + " (" + d.total_actionable_issues + " issue(s))";
    document.getElementById("riskText").textContent = "Overall Risk: " + String(d.overall_risk_level).toUpperCase();
    const ai = d.ai_act_article50 || {};
    const em = d.empco_anti_greenwashing || {};
    document.getElementById("aiSummary").innerHTML = `Score: <b>${ai.compliance_score}/100</b> (${ai.findings_count} findings)<br>Chatbots detected: <b>${(ai.ai_chatbots_detected||[]).join(", ") || "None"}</b><br>Upfront disclosure: <b>${ai.upfront_chatbot_disclosure_found ? "Yes" : "No"}</b>`;
    document.getElementById("empcoSummary").innerHTML = `Score: <b>${em.compliance_score}/100</b> (${em.findings_count} findings)<br>Offset carbon-neutral risk: <b>${em.offset_neutrality_risk ? "YES (Blacklisted)" : "No"}</b><br>Generic eco claims: <b>${(em.generic_green_claims_found||[]).join(", ") || "None"}</b>`;
    const fb = document.getElementById("flagsBox");
    fb.innerHTML = "";
    const flags = d.critical_flags || [];
    if (!flags.length) {
      fb.innerHTML = '<div style="color:var(--ok);font-weight:600;">No critical Article 50 / EmpCo flags detected in this pass.</div>';
    } else {
      flags.forEach(fl => { const div = document.createElement("div"); div.className = "flag"; div.textContent = fl; fb.appendChild(div); });
    }
    lastMd = `# EU 2026 Compliance Pre-Screen\\n- Score: ${sc}/100 (Grade ${d.overall_grade})\\n- Risk: ${d.overall_risk_level}\\n- Flags: ${flags.join("; ") || "None"}\\n- Bulk scan: https://apify.com/deft_pumice/eu-ai-act-article50-auditor`;
    lastAuditData = d;
    lastTargetLabel = url || "Inline HTML Sample";
    document.getElementById("result").style.display = "block";
  } catch (e) { err.textContent = "Error: " + e.message; }
}

function downloadEuShareCard() {
  if (!lastAuditData) return;
  const d = lastAuditData;
  const ai = d.ai_act_article50 || {};
  const em = d.empco_anti_greenwashing || {};
  const flags = d.critical_flags || [];
  const cv = document.createElement("canvas");
  cv.width = 1200;
  cv.height = 630;
  const ctx = cv.getContext("2d");

  ctx.fillStyle = "#0b0f19";
  ctx.fillRect(0, 0, 1200, 630);
  const grad = ctx.createLinearGradient(0, 0, 1200, 630);
  grad.addColorStop(0, "rgba(250,204,21,0.12)");
  grad.addColorStop(1, "rgba(56,189,248,0.10)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1200, 630);
  ctx.strokeStyle = "#243047";
  ctx.lineWidth = 2;
  ctx.strokeRect(28, 28, 1144, 574);

  ctx.fillStyle = "#facc15";
  ctx.font = "700 20px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText("F LABS  \u00B7  EU 2026 COMPLIANCE PRE-SCREEN", 64, 84);

  const sc = d.overall_compliance_score;
  const scCol = sc >= 75 ? "#34d399" : (sc >= 55 ? "#facc15" : "#f87171");
  ctx.fillStyle = scCol;
  ctx.font = "800 120px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText(String(sc), 64, 224);

  ctx.fillStyle = "#e5ecff";
  ctx.font = "700 36px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText("Grade " + d.overall_grade + " / 100  \u00B7  Risk: " + String(d.overall_risk_level).toUpperCase(), 290, 166);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "500 22px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText("Target: " + String(lastTargetLabel).slice(0, 56), 290, 210);

  // Side-by-side boxes
  const drawBox = (x, title, score, line1, line2, accent) => {
    ctx.fillStyle = "#121826";
    ctx.fillRect(x, 272, 520, 200);
    ctx.strokeStyle = accent;
    ctx.lineWidth = 2;
    ctx.strokeRect(x, 272, 520, 200);
    ctx.fillStyle = accent;
    ctx.font = "700 22px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
    ctx.fillText(title, x + 28, 316);
    ctx.fillStyle = "#e5ecff";
    ctx.font = "800 54px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
    ctx.fillText(String(score) + "/100", x + 28, 382);
    ctx.fillStyle = "#cbd5e1";
    ctx.font = "500 20px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
    ctx.fillText(line1, x + 28, 422);
    ctx.fillText(line2, x + 28, 452);
  };

  drawBox(
    64, "EU AI Act Article 50", ai.compliance_score ?? "--",
    "Findings: " + (ai.findings_count ?? 0) + "  |  Disclosure: " + (ai.upfront_chatbot_disclosure_found ? "Yes" : "No"),
    "Chatbots: " + (((ai.ai_chatbots_detected || []).join(", ")) || "None").slice(0, 34),
    "#38bdf8"
  );
  drawBox(
    616, "EU EmpCo Anti-Greenwashing", em.compliance_score ?? "--",
    "Findings: " + (em.findings_count ?? 0) + "  |  Offset Risk: " + (em.offset_neutrality_risk ? "YES" : "No"),
    "Claims: " + (((em.generic_green_claims_found || []).join(", ")) || "None").slice(0, 36),
    "#34d399"
  );

  ctx.fillStyle = "#f87171";
  ctx.font = "700 22px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText("Critical Flags Detected: " + flags.length + "   |   Actionable Issues: " + (d.total_actionable_issues ?? 0), 64, 522);

  ctx.fillStyle = "#38bdf8";
  ctx.font = "600 20px ui-monospace, SFMono-Regular, Menlo, monospace";
  ctx.fillText("eu-compliance-suite-api-w9d7.vercel.app/eu-ai-act-checker", 64, 568);
  ctx.fillStyle = "#64748b";
  ctx.font = "500 18px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.textAlign = "right";
  ctx.fillText("Technical Pre-Screen (Not Legal Advice)", 1136, 568);

  const a = document.createElement("a");
  a.href = cv.toDataURL("image/png");
  a.download = "flabs-eu-compliance-scorecard.png";
  a.click();
}

function copyMd() {
  if (lastMd && navigator.clipboard) navigator.clipboard.writeText(lastMd).then(() => alert("Markdown copied!"));
}

loadRisky();
</script>
</body>
</html>"""
