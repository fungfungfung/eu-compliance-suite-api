"""Free interactive /headers-audit HTTP Security Headers & CSP auditor funneling to Apify #5."""

HEADERS_AUDIT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free HTTP Security Headers &amp; CSP Auditor | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;--rose:#fb7185;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(245,158,11,.16);color:#fcd34d;border:1px solid rgba(245,158,11,.4);}
h1{margin:12px 0 6px;font-size:29px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;max-width:760px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:250px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;background:var(--amber);color:#0f172a;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;font-size:12px;color:var(--muted);align-items:center;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:4px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:10px;}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;word-break:break-word;}
pre{background:#061024;border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto;font-size:11.5px;color:#cde2ff;}
.pass{color:#6ee7b7;font-weight:800;}.fail{color:#fb7185;font-weight:800;}.warn{color:#fcd34d;font-weight:800;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Defensive Security Check</span>
  <h1>HTTP Security Headers &amp; CSP Auditor</h1>
  <p class="lead">Inspect <code>HSTS</code>, <code>CSP</code>, <code>X-Content-Type-Options</code>, <code>X-Frame-Options</code>, <code>Referrer-Policy</code>, <code>Permissions-Policy</code>, CORS, and cookie flags — with copy-paste Nginx &amp; Vercel fix snippets.</p>
  <div class="bar">
    <input id="url-in" type="text" value="https://eu-compliance-suite-api-w9d7.vercel.app" placeholder="https://example.com" />
    <button class="btn" id="go-btn" onclick="run()">Audit Headers</button>
  </div>
  <div class="presets">
    <span>Try:</span>
    <button onclick="pick('https://stripe.com')">stripe.com</button>
    <button onclick="pick('https://eu-compliance-suite-api-w9d7.vercel.app')">this site</button>
    <button onclick="pick('https://github.com')">github.com</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Exposing MCP Servers or AI Tool endpoints?</strong> Run our public <strong>MCP Server Security Auditor</strong> on Apify Store at <strong>$0.01/endpoint</strong>!
    </div>
    <a href="https://apify.com/deft_pumice/mcp-server-security-auditor" target="_blank" rel="noopener">Audit MCP on Apify →</a>
  </div>
  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="out" style="display:none;"></div>
  <div class="foot">F Labs Developer Tools · Free tier (30 req/hr/IP). Defensive passive header check only. Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function pick(u){document.getElementById('url-in').value=u;run();}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
async function run(){
  const u=document.getElementById('url-in').value.trim(); if(!u) return;
  const st=document.getElementById('status'), out=document.getElementById('out'), btn=document.getElementById('go-btn');
  btn.disabled=true; st.textContent='Inspecting HTTP response security headers...'; out.style.display='none';
  try{
    const r=await fetch('/v1/free/headers-audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json(); if(!r.ok) throw new Error(d.detail||'Failed');
    const rows=(d.checks||[]).map(c=>`<tr><td><b>${esc(c.header)}</b></td><td class="${esc(c.status)}">${esc(c.status.toUpperCase())}</td><td><code>${esc(c.value||'(missing)')}</code></td></tr>`).join('');
    out.innerHTML=`<div class="card">
      <div style="font-size:24px;font-weight:800;margin-bottom:8px;">Score: ${d.score}/100 (Grade ${esc(d.grade)}) · HTTP ${d.httpStatus||0}</div>
      <table><thead><tr><th>Header</th><th>Status</th><th>Value</th></tr></thead><tbody>${rows}</tbody></table>
      <h3 style="font-size:14px;margin:16px 0 6px;">Copy-Paste Nginx Fix</h3>
      <pre>${esc((d.snippets&&d.snippets.nginx)||'')}</pre>
      <h3 style="font-size:14px;margin:12px 0 6px;">Copy-Paste vercel.json Fix</h3>
      <pre>${esc((d.snippets&&d.snippets.vercelJson)||'')}</pre>
    </div>`;
    out.style.display='block'; st.textContent='Done.';
  }catch(e){st.textContent='Error: '+e.message;}
  finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
