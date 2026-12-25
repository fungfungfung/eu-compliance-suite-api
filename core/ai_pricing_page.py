"""Pure client-side LLM API Cost Comparator (/ai-pricing) + 1-click 1200x630 PNG scorecard."""
from __future__ import annotations

AI_PRICING_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>LLM API Cost Calculator &amp; Comparator (+ PNG Chart) | F Labs</title>
  <meta name="description" content="Compare monthly LLM API costs across Gemini, GPT, Claude, and DeepSeek tiers with prompt-cache savings and editable USD/1M token rates. Export a 1200x630 PNG comparison card." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#38bdf8; --ok:#34d399; --am:#f59e0b; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:980px; margin:0 auto; padding:28px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#0c2b3b; color:var(--acc); font-size:12px; font-weight:700; letter-spacing:.04em; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 18px; color:var(--mut); }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; }
    label { font-size:13px; color:var(--mut); display:flex; flex-direction:column; gap:4px; }
    input[type=number] { background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:8px; padding:8px 10px; font-size:14px; width:100%; }
    input.rate { width:84px; padding:4px 6px; font-size:12.5px; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:13.5px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--am); color:#111827; font-weight:700; }
    .btn-ok { background:var(--ok); color:#052e16; font-weight:700; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    table { width:100%; border-collapse:collapse; margin-top:10px; font-size:13.5px; }
    th, td { text-align:left; padding:8px 8px; border-bottom:1px solid var(--line); }
    th { color:var(--mut); font-weight:600; }
    .bar { height:10px; border-radius:5px; background:var(--acc); }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
    .cta { background:linear-gradient(135deg,#0f2a22,#14213d); border:1px solid #34d39955; }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--acc); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">F LABS FINOPS &middot; EDITABLE REFERENCE RATES</span>
    <h1>LLM API Monthly Cost Comparator</h1>
    <p class="sub">Model monthly spend across major LLM tiers with prompt caching. <b>Note:</b> Default rates are editable reference estimates (USD / 1M tokens) — click any price cell to match your exact contract or provider tier.</p>

    <div class="card">
      <div class="grid">
        <label>Monthly Input Tokens (Millions)
          <input id="inM" type="number" value="50" min="0" step="5" oninput="calc()" />
        </label>
        <label>Monthly Output Tokens (Millions)
          <input id="outM" type="number" value="10" min="0" step="1" oninput="calc()" />
        </label>
        <label>Prompt Cache Hit Rate (%)
          <input id="cachePct" type="number" value="40" min="0" max="95" step="5" oninput="calc()" />
        </label>
        <label>Cached Input Discount (%)
          <input id="discPct" type="number" value="75" min="0" max="95" step="5" oninput="calc()" />
        </label>
      </div>
      <div class="row" style="margin-top:14px;justify-content:space-between;">
        <div id="savingsBox" style="font-size:15px;font-weight:700;color:var(--ok);"></div>
        <button class="btn-pri" onclick="downloadPricingCard()">Download Cost Comparison Card (PNG)</button>
      </div>
    </div>

    <div class="card">
      <h3 style="margin:0 0 4px;">Editable Reference Rates (USD / 1M tokens)</h3>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Model Tier</th><th>Input $/1M</th><th>Output $/1M</th><th>Est. Monthly Cost</th><th>Relative</th></tr></thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--ok);">Stop Hidden Token Waste in Your Prompts &amp; MCP Tools</h3>
      <p style="margin:0 0 12px;color:#cbd5e1;font-size:14px;">Bloated MCP <code>tools/list</code> schemas silently burn thousands of input tokens on every turn. Audit yours for free:</p>
      <div class="row">
        <a class="btn btn-ok" href="/mcp-audit">Audit MCP Token Bloat &rarr;</a>
        <a class="btn btn-sec" href="/token-lab">Token Cost Lab</a>
        <a class="btn btn-sec" href="/mcp-config">MCP Config Generator</a>
        <a class="btn btn-sec" href="https://apify.com/deft_pumice/mcp-server-security-auditor" target="_blank" rel="noopener">Apify Bulk MCP Auditor</a>
      </div>
    </div>
    <footer>100% browser-local &middot; Editable reference pricing (verify official provider billing pages before budgeting) &middot; <a href="/">F Labs Hub</a></footer>
  </div>
<script>
const MODELS = [
  { name: "Gemini 2.5 Flash", inp: 0.30, out: 2.50, col: "#34d399" },
  { name: "GPT-4o mini", inp: 0.15, out: 0.60, col: "#38bdf8" },
  { name: "DeepSeek V3", inp: 0.27, out: 1.10, col: "#a78bfa" },
  { name: "Claude Haiku tier", inp: 0.80, out: 4.00, col: "#fbbf24" },
  { name: "Gemini 2.5 Pro", inp: 1.25, out: 10.00, col: "#60a5fa" },
  { name: "GPT-4o", inp: 2.50, out: 10.00, col: "#fb923c" },
  { name: "Claude Sonnet tier", inp: 3.00, out: 15.00, col: "#f87171" },
  { name: "DeepSeek R1", inp: 0.55, out: 2.19, col: "#2dd4bf" }
];
let lastRows = [];

function calc() {
  const inM = Math.max(0, parseFloat(document.getElementById("inM").value) || 0);
  const outM = Math.max(0, parseFloat(document.getElementById("outM").value) || 0);
  const hit = Math.min(0.95, Math.max(0, (parseFloat(document.getElementById("cachePct").value) || 0) / 100));
  const disc = Math.min(0.95, Math.max(0, (parseFloat(document.getElementById("discPct").value) || 0) / 100));
  const effInFactor = (1 - hit) + hit * (1 - disc);

  lastRows = MODELS.map((m, idx) => ({
    ...m, idx,
    cost: inM * effInFactor * m.inp + outM * m.out
  })).sort((a, b) => a.cost - b.cost);

  const maxC = Math.max(0.01, ...lastRows.map(r => r.cost));
  const low = lastRows[0], high = lastRows[lastRows.length - 1];
  const savePct = high.cost > 0 ? Math.round((1 - low.cost / high.cost) * 100) : 0;
  document.getElementById("savingsBox").textContent =
    `Cheapest: ${low.name} ($${low.cost.toFixed(2)}/mo) vs ${high.name} ($${high.cost.toFixed(2)}/mo) — Save ${savePct}%`;

  const tb = document.getElementById("tbody");
  tb.innerHTML = "";
  lastRows.forEach(r => {
    const tr = document.createElement("tr");
    const pct = Math.max(3, Math.round(r.cost / maxC * 100));
    tr.innerHTML = `<td><b>${r.name}</b></td>
      <td><input class="rate" type="number" step="0.05" min="0" value="${r.inp}" onchange="MODELS[${r.idx}].inp=parseFloat(this.value)||0;calc()"/></td>
      <td><input class="rate" type="number" step="0.05" min="0" value="${r.out}" onchange="MODELS[${r.idx}].out=parseFloat(this.value)||0;calc()"/></td>
      <td style="font-weight:700;color:${r.col};">$${r.cost.toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2})}</td>
      <td style="min-width:140px;"><div class="bar" style="width:${pct}%;background:${r.col};"></div></td>`;
    tb.appendChild(tr);
  });
}

function downloadPricingCard() {
  if (!lastRows.length) return;
  const cv = document.createElement("canvas"); cv.width = 1200; cv.height = 630;
  const ctx = cv.getContext("2d");
  ctx.fillStyle = "#0b0f19"; ctx.fillRect(0, 0, 1200, 630);
  ctx.strokeStyle = "#243047"; ctx.lineWidth = 2; ctx.strokeRect(28, 28, 1144, 574);
  ctx.fillStyle = "#38bdf8"; ctx.font = "700 20px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif";
  ctx.fillText("F LABS FINOPS  \u00B7  LLM API MONTHLY COST COMPARISON", 64, 80);
  const inM = document.getElementById("inM").value, outM = document.getElementById("outM").value, ch = document.getElementById("cachePct").value;
  ctx.fillStyle = "#e5ecff"; ctx.font = "800 34px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif";
  ctx.fillText(`${inM}M Input  /  ${outM}M Output Tokens  (${ch}% Cache Hit)`, 64, 130);
  const top6 = lastRows.slice(0, 6);
  const maxC = Math.max(0.01, ...top6.map(r => r.cost));
  top6.forEach((r, i) => {
    const y = 178 + i * 58;
    ctx.fillStyle = "#cbd5e1"; ctx.font = "700 22px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif";
    ctx.fillText(r.name, 64, y + 26);
    const bw = Math.max(12, Math.round(r.cost / maxC * 620));
    ctx.fillStyle = "#1e293b"; ctx.fillRect(320, y + 4, 620, 32);
    ctx.fillStyle = r.col; ctx.fillRect(320, y + 4, bw, 32);
    ctx.fillStyle = r.col; ctx.font = "800 22px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif";
    ctx.fillText("$" + r.cost.toFixed(2) + "/mo", 960, y + 28);
  });
  ctx.fillStyle = "#34d399"; ctx.font = "700 22px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif";
  ctx.fillText(document.getElementById("savingsBox").textContent.slice(0, 74), 64, 526);
  ctx.fillStyle = "#38bdf8"; ctx.font = "600 20px ui-monospace,SFMono-Regular,Menlo,monospace";
  ctx.fillText("eu-compliance-suite-api-w9d7.vercel.app/ai-pricing", 64, 568);
  const a = document.createElement("a"); a.href = cv.toDataURL("image/png"); a.download = "flabs-llm-cost-comparison.png"; a.click();
}
calc();
</script>
</body>
</html>"""
