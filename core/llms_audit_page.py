"""Free live interactive /llms-audit page funneling to Apify Store Actor #4."""

LLMS_AUDIT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free AI Search, llms.txt &amp; MCP Readiness Auditor | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;--red:#ef4444;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:980px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(56,189,248,.14);color:var(--sky);border:1px solid rgba(56,189,248,.35);}
h1{margin:12px 0 6px;font-size:30px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 22px;max-width:740px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:16px;flex-wrap:wrap;}
.bar input{flex:1;min-width:240px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;outline:none;}
.bar input:focus{border-color:var(--sky);}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;white-space:nowrap;}
.btn-go{background:var(--sky);color:#082f49;}
.btn-apify{background:var(--emerald);color:#042f2e;text-decoration:none;display:inline-block;font-size:13px;padding:9px 16px;border-radius:8px;font-weight:800;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:18px;font-size:12px;color:var(--muted);align-items:center;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:4px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:20px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.kpi-row{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:14px 0;}
@media(max-width:760px){.kpi-row{grid-template-columns:repeat(2,1fr);}}
.kpi{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;text-align:center;}
.kpi .lbl{font-size:10.5px;color:var(--muted);text-transform:uppercase;}
.kpi .val{font-size:20px;font-weight:800;margin-top:3px;}
.score-hdr{display:flex;align-items:center;gap:18px;flex-wrap:wrap;}
.score-ring{width:84px;height:84px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:900;font-size:26px;border:5px solid var(--emerald);background:#070c17;}
.score-ring small{font-size:11px;color:var(--muted);font-weight:700;}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:10px;}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;}
.ok{color:var(--emerald);font-weight:700;} .bad{color:var(--red);font-weight:700;} .unk{color:var(--amber);font-weight:700;}
ul.issues{margin:8px 0 0 18px;color:#fca5a5;font-size:13px;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:26px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Free GEO / AEO Pre-Screener</span>
  <h1>AI Search, <code>/llms.txt</code> &amp; MCP Readiness Auditor</h1>
  <p class="lead">Test whether ChatGPT, Claude, Perplexity, and MCP agents can discover, crawl, and cite your site — catching SPA HTML-fallback traps on <code>/llms.txt</code> and accidental <code>robots.txt</code> blocks.</p>

  <div class="bar">
    <input id="url-in" type="text" placeholder="https://example.com" value="https://stripe.com" />
    <button class="btn btn-go" id="go-btn" onclick="runAudit()">Run Live Audit</button>
  </div>
  <div class="presets">
    <span>Try:</span>
    <button onclick="pick('https://stripe.com')">stripe.com</button>
    <button onclick="pick('https://docs.anthropic.com')">docs.anthropic.com</button>
    <button onclick="pick('https://eu-compliance-suite-api-w9d7.vercel.app')">this API</button>
  </div>

  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Need to batch-audit 100–10,000 client domains?</strong> Use our MCP-ready Apify Store Actor at <strong>$0.01/URL</strong> (volume discounts down to $7/1k) — zero infra needed.
    </div>
    <a class="btn-apify" href="https://apify.com/deft_pumice/ai-search-llms-auditor" target="_blank" rel="noopener">Batch Audit on Apify →</a>
  </div>

  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="results" style="display:none;"></div>

  <div class="foot">
    F Labs Automated Technical Pre-Screener · SSRF-protected · Rate-limited free tier (30 req/hr/IP). Also check <a href="/" style="color:var(--sky);">EU Compliance Suite API</a> &amp; <a href="/withdraw-sim" style="color:var(--sky);">WithdrawSim</a>.
  </div>
</div>
<script>
function pick(u){document.getElementById('url-in').value=u;runAudit();}
async function runAudit(){
  const u=document.getElementById('url-in').value.trim();
  if(!u) return;
  const st=document.getElementById('status'), rs=document.getElementById('results'), btn=document.getElementById('go-btn');
  btn.disabled=true; st.textContent='Scanning homepage, /llms.txt, robots.txt, JSON-LD & MCP discovery...'; rs.style.display='none';
  try{
    const r=await fetch('/v1/free/llms-audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json();
    if(!r.ok) throw new Error(d.detail||'Request failed');
    const col=d.score>=80?'var(--emerald)':d.score>=55?'var(--amber)':'var(--red)';
    const bd=d.breakdown||{};
    const botRows=Object.entries(d.aiBotsMatrix||{}).map(([b,s])=>`<tr><td><b>${b}</b></td><td class="${s==='ALLOWED'?'ok':s==='DISALLOWED'?'bad':'unk'}">${s}</td></tr>`).join('');
    const iss=(d.issues||[]).map(x=>`<li>${x}</li>`).join('')||'<li style="color:var(--emerald)">Zero critical issues found!</li>';
    rs.innerHTML=`
      <div class="card">
        <div class="score-hdr">
          <div class="score-ring" style="border-color:${col};color:${col}">${d.score}<small>GRADE ${d.grade}</small></div>
          <div>
            <h2 style="margin:0 0 4px;font-size:19px;word-break:break-all;">${d.url}</h2>
            <div style="font-size:12.5px;color:var(--muted);">/llms.txt: <b>${d.llmsTxtStatus}</b> (${d.llmsTxtTokens||0} est. tokens) · /llms-full.txt: <b>${d.llmsFullFound?'FOUND':'MISSING'}</b> · MCP Ready: <b>${d.mcpReady?'YES':'NO'}</b> · Static Words: <b>${d.wordCount}</b></div>
          </div>
        </div>
        <div class="kpi-row">
          <div class="kpi"><div class="lbl">/llms.txt</div><div class="val">${bd.llmsTxt??0}/25</div></div>
          <div class="kpi"><div class="lbl">AI Bots</div><div class="val">${bd.aiBotsRobots??0}/25</div></div>
          <div class="kpi"><div class="lbl">Schema</div><div class="val">${bd.structuredData??0}/20</div></div>
          <div class="kpi"><div class="lbl">Readability</div><div class="val">${bd.staticReadability??0}/15</div></div>
          <div class="kpi"><div class="lbl">MCP</div><div class="val">${bd.mcpDiscovery??0}/15</div></div>
        </div>
        <h3 style="margin:12px 0 4px;font-size:14px;">Actionable Findings (${d.issuesCount})</h3>
        <div style="margin:6px 0 8px;font-size:12.5px;color:#6ee7b7;">Missing <code>/llms.txt</code>? <a href="/llms-gen" style="color:#fcd34d;font-weight:700;">Generate one free in 3 seconds →</a></div>
        <ul class="issues">${iss}</ul>
      </div>
      <div class="card">
        <h3 style="margin:0 0 6px;font-size:14px;">AI Crawler robots.txt Matrix &amp; JSON-LD Schemas</h3>
        <div style="font-size:12px;color:var(--muted);margin-bottom:8px;">Detected JSON-LD types: <b>${(d.schemaTypes||[]).join(', ')||'None'}</b> · MCP endpoints: <b>${(d.mcpEndpoints||[]).join(', ')||'None'}</b></div>
        <table><thead><tr><th>Crawler</th><th>Status</th></tr></thead><tbody>${botRows}</tbody></table>
      </div>`;
    rs.style.display='block'; st.textContent='Audit complete.';
  }catch(e){
    st.textContent='Error: '+e.message;
  }finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
