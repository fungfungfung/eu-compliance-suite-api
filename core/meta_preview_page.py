"""Free interactive /meta-preview Social Share Card (Google, X, LinkedIn, Slack) Previewer."""

META_PREVIEW_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free Social Share Card &amp; Google SERP Previewer | F Labs</title>
<meta name="description" content="Preview how your link looks on Google Search, X/Twitter, LinkedIn, and Slack before you post. Live HTML meta check + editable simulator." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:1000px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(56,189,248,.16);color:#7dd3fc;border:1px solid rgba(56,189,248,.4);}
h1{margin:12px 0 6px;font-size:28px;}
.lead{color:var(--muted);font-size:14px;margin:0 0 18px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
@media(max-width:780px){.grid2{grid-template-columns:1fr;}}
label{display:block;font-size:12px;color:var(--muted);font-weight:700;margin:8px 0 4px;}
input,textarea{width:100%;background:#070c17;border:1px solid var(--line2);border-radius:8px;color:var(--text);padding:10px 12px;font-size:13.5px;}
.btn{border:0;border-radius:8px;padding:10px 18px;font-weight:800;font-size:13.5px;cursor:pointer;background:var(--sky);color:#082f49;}
.serp{background:#fff;color:#202124;border-radius:10px;padding:16px;font-family:Arial,sans-serif;}
.serp .u{font-size:12px;color:#4d5156;}.serp .t{font-size:18px;color:#1a0dab;margin:3px 0;}.serp .d{font-size:13px;color:#4d5156;}
.og{background:#15202b;border:1px solid #38444d;border-radius:12px;overflow:hidden;}
.og-img{height:130px;background:linear-gradient(135deg,#0f3b58,#0b1120);display:flex;align-items:center;justify-content:center;color:#7dd3fc;font-size:12px;font-weight:700;}
.og-body{padding:12px 14px;}.og-body .d{font-size:12px;color:#94a3b8;margin-top:4px;}
.slack{background:#1a1d21;border-left:4px solid #38bdf8;border-radius:4px;padding:12px 14px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:14px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:8px 14px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · SEO &amp; Growth Tool</span>
  <h1>Social Share Card &amp; Google SERP Previewer</h1>
  <p class="lead">Edit your title, description, and URL to instantly see pixel truncation &amp; card rendering across <strong>Google Search</strong>, <strong>X / LinkedIn</strong>, and <strong>Slack / Discord</strong> — or fetch any live URL's tags.</p>
  <div class="card">
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
      <input id="fetch-u" style="flex:1;min-width:220px;" value="https://stripe.com" placeholder="https://example.com" />
      <button class="btn" onclick="pull()">Fetch Live Tags</button>
    </div>
    <div id="st" style="font-size:12px;color:var(--sky);"></div>
    <label>Page Title (<span id="tc">0</span> / 60 chars)</label>
    <input id="ti" value="F Labs — Free 5-in-1 Website Health & AI Search Audit" oninput="render()" />
    <label>Meta Description (<span id="dc">0</span> / 160 chars)</label>
    <textarea id="de" rows="2" oninput="render()">Audit JSON-LD, AI crawler robots.txt, security headers, WCAG, and EU AI Act/EmpCo compliance in one click.</textarea>
    <label>Canonical URL</label>
    <input id="ur" value="https://eu-compliance-suite-api-w9d7.vercel.app/site-audit" oninput="render()" />
  </div>
  <div class="grid2">
    <div class="card"><div style="font-size:12px;color:var(--muted);margin-bottom:8px;font-weight:700;">GOOGLE SEARCH PREVIEW</div><div class="serp"><div class="u" id="su"></div><div class="t" id="stitle"></div><div class="d" id="sdesc"></div></div></div>
    <div class="card"><div style="font-size:12px;color:var(--muted);margin-bottom:8px;font-weight:700;">X / LINKEDIN CARD</div><div class="og"><div class="og-img">1200 × 630 og:image preview</div><div class="og-body"><div style="font-weight:800;font-size:15px;" id="ot"></div><div class="d" id="od"></div><div style="font-size:11px;color:#64748b;margin-top:4px;" id="oh"></div></div></div></div>
  </div>
  <div class="card"><div style="font-size:12px;color:var(--muted);margin-bottom:8px;font-weight:700;">SLACK / DISCORD UNFURL</div><div class="slack"><div style="color:#38bdf8;font-weight:700;font-size:14px;" id="slt"></div><div style="font-size:13px;color:#d1d5db;margin-top:3px;" id="sld"></div></div></div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Want a full 5-dimension client audit (Schema, AI Crawlers, Security, WCAG, EU)?</strong>
    </div>
    <a href="/site-audit">Open 5-in-1 Site Audit →</a>
  </div>
  <div class="foot">F Labs Developer Tools · Also try <a href="/schema-check" style="color:var(--sky);">Schema Validator</a> · <a href="/robots-audit" style="color:var(--sky);">AI Crawler Matrix</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function host(u){try{return new URL(u).hostname;}catch(e){return u;}}
function render(){
  const t=document.getElementById('ti').value, d=document.getElementById('de').value, u=document.getElementById('ur').value;
  document.getElementById('tc').textContent=t.length; document.getElementById('dc').textContent=d.length;
  document.getElementById('su').textContent=u; document.getElementById('stitle').textContent=t.slice(0,65)+(t.length>65?'…':'');
  document.getElementById('sdesc').textContent=d.slice(0,160)+(d.length>160?'…':'');
  document.getElementById('ot').textContent=t; document.getElementById('od').textContent=d.slice(0,110); document.getElementById('oh').textContent=host(u);
  document.getElementById('slt').textContent=t; document.getElementById('sld').textContent=d;
}
async function pull(){
  const u=document.getElementById('fetch-u').value.trim(), st=document.getElementById('st');
  st.textContent='Fetching live tags...';
  try{
    const r=await fetch('/v1/free/schema-check',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json(); if(!r.ok) throw new Error(d.detail||'Failed');
    if(d.title) document.getElementById('ti').value=d.title;
    if(d.canonical||d.url) document.getElementById('ur').value=d.canonical||d.url;
    st.textContent='Loaded! Schema Score: '+d.score+'/100 ('+d.grade+')'; render();
  }catch(e){st.textContent='Error: '+e.message;}
}
render();
</script>
</body>
</html>
"""
