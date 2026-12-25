"""Flagship /site-audit 5-in-1 Website Health & Client Markdown Report Dashboard."""

SITE_AUDIT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free 5-in-1 Website Health, AI Search &amp; EU Compliance Audit | F Labs</title>
<meta name="description" content="Audit JSON-LD schema, AI crawler robots.txt/sitemap, HTTP security headers, WCAG accessibility, and EU AI Act/EmpCo risks in one click. Export a client-ready Markdown report." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;--rose:#fb7185;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:1020px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(245,158,11,.18);color:#fcd34d;border:1px solid rgba(245,158,11,.45);}
h1{margin:12px 0 6px;font-size:32px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:15px;margin:0 0 20px;max-width:780px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:12px;flex-wrap:wrap;}
.bar input{flex:1;min-width:260px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:12px 14px;font-size:14.5px;}
.btn{border:0;border-radius:8px;padding:12px 22px;font-weight:800;font-size:14px;cursor:pointer;background:var(--amber);color:#0f172a;}
.btn2{border:1px solid var(--line2);border-radius:8px;padding:8px 14px;font-weight:700;font-size:12.5px;cursor:pointer;background:var(--panel2);color:#e2e8f0;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;font-size:12px;color:var(--muted);align-items:center;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:4px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.45);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:14px 0;}
@media(max-width:860px){.grid{grid-template-columns:repeat(2,1fr);}}
.dim{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;text-align:center;}
.dim .lbl{font-size:11px;color:var(--muted);font-weight:700;}
.dim .val{font-size:24px;font-weight:900;margin:4px 0;}
.gA{color:#34d399;}.gB{color:#7dd3fc;}.gC{color:#fcd34d;}.gD,.gF{color:#fb7185;}
pre{background:#061024;border:1px solid var(--line);border-radius:10px;padding:14px;overflow-x:auto;font-size:12px;color:#cde2ff;white-space:pre-wrap;max-height:360px;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs Flagship · 5-in-1 Client Audit Report</span>
  <h1>Complete Website Health, AI Search &amp; Compliance Audit</h1>
  <p class="lead">One URL, 5 live checks: <strong>JSON-LD/OG SEO</strong> · <strong>AI Crawler Matrix &amp; Sitemap</strong> · <strong>Security Headers</strong> · <strong>WCAG Quick A11y</strong> · <strong>EU AI Act &amp; EmpCo</strong>. Export a clean white-label Markdown report for clients.</p>
  <div class="bar">
    <input id="url-in" type="text" value="https://stripe.com" placeholder="https://client-site.com" />
    <button class="btn" id="go-btn" onclick="run()">Run 5-in-1 Audit</button>
  </div>
  <div class="presets">
    <span>Try:</span>
    <button onclick="pick('https://stripe.com')">stripe.com</button>
    <button onclick="pick('https://linear.app')">linear.app</button>
    <button onclick="pick('https://heyhafun.com/focus-timer/')">heyhafun.com/focus-timer</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Agency auditing 50–5,000 client domains?</strong> Automate via our <strong>5 public Apify Store Actors</strong> ($0.01–$0.02/site) or plug in our free <strong>11-tool MCP server</strong>!
    </div>
    <a href="https://apify.com/deft_pumice" target="_blank" rel="noopener">Batch-Automate on Apify →</a>
  </div>
  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="out" style="display:none;"></div>
  <div class="foot">F Labs Developer Tools · Free tier (30 req/hr/IP). Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
let lastMd='';
let lastSiteData=null;
function pick(u){document.getElementById('url-in').value=u;run();}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function dlMd(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([lastMd],{type:'text/markdown'}));a.download='site-audit-report.md';a.click();}
function downloadSiteAuditCard(){
  if(!lastSiteData)return;
  const d=lastSiteData,dm=d.dimensions||{};
  const cv=document.createElement('canvas');cv.width=1200;cv.height=630;const ctx=cv.getContext('2d');
  ctx.fillStyle='#0b1120';ctx.fillRect(0,0,1200,630);
  const g=ctx.createLinearGradient(0,0,1200,630);g.addColorStop(0,'rgba(245,158,11,0.12)');g.addColorStop(1,'rgba(56,189,248,0.10)');ctx.fillStyle=g;ctx.fillRect(0,0,1200,630);
  ctx.strokeStyle='#334155';ctx.lineWidth=2;ctx.strokeRect(28,28,1144,574);
  ctx.fillStyle='#fcd34d';ctx.font='700 20px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.fillText('F LABS  \u00B7  5-IN-1 WEBSITE HEALTH & AI AUDIT',64,82);
  const sc=d.overallScore;const col=sc>=85?'#34d399':(sc>=70?'#7dd3fc':(sc>=55?'#fcd34d':'#fb7185'));
  ctx.fillStyle=col;ctx.font='800 120px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.fillText(String(sc),64,220);
  ctx.fillStyle='#f8fafc';ctx.font='700 36px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.fillText('Overall Grade '+d.overallGrade+' / 100',290,164);
  ctx.fillStyle='#94a3b8';ctx.font='500 22px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.fillText('Target: '+String(d.url||document.getElementById('url-in').value).slice(0,56),290,208);
  const pills=[['Schema / OG',dm.schema],['AI Crawlers',dm.robots],['Sec Headers',dm.headers],['WCAG A11y',dm.a11y],['EU AI / EmpCo',dm.euCompliance]];
  pills.forEach(([lbl,v],i)=>{
    const x=64+i*216,w=198,y=282,h=178;const s=v?v.score:'--',gr=v?v.grade:'-';
    const pc=gr==='A'?'#34d399':(gr==='B'?'#7dd3fc':(gr==='C'?'#fcd34d':'#fb7185'));
    ctx.fillStyle='#131f37';ctx.fillRect(x,y,w,h);ctx.strokeStyle=pc;ctx.lineWidth=2;ctx.strokeRect(x,y,w,h);
    ctx.fillStyle='#94a3b8';ctx.font='700 16px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.textAlign='center';ctx.fillText(lbl,x+w/2,y+44);
    ctx.fillStyle=pc;ctx.font='800 54px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.fillText(String(s),x+w/2,y+112);
    ctx.fillStyle='#e2e8f0';ctx.font='700 18px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.fillText('Grade '+gr,x+w/2,y+150);
  });
  ctx.textAlign='left';ctx.fillStyle='#cbd5e1';ctx.font='600 22px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';
  ctx.fillText('Priority Fixes Found: '+((d.topIssues||[]).length)+'   |   Checks: JSON-LD \u00B7 AI Bots \u00B7 Headers \u00B7 WCAG \u00B7 EU 2026',64,518);
  ctx.fillStyle='#38bdf8';ctx.font='600 20px ui-monospace,SFMono-Regular,Menlo,monospace';ctx.fillText('eu-compliance-suite-api-w9d7.vercel.app/site-audit',64,568);
  ctx.fillStyle='#64748b';ctx.font='500 18px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif';ctx.textAlign='right';ctx.fillText('Free 5-in-1 Audit Report',1136,568);
  const a=document.createElement('a');a.href=cv.toDataURL('image/png');a.download='flabs-site-audit-scorecard.png';a.click();
}
async function run(){
  const u=document.getElementById('url-in').value.trim();if(!u)return;
  const st=document.getElementById('status'),out=document.getElementById('out'),btn=document.getElementById('go-btn');
  btn.disabled=true;st.textContent='Running 5 live checks (Schema, AI Crawlers, Headers, WCAG, EU Compliance)...';out.style.display='none';
  try{
    const r=await fetch('/v1/free/site-audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json();if(!r.ok)throw new Error(d.detail||'Failed');
    lastMd=d.markdownReport||'';
    lastSiteData=d;
    const dm=d.dimensions||{};
    const items=[['Schema/OG',dm.schema],['AI Crawlers',dm.robots],['Sec Headers',dm.headers],['WCAG A11y',dm.a11y],['EU AI/EmpCo',dm.euCompliance]];
    const cards=items.map(([k,v])=>`<div class="dim"><div class="lbl">${k}</div><div class="val g${esc(v.grade)}">${v.score}</div><div style="font-size:12px;font-weight:800;">Grade ${esc(v.grade)}</div></div>`).join('');
    const iss=(d.topIssues||[]).map(i=>`<li>${esc(i)}</li>`).join('')||'<li style="color:#6ee7b7;">All 5 dimensions look great!</li>';
    out.innerHTML=`<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
        <div style="font-size:26px;font-weight:900;">Overall: <span class="g${esc(d.overallGrade)}">${d.overallScore}/100 (Grade ${esc(d.overallGrade)})</span></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;"><button class="btn" style="padding:7px 12px;font-size:12px;" onclick="downloadSiteAuditCard()">Download Share Card (PNG)</button><button class="btn2" onclick="navigator.clipboard&&navigator.clipboard.writeText(lastMd)">Copy Markdown</button><button class="btn2" onclick="dlMd()">Download .md</button></div>
      </div>
      <div class="grid">${cards}</div>
      <h3 style="font-size:14px;margin:10px 0 6px;">Top Priority Fixes</h3>
      <ul style="padding-left:18px;font-size:13px;color:#fecdd3;">${iss}</ul>
      <h3 style="font-size:14px;margin:14px 0 6px;">Client-Ready Markdown Report</h3>
      <pre>${esc(lastMd)}</pre>
    </div>`;
    out.style.display='block';st.textContent='Audit complete.';
  }catch(e){st.textContent='Error: '+e.message;}
  finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
