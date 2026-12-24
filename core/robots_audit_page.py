"""Free interactive /robots-audit AI Crawler & sitemap.xml auditor funneling to Apify #4."""

ROBOTS_AUDIT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free robots.txt AI Crawler Matrix &amp; Sitemap Auditor | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--rose:#fb7185;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.16);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:29px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;max-width:760px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:250px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;background:var(--emerald);color:#042f2e;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;font-size:12px;color:var(--muted);align-items:center;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:4px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
.cta{background:linear-gradient(135deg,#0c2640,#0f172a);border:1px solid rgba(56,189,248,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px;}
.cta a{background:var(--sky);color:#082f49;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0;}
@media(max-width:700px){.kpis{grid-template-columns:repeat(2,1fr);}}
.kpi{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;}
.kpi .lbl{font-size:10.5px;color:var(--muted);text-transform:uppercase;}
.kpi .val{font-size:19px;font-weight:800;margin-top:3px;}
.bots{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0;}
@media(max-width:700px){.bots{grid-template-columns:repeat(2,1fr);}}
.bot{background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:9px 12px;display:flex;justify-content:space-between;font-size:12.5px;}
.ok{color:#6ee7b7;font-weight:800;}.bad{color:#fb7185;font-weight:800;}
ul.issues{padding-left:18px;color:#fecdd3;font-size:13px;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · AI Crawlability Check</span>
  <h1>robots.txt AI Crawler Matrix &amp; Sitemap Auditor</h1>
  <p class="lead">Check if <code>GPTBot</code>, <code>OAI-SearchBot</code>, <code>ClaudeBot</code>, <code>PerplexityBot</code>, <code>Google-Extended</code>, and <code>Googlebot</code> can crawl your site — plus validate <code>sitemap.xml</code> and sample URL status codes.</p>
  <div class="bar">
    <input id="url-in" type="text" value="https://stripe.com" placeholder="https://example.com" />
    <button class="btn" id="go-btn" onclick="run()">Audit Crawlability</button>
  </div>
  <div class="presets">
    <span>Try:</span>
    <button onclick="pick('https://stripe.com')">stripe.com</button>
    <button onclick="pick('https://docs.anthropic.com')">docs.anthropic.com</button>
    <button onclick="pick('https://heyhafun.com')">heyhafun.com</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Need automated bulk AI Search &amp; /llms.txt audits across client domains?</strong> Use our public Apify Store Actor at <strong>$0.01/site</strong>!
    </div>
    <a href="https://apify.com/deft_pumice/ai-search-llms-auditor" target="_blank" rel="noopener">Run Bulk on Apify →</a>
  </div>
  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="out" style="display:none;"></div>
  <div class="foot">F Labs Developer Tools · Free tier (30 req/hr/IP). Also try <a href="/schema-check" style="color:var(--sky);">Schema Validator</a> · <a href="/headers-audit" style="color:var(--sky);">Security Headers Auditor</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function pick(u){document.getElementById('url-in').value=u;run();}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
async function run(){
  const u=document.getElementById('url-in').value.trim(); if(!u) return;
  const st=document.getElementById('status'), out=document.getElementById('out'), btn=document.getElementById('go-btn');
  btn.disabled=true; st.textContent='Fetching /robots.txt & sitemap.xml...'; out.style.display='none';
  try{
    const r=await fetch('/v1/free/robots-audit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json(); if(!r.ok) throw new Error(d.detail||'Failed');
    const bots=Object.entries(d.aiCrawlerMatrix||{}).map(([k,v])=>`<div class="bot"><span>${esc(k)}</span><span class="${v==='allowed'?'ok':'bad'}">${esc(v.toUpperCase())}</span></div>`).join('');
    const iss=(d.issues||[]).map(i=>`<li>${esc(i)}</li>`).join('')||'<li style="color:#6ee7b7;">All crawlers &amp; sitemap checks look healthy!</li>';
    out.innerHTML=`<div class="card">
      <div class="kpis">
        <div class="kpi"><div class="lbl">Score / Grade</div><div class="val">${d.score}/100 (${esc(d.grade)})</div></div>
        <div class="kpi"><div class="lbl">robots.txt</div><div class="val">HTTP ${d.robotsStatus||0}</div></div>
        <div class="kpi"><div class="lbl">Sitemap Kind</div><div class="val" style="font-size:15px;">${esc(d.sitemapKind||'missing')}</div></div>
        <div class="kpi"><div class="lbl">Sitemap URLs</div><div class="val">${d.sitemapUrlCount||0}</div></div>
      </div>
      <div class="bots">${bots}</div>
      <ul class="issues">${iss}</ul>
    </div>`;
    out.style.display='block'; st.textContent='Done for '+esc(d.origin||u)+'.';
  }catch(e){st.textContent='Error: '+e.message;}
  finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
