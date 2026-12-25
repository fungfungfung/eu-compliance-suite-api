"""Pure client-side AI Prompt PII & Secret Redactor (/prompt-shield)."""
from __future__ import annotations

PROMPT_SHIELD_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>PromptShield — Zero-Upload AI Prompt PII &amp; Secret Redactor | F Labs</title>
  <meta name="description" content="Redact emails, phone numbers, API keys, JWTs, credit cards, IPs, and HKID/SSN patterns before pasting prompts into ChatGPT, Claude, or Gemini. 100% browser-local." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#38bdf8; --ok:#34d399; --am:#f59e0b; --bad:#f87171; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:980px; margin:0 auto; padding:28px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#0b2a22; color:var(--ok); font-size:12px; font-weight:700; letter-spacing:.04em; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 18px; color:var(--mut); }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:12px; }
    .grid2 { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:14px; }
    textarea { width:100%; min-height:200px; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:10px; padding:12px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12.5px; }
    label.chk { display:inline-flex; align-items:center; gap:6px; font-size:13px; color:#cbd5e1; background:#090d16; border:1px solid var(--line); padding:5px 10px; border-radius:8px; cursor:pointer; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:13.5px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--ok); color:#052e16; font-weight:700; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    .btn-am { background:var(--am); color:#111827; font-weight:700; }
    .pill { display:inline-block; padding:3px 9px; border-radius:999px; font-size:12px; font-weight:700; background:#2b161b; color:var(--bad); margin-right:6px; }
    .pill.zero { background:#0b2a22; color:var(--ok); }
    .cta { background:linear-gradient(135deg,#0f2a22,#14213d); border:1px solid #34d39955; }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--acc); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">100% BROWSER-LOCAL &middot; ZERO DATA UPLOAD</span>
    <h1>PromptShield — AI Prompt PII &amp; Secret Redactor</h1>
    <p class="sub">Scrub emails, phone numbers, HKID/SSN patterns, credit cards, API keys, JWTs, and IPs <b>before</b> pasting into ChatGPT, Claude, or Gemini — then restore placeholders locally when you get the AI reply back.</p>

    <div class="card">
      <div class="row">
        <span style="font-size:13px;color:var(--mut);">Load Demo:</span>
        <button class="btn-sec" onclick="loadDemo('devops')">DevOps .env Leak</button>
        <button class="btn-sec" onclick="loadDemo('sw')">Social Work Note (HK/TW)</button>
        <button class="btn-sec" onclick="loadDemo('eu')">EU Support Ticket</button>
      </div>
      <div class="row">
        <label class="chk"><input type="checkbox" id="cEmail" checked onchange="redact()"> Emails</label>
        <label class="chk"><input type="checkbox" id="cPhone" checked onchange="redact()"> Phones</label>
        <label class="chk"><input type="checkbox" id="cKey" checked onchange="redact()"> API Keys / Tokens</label>
        <label class="chk"><input type="checkbox" id="cJwt" checked onchange="redact()"> JWTs</label>
        <label class="chk"><input type="checkbox" id="cCard" checked onchange="redact()"> Cards</label>
        <label class="chk"><input type="checkbox" id="cId" checked onchange="redact()"> HKID / SSN</label>
        <label class="chk"><input type="checkbox" id="cIp" checked onchange="redact()"> IPv4</label>
      </div>
      <div class="grid2">
        <div>
          <div style="font-size:13px;color:var(--mut);margin-bottom:4px;">1. Raw Prompt (stays on your device)</div>
          <textarea id="rawIn" oninput="redact()" placeholder="Paste raw logs, emails, or case notes here..."></textarea>
        </div>
        <div>
          <div style="font-size:13px;color:var(--ok);margin-bottom:4px;">2. Safe Redacted Output (ready for AI)</div>
          <textarea id="safeOut" readonly></textarea>
        </div>
      </div>
      <div class="row" style="margin-top:12px;margin-bottom:0;justify-content:space-between;">
        <div id="stats"></div>
        <div class="row" style="margin-bottom:0;">
          <button class="btn-pri" onclick="copySafe()">Copy Safe Prompt</button>
          <button class="btn-am" onclick="restoreBack()">Restore Placeholders</button>
        </div>
      </div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--ok);">More Zero-Upload AI &amp; EU Compliance Tools</h3>
      <div class="row" style="margin-bottom:0;">
        <a class="btn btn-sec" href="/chat-to-md">AI Chat to Obsidian MD</a>
        <a class="btn btn-sec" href="/eu-ai-act-checker">EU AI Act &amp; EmpCo Checker</a>
        <a class="btn btn-sec" href="/mcp-audit">MCP Security Auditor</a>
        <a class="btn btn-sec" href="https://github.com/fungfungfung/flabs-ai-chat-to-obsidian" target="_blank" rel="noopener">Chrome MV3 Extension</a>
      </div>
    </div>
    <footer>Runs 100% in your browser via JavaScript regex &middot; Zero network requests &middot; <a href="/">F Labs Hub</a></footer>
  </div>
<script>
const DEMOS = {
  devops: "Debug this deploy error from server 192.168.10.42:\nOPENAI_API_KEY=sk-proj-abc1234567890XYZdef12345\nGITHUB_TOKEN=ghp_1234567890abcdef1234567890abcdef1234\nAuthorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTYifQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c\nContact ops@acme-demo.io",
  sw: "Case summary: Guardian (ID: A123456(7)) called +852 9123 4567 / email parent.demo@example.hk to request an after-school activity slot. Summarize into 3 neutral bullet points.",
  eu: "Customer ticket from marie.dubois@example.eu, phone +33 6 12 34 56 78, SSN 123-45-6789, refund card 4532-1234-5678-9010. Server IP 10.0.4.18. Draft a GDPR-safe reply."
};
let revMap = [];
function loadDemo(k) { document.getElementById("rawIn").value = DEMOS[k]; redact(); }
function redact() {
  let txt = document.getElementById("rawIn").value;
  revMap = [];
  const counts = {};
  const rules = [
    ["cJwt", "JWT", /\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b/g],
    ["cKey", "SECRET", /\b(?:sk-[A-Za-z0-9_-]{12,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b/g],
    ["cCard", "CARD", /\b(?:\d{4}[-\s]?){3}\d{4}\b/g],
    ["cEmail", "EMAIL", /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g],
    ["cId", "ID", /\b(?:[A-Z]{1,2}\d{6}\([0-9A]\)|\d{3}-\d{2}-\d{4})\b/g],
    ["cPhone", "PHONE", /(?:\+\d{1,3}[\s-]?)?(?:\(?\d{2,4}\)?[\s-]?)\d{3,4}[\s-]?\d{3,4}\b/g],
    ["cIp", "IP", /\b(?:\d{1,3}\.){3}\d{1,3}\b/g]
  ];
  for (const [cb, label, rx] of rules) {
    if (!document.getElementById(cb).checked) continue;
    txt = txt.replace(rx, (m) => {
      const idx = (counts[label] = (counts[label] || 0) + 1);
      const token = `[REDACTED_${label}_${idx}]`;
      revMap.push([token, m]);
      return token;
    });
  }
  document.getElementById("safeOut").value = txt;
  const keys = Object.keys(counts);
  document.getElementById("stats").innerHTML = keys.length
    ? keys.map(k => `<span class="pill">${k}: ${counts[k]}</span>`).join("")
    : '<span class="pill zero">0 sensitive items detected</span>';
}
function copySafe() {
  const v = document.getElementById("safeOut").value;
  if (v && navigator.clipboard) navigator.clipboard.writeText(v).then(() => alert("Safe redacted prompt copied!"));
}
function restoreBack() {
  let txt = document.getElementById("safeOut").value;
  for (const [tok, orig] of revMap) txt = txt.split(tok).join(orig);
  document.getElementById("safeOut").value = txt;
}
loadDemo("devops");
</script>
</body>
</html>"""
