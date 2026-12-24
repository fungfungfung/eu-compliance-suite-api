"""Free interactive /token-lab Prompt & MCP Tool-Schema Token Cost Calculator."""

TOKEN_LAB_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Prompt &amp; MCP Tool-Schema Token Cost Calculator | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;--red:#ef4444;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:1040px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(168,85,247,.16);color:#d8b4fe;border:1px solid rgba(168,85,247,.4);}
h1{margin:12px 0 6px;font-size:29px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;max-width:780px;}
.grid{display:grid;grid-template-columns:1.15fr 0.85fr;gap:16px;align-items:start;}
@media(max-width:860px){.grid{grid-template-columns:1fr;}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;}
textarea{width:100%;min-height:270px;background:#070c17;color:#e2e8f0;border:1px solid var(--line2);border-radius:10px;padding:12px;font-family:ui-monospace,Menlo,monospace;font-size:12px;line-height:1.45;resize:vertical;}
.row{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0;align-items:center;}
.row label{font-size:12px;color:#cbd5e1;display:flex;flex-direction:column;gap:4px;flex:1;min-width:130px;}
.row input{background:#070c17;color:#fff;border:1px solid var(--line2);border-radius:8px;padding:7px 10px;font-size:13px;}
.btn{border:0;border-radius:8px;padding:8px 14px;font-size:12.5px;font-weight:800;cursor:pointer;}
.btn-s{background:#1e293b;color:#f8fafc;border:1px solid var(--line2);}
.btn-g{background:var(--emerald);color:#042f2e;}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px;}
.kpi{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;}
.kpi .lbl{font-size:10.5px;color:var(--muted);text-transform:uppercase;}
.kpi .val{font-size:22px;font-weight:800;margin-top:2px;font-variant-numeric:tabular-nums;}
table{width:100%;border-collapse:collapse;font-size:12.5px;}
th,td{padding:8px 9px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums;}
th:first-child,td:first-child{text-align:left;}
th{color:var(--muted);background:var(--panel2);}
.cta{margin-top:16px;background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:14px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:12.5px;padding:8px 14px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:12px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · 100% Local Zero-Key Estimator</span>
  <h1>Prompt &amp; MCP Tool-Schema Token Cost Calculator</h1>
  <p class="lead">Paste any System Prompt, OpenAPI snippet, or MCP <code>tools/list</code> JSON to reveal your hidden per-turn input token bill, monthly fleet spend, and instant JSON minification savings.</p>

  <div class="grid">
    <div class="card">
      <div class="row" style="margin-top:0;justify-content:space-between;">
        <strong style="font-size:13.5px;">Paste Prompt or JSON Schema</strong>
        <div style="display:flex;gap:6px;">
          <button class="btn btn-s" onclick="loadSample()">Load Sample MCP</button>
          <button class="btn btn-g" onclick="minifyJson()">Minify JSON</button>
        </div>
      </div>
      <textarea id="txt" oninput="calc()"></textarea>
      <div class="row">
        <label>Avg Turns / Session <input id="turns" type="number" min="1" max="200" value="12" oninput="calc()"></label>
        <label>Sessions / Day <input id="sess" type="number" min="1" max="1000000" value="500" oninput="calc()"></label>
        <label>Cache Hit Rate (%) <input id="cache" type="number" min="0" max="95" value="0" oninput="calc()"></label>
      </div>
      <div id="mini-note" style="font-size:11.5px;color:var(--emerald);min-height:16px;"></div>
    </div>

    <div class="card">
      <div class="kpis">
        <div class="kpi"><div class="lbl">Est. Input Tokens</div><div class="val" id="k-tok" style="color:var(--sky)">0</div></div>
        <div class="kpi"><div class="lbl">Chars / Bytes</div><div class="val" id="k-ch">0</div></div>
        <div class="kpi"><div class="lbl">Monthly Tokens</div><div class="val" id="k-mo">0</div></div>
        <div class="kpi"><div class="lbl">Bloat Verdict</div><div class="val" id="k-ver" style="font-size:16px;">—</div></div>
      </div>
      <strong style="font-size:13px;display:block;margin-bottom:6px;">Estimated Monthly Input Bill (Illustrative $/1M Rates)</strong>
      <table>
        <thead><tr><th>Model Tier</th><th>$/1M In</th><th>$/Day</th><th>$/Month</th></tr></thead>
        <tbody id="tbl"></tbody>
      </table>
      <p style="font-size:11px;color:#64748b;margin:8px 0 0;">Token estimate blends char/4 and CJK-weighted heuristics. Rates are editable reference tiers — always check vendor billing pages for current pricing.</p>
    </div>
  </div>

  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Audit remote MCP endpoints automatically?</strong> Score JSON-RPC compliance, token bloat, injection wording &amp; CORS with our free checker or Apify Store Actor!
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <a href="/mcp-audit" style="background:#1e293b;color:#f8fafc;border:1px solid #334155;">Try Free /mcp-audit</a>
      <a href="https://apify.com/deft_pumice/mcp-server-security-auditor" target="_blank" rel="noopener">Apify Actor ($0.01/run) →</a>
    </div>
  </div>

  <div class="foot">F Labs Developer Tools · Runs 100% locally in your browser (zero data leaves your machine). Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
const MODELS = [
  { name: 'Flash / Mini Tier', rate: 0.15 },
  { name: 'Mid / Standard Tier', rate: 1.25 },
  { name: 'Sonnet / Pro Tier', rate: 3.00 },
  { name: 'Frontier / Opus Tier', rate: 15.00 }
];
const SAMPLE = JSON.stringify({
  tools: [
    { name: 'audit_eu_ai_act', description: 'Audit a website URL or HTML snippet for EU AI Act Article 50 transparency compliance, detecting AI chatbot SDKs, synthetic media disclosures, C2PA markings, and Privacy Policy Fallacy.', inputSchema: { type: 'object', properties: { url: { type: 'string', description: 'Public website URL to fetch and analyze.' }, check_linked_pages: { type: 'boolean', description: 'Inspect linked Privacy/AI Policy pages.', default: true } } }, annotations: { readOnlyHint: true, destructiveHint: false } },
    { name: 'audit_eu_greenwashing', description: 'Check e-commerce and SaaS pages for EU EmpCo Directive (EU) 2024/825 blacklisted generic green claims, offset-based carbon neutrality, and unverified eco badges.', inputSchema: { type: 'object', properties: { url: { type: 'string', description: 'Public product or landing page URL.' } } }, annotations: { readOnlyHint: true, destructiveHint: false } }
  ]
}, null, 2);

function estTokens(s){
  if(!s) return 0;
  const cjk = (s.match(/[\u4e00-\u9fff\u3040-\u30ff]/g)||[]).length;
  const other = s.length - cjk;
  return Math.max(1, Math.ceil(cjk * 1.1 + other / 3.85));
}
function loadSample(){ document.getElementById('txt').value = SAMPLE; document.getElementById('mini-note').textContent=''; calc(); }
function minifyJson(){
  const el = document.getElementById('txt'), note = document.getElementById('mini-note');
  const before = estTokens(el.value);
  try{
    const min = JSON.stringify(JSON.parse(el.value));
    el.value = min;
    const after = estTokens(min);
    const saved = Math.max(0, before - after);
    note.textContent = `Minified! Saved ~${saved} tokens/turn (${before?Math.round(saved/before*100):0}% smaller).`;
    calc();
  }catch(e){
    note.style.color='#fca5a5'; note.textContent='Not valid JSON — paste a JSON schema to minify.';
    setTimeout(()=>{ note.style.color='var(--emerald)'; }, 2500);
  }
}
function calc(){
  const s = document.getElementById('txt').value;
  const tok = estTokens(s);
  const turns = Math.max(1, +document.getElementById('turns').value || 1);
  const sess = Math.max(1, +document.getElementById('sess').value || 1);
  const cache = Math.min(0.95, Math.max(0, (+document.getElementById('cache').value || 0)/100));
  const effTok = tok * (1 - cache * 0.9);
  const dayTok = effTok * turns * sess;
  const moTok = dayTok * 30;
  document.getElementById('k-tok').textContent = tok.toLocaleString();
  document.getElementById('k-ch').textContent = s.length.toLocaleString();
  document.getElementById('k-mo').textContent = moTok >= 1e9 ? (moTok/1e9).toFixed(2)+'B' : moTok >= 1e6 ? (moTok/1e6).toFixed(1)+'M' : Math.round(moTok).toLocaleString();
  const ver = document.getElementById('k-ver');
  if(tok <= 800){ ver.textContent='Lean'; ver.style.color='var(--emerald)'; }
  else if(tok <= 2000){ ver.textContent='Moderate'; ver.style.color='var(--amber)'; }
  else { ver.textContent='Bloated!'; ver.style.color='var(--red)'; }
  document.getElementById('tbl').innerHTML = MODELS.map(m=>{
    const dCost = (dayTok/1e6)*m.rate, mCost = dCost*30;
    return `<tr><td><b>${m.name}</b></td><td>$${m.rate.toFixed(2)}</td><td>$${dCost.toFixed(2)}</td><td style="color:${mCost>200?'var(--red)':'var(--emerald)'};font-weight:700;">$${mCost.toFixed(2)}</td></tr>`;
  }).join('');
}
loadSample();
</script>
</body>
</html>
"""
