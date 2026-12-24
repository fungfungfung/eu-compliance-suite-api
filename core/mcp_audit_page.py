"""Free live interactive /mcp-audit page funneling to Apify Store Actor #5."""

MCP_AUDIT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free MCP Server Security, Schema &amp; Token-Cost Auditor | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;--red:#ef4444;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.14);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:30px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 22px;max-width:760px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:260px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;outline:none;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;white-space:nowrap;}
.btn-go{background:var(--emerald);color:#042f2e;}
.btn-apify{background:var(--sky);color:#082f49;text-decoration:none;display:inline-block;font-size:13px;padding:9px 16px;border-radius:8px;font-weight:800;}
.cta{background:linear-gradient(135deg,#0f2438,#0f172a);border:1px solid rgba(56,189,248,.35);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:20px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.kpi-row{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:14px 0;}
@media(max-width:760px){.kpi-row{grid-template-columns:repeat(2,1fr);}}
.kpi{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;text-align:center;}
.kpi .lbl{font-size:10.5px;color:var(--muted);text-transform:uppercase;}
.kpi .val{font-size:20px;font-weight:800;margin-top:3px;}
.score-hdr{display:flex;align-items:center;gap:18px;flex-wrap:wrap;}
.score-ring{width:84px;height:84px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:900;font-size:26px;border:5px solid var(--emerald);background:#070c17;}
.score-ring small{font-size:11px;color:var(--muted);font-weight:700;}
ul.issues{margin:8px 0 0 18px;color:#fca5a5;font-size:13px;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:26px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Defensive Read-Only Probe</span>
  <h1>MCP Server Security, Schema &amp; Token-Cost Auditor</h1>
  <p class="lead">Sends strictly benign JSON-RPC 2.0 <code>initialize</code> and <code>tools/list</code> probes (never calls tools, never bypasses auth) to audit protocol hygiene, schema token bloat, prompt-injection wording, safety annotations, and CORS posture.</p>

  <div class="bar">
    <input id="url-in" type="text" value="https://eu-compliance-suite-api-w9d7.vercel.app/mcp" placeholder="https://your-server.com/mcp" />
    <button class="btn btn-go" id="go-btn" onclick="runAudit()">Run Read-Only Audit</button>
  </div>

  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Audit MCP registries &amp; fleets automatically?</strong> Run our Apify Store Actor in CI/CD at <strong>$0.01/endpoint</strong> (volume discounts down to $7/1k).
    </div>
    <a class="btn-apify" href="https://apify.com/deft_pumice/mcp-server-security-auditor" target="_blank" rel="noopener">Batch Audit on Apify →</a>
  </div>

  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="results" style="display:none;"></div>

  <div class="foot">
    F Labs Defensive Security Tool · Strictly read-only, SSRF-protected, rate-limited (30 req/hr/IP). Also try <a href="/llms-audit" style="color:var(--sky);">AI Search /llms.txt Auditor</a> &amp; <a href="/" style="color:var(--sky);">F Labs Hub</a>.
  </div>
</div>
<script>
async function runAudit(){
  const u=document.getElementById('url-in').value.trim();
  if(!u) return;
  const st=document.getElementById('status'), rs=document.getElementById('results'), btn=document.getElementById('go-btn');
  btn.disabled=true; st.textContent='Sending benign initialize & tools/list probes...'; rs.style.display='none';
  try{
    const r=await fetch('/v1/free/mcp-audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json();
    if(!r.ok) throw new Error(d.detail||'Request failed');
    const col=d.score>=85?'var(--emerald)':d.score>=60?'var(--amber)':'var(--red)';
    const bd=d.breakdown||{};
    const iss=(d.issues||[]).map(x=>`<li>${x}</li>`).join('')||'<li style="color:var(--emerald)">Zero issues — clean grade A MCP server!</li>';
    rs.innerHTML=`
      <div class="card">
        <div class="score-hdr">
          <div class="score-ring" style="border-color:${col};color:${col}">${d.score}<small>GRADE ${d.grade}</small></div>
          <div>
            <h2 style="margin:0 0 4px;font-size:18px;word-break:break-all;">${d.endpoint}</h2>
            <div style="font-size:12.5px;color:var(--muted);">Server: <b>${d.serverName||'n/a'}</b> · Protocol: <b>${d.protocolVersion||'n/a'}</b> · Tools: <b>${d.toolCount}</b> · Schema Tokens: <b>~${d.schemaTokens}</b>/turn · Injection Flags: <b>${d.injectionFlags}</b> · CORS *: <b>${d.corsWildcard?'YES':'NO'}</b></div>
          </div>
        </div>
        <div class="kpi-row">
          <div class="kpi"><div class="lbl">Protocol</div><div class="val">${bd.protocol??0}/25</div></div>
          <div class="kpi"><div class="lbl">Tokens</div><div class="val">${bd.tokenEfficiency??0}/25</div></div>
          <div class="kpi"><div class="lbl">Injection</div><div class="val">${bd.injectionSafety??0}/20</div></div>
          <div class="kpi"><div class="lbl">Safety Tags</div><div class="val">${bd.annotations??0}/15</div></div>
          <div class="kpi"><div class="lbl">TLS / CORS</div><div class="val">${bd.transportCors??0}/15</div></div>
        </div>
        <h3 style="margin:12px 0 4px;font-size:14px;">Findings (${d.issuesCount})</h3>
        <ul class="issues">${iss}</ul>
      </div>`;
    rs.style.display='block'; st.textContent='Read-only audit complete.';
  }catch(e){st.textContent='Error: '+e.message;}
  finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
