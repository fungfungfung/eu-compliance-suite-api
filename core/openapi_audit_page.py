"""Free interactive /openapi-audit OpenAPI linter & LLM tool-token estimator."""

OPENAPI_AUDIT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free OpenAPI / Swagger Linter &amp; AI Tool Token Estimator | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--violet:#a78bfa;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(167,139,250,.16);color:#ddd6fe;border:1px solid rgba(167,139,250,.4);}
h1{margin:12px 0 6px;font-size:29px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;max-width:760px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:250px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;background:var(--violet);color:#1e1b4b;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;font-size:12px;color:var(--muted);align-items:center;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:4px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0;}
@media(max-width:700px){.kpis{grid-template-columns:repeat(2,1fr);}}
.kpi{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;}
.kpi .lbl{font-size:10.5px;color:var(--muted);text-transform:uppercase;}
.kpi .val{font-size:20px;font-weight:800;margin-top:3px;}
ul.issues{padding-left:18px;color:#fecdd3;font-size:13px;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · API &amp; Agent Readiness</span>
  <h1>OpenAPI / Swagger Linter &amp; Tool-Token Estimator</h1>
  <p class="lead">Audit public OpenAPI 3.x / Swagger 2.0 JSON specs for missing <code>description</code>, <code>operationId</code>, responses, and security schemes — plus estimate LLM tool-calling token cost.</p>
  <div class="bar">
    <input id="url-in" type="text" value="https://petstore3.swagger.io/api/v3/openapi.json" placeholder="https://api.example.com/openapi.json" />
    <button class="btn" id="go-btn" onclick="run()">Audit OpenAPI</button>
  </div>
  <div class="presets">
    <span>Try:</span>
    <button onclick="pick('https://petstore3.swagger.io/api/v3/openapi.json')">petstore3.swagger.io</button>
    <button onclick="pick('https://httpbin.org/spec.json')">httpbin.org/spec.json</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Turning APIs into MCP tools?</strong> Test live endpoints with our public <strong>MCP Server Security Auditor</strong> on Apify (<strong>$0.01/endpoint</strong>) or minify schemas in <a href="/token-lab" style="background:none;color:#7dd3fc;padding:0;">Token Lab</a>.
    </div>
    <a href="https://apify.com/deft_pumice/mcp-server-security-auditor" target="_blank" rel="noopener">Audit MCP on Apify →</a>
  </div>
  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="out" style="display:none;"></div>
  <div class="foot">F Labs Developer Tools · Free tier (30 req/hr/IP). Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function pick(u){document.getElementById('url-in').value=u;run();}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
async function run(){
  const u=document.getElementById('url-in').value.trim(); if(!u) return;
  const st=document.getElementById('status'), out=document.getElementById('out'), btn=document.getElementById('go-btn');
  btn.disabled=true; st.textContent='Fetching and linting OpenAPI JSON...'; out.style.display='none';
  try{
    const r=await fetch('/v1/free/openapi-audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json(); if(!r.ok) throw new Error(d.detail||'Failed');
    const iss=(d.issues||[]).map(i=>`<li>${esc(i)}</li>`).join('')||'<li style="color:#6ee7b7;">Spec looks agent-ready!</li>';
    out.innerHTML=`<div class="card">
      <div style="font-size:13px;color:var(--muted);margin-bottom:6px;">${esc(d.format||'')} · <b>${esc(d.title||'')}</b> ${esc(d.version||'')}</div>
      <div class="kpis">
        <div class="kpi"><div class="lbl">Score / Grade</div><div class="val">${d.score}/100 (${esc(d.grade)})</div></div>
        <div class="kpi"><div class="lbl">Paths / Ops</div><div class="val">${d.pathCount||0} / ${d.operationCount||0}</div></div>
        <div class="kpi"><div class="lbl">Minified Tokens</div><div class="val">~${d.minifiedTokensEst||0}</div></div>
        <div class="kpi"><div class="lbl">Pretty Bloat</div><div class="val">${d.prettyWhitespaceBloatPct||0}%</div></div>
      </div>
      <ul class="issues">${iss}</ul>
    </div>`;
    out.style.display='block'; st.textContent='Done.';
  }catch(e){st.textContent='Error: '+e.message;}
  finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
