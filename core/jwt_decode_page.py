"""Free browser-local /jwt-decode JWT Inspector & Base64URL Decoder (zero server upload)."""

JWT_DECODE_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free Local JWT Decoder &amp; Base64URL Tool | F Labs</title>
<meta name="description" content="Decode JWT headers and payloads plus Base64URL strings 100% locally in your browser. Nothing is ever sent to a server." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(245,158,11,.16);color:#fcd34d;border:1px solid rgba(245,158,11,.4);}
h1{margin:12px 0 6px;font-size:28px;}
.lead{color:var(--muted);font-size:14px;margin:0 0 16px;}
textarea{width:100%;height:110px;background:#070c17;border:1px solid var(--line2);border-radius:10px;color:#fcd34d;padding:12px;font-family:ui-monospace,Menlo,monospace;font-size:12.5px;}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px;}
@media(max-width:700px){.grid2{grid-template-columns:1fr;}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;}
pre{background:#061024;border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto;font-size:12px;color:#7dd3fc;margin:6px 0 0;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:16px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:8px 14px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · 100% Client-Side · Zero Upload</span>
  <h1>Local JWT Decoder &amp; Expiry Inspector</h1>
  <p class="lead">Inspect JWT headers, claims, and <code>exp</code>/<code>iat</code> timestamps safely inside your browser. Zero network calls — safe for debugging tokens locally.</p>
  <textarea id="tok" oninput="dec()">eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkZW1vX3VzZXIiLCJyb2xlIjoiZGV2ZWxvcGVyIiwiaWF0IjoxNzY2NjAwMDAwLCJleHAiOjE3NjY2MDM2MDB9.signature_placeholder</textarea>
  <div id="exp" style="font-size:13px;color:var(--sky);margin-top:8px;"></div>
  <div class="grid2">
    <div class="card"><div style="font-size:12px;color:var(--muted);font-weight:700;">HEADER</div><pre id="hdr"></pre></div>
    <div class="card"><div style="font-size:12px;color:var(--muted);font-weight:700;">PAYLOAD</div><pre id="pay"></pre></div>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;"><strong>Securing APIs or MCP endpoints?</strong> Audit HTTP headers with <a href="/headers-audit" style="background:none;color:#7dd3fc;padding:0;">Headers Auditor</a> or scan MCP auth with our Apify Actor!</div>
    <a href="/mcp-audit">Try MCP Security Auditor →</a>
  </div>
  <div class="foot">F Labs Developer Tools · Reminder: decoding does NOT verify cryptographic signatures. Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function b64d(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';return decodeURIComponent(escape(atob(s)));}
function dec(){
  const raw=document.getElementById('tok').value.trim().split('.');
  if(raw.length<2){document.getElementById('hdr').textContent='Invalid JWT format';document.getElementById('pay').textContent='';return;}
  try{
    const h=JSON.parse(b64d(raw[0])), p=JSON.parse(b64d(raw[1]));
    document.getElementById('hdr').textContent=JSON.stringify(h,null,2);
    document.getElementById('pay').textContent=JSON.stringify(p,null,2);
    document.getElementById('exp').textContent=p.exp?('exp: '+new Date(p.exp*1000).toISOString()+(p.exp*1000<Date.now()?' (EXPIRED)':' (VALID TIME)')):'No exp claim present.';
  }catch(e){document.getElementById('hdr').textContent='Decode error: '+e.message;}
}
dec();
</script>
</body>
</html>
"""
