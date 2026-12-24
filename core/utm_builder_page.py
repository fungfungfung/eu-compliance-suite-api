"""Free interactive /utm-builder Campaign URL Builder & Batch CSV Exporter."""

UTM_BUILDER_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free Bulk UTM Link Builder &amp; CSV Exporter | F Labs</title>
<meta name="description" content="Build clean, standardized UTM tracking URLs for single or multi-channel campaigns. 100% browser-local with one-click copy and CSV export." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.16);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:29px;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;}
@media(max-width:650px){.grid{grid-template-columns:1fr;}}
label{display:block;font-size:12px;color:var(--muted);font-weight:700;margin-bottom:4px;}
input,textarea{width:100%;background:#070c17;border:1px solid var(--line2);border-radius:8px;color:var(--text);padding:10px 12px;font-size:13.5px;}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px;}
.btn{border:0;border-radius:8px;padding:10px 18px;font-weight:800;font-size:13.5px;cursor:pointer;background:var(--emerald);color:#042f2e;}
.btn2{border:1px solid var(--line2);border-radius:8px;padding:10px 16px;font-weight:700;font-size:13.5px;cursor:pointer;background:var(--panel2);color:#e2e8f0;}
pre{background:#061024;border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto;font-size:12.5px;color:#7dd3fc;white-space:pre-wrap;word-break:break-all;}
.cta{background:linear-gradient(135deg,#0c2640,#0f172a);border:1px solid rgba(56,189,248,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px;}
.cta a{background:var(--amber);color:#0f172a;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Marketing &amp; Analytics Tool</span>
  <h1>Bulk UTM Campaign Link Builder</h1>
  <p class="lead">Generate clean, lowercase, GA4-ready UTM links across multiple channels simultaneously. Zero login, 100% browser-local, one-click CSV export.</p>
  <div class="card">
    <div style="margin-bottom:12px;"><label>Base URL</label><input id="base" value="https://example.com/landing" /></div>
    <div class="grid">
      <div><label>utm_source (comma-separated for batch)</label><input id="src" value="newsletter,reddit,github" /></div>
      <div><label>utm_medium</label><input id="med" value="social" /></div>
      <div><label>utm_campaign</label><input id="camp" value="winter_launch_2026" /></div>
      <div><label>utm_content (optional)</label><input id="cont" value="hero_cta" /></div>
    </div>
    <div class="btns">
      <button class="btn" onclick="gen()">Generate Links</button>
      <button class="btn2" onclick="copyAll()">Copy All</button>
      <button class="btn2" onclick="dlCsv()">Download CSV</button>
    </div>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Reconciling Stripe, Gumroad &amp; affiliate CSVs locally for tax prep?</strong> Check out <strong>LedgerMint Local Pro</strong> ($19 one-time, 100% offline)!
    </div>
    <a href="/ledgermint?demo=1">Try LedgerMint Free →</a>
  </div>
  <div class="card"><pre id="out"></pre></div>
  <div class="foot">F Labs Developer Tools · Also try <a href="/cron-lab" style="color:var(--sky);">Cron Explainer</a> · <a href="/schema-check" style="color:var(--sky);">Schema Validator</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
let rows=[];
function clean(s){return s.trim().toLowerCase().replace(/\s+/g,'_');}
function gen(){
  const base=document.getElementById('base').value.trim();
  const srcs=document.getElementById('src').value.split(',').map(clean).filter(Boolean);
  const med=clean(document.getElementById('med').value), camp=clean(document.getElementById('camp').value), cont=clean(document.getElementById('cont').value);
  rows=[];
  try{
    srcs.forEach(s=>{
      const u=new URL(base);
      if(s)u.searchParams.set('utm_source',s);
      if(med)u.searchParams.set('utm_medium',med);
      if(camp)u.searchParams.set('utm_campaign',camp);
      if(cont)u.searchParams.set('utm_content',cont);
      rows.push({source:s,medium:med,campaign:camp,url:u.toString()});
    });
    document.getElementById('out').textContent=rows.map(r=>r.url).join('\n');
  }catch(e){document.getElementById('out').textContent='Invalid base URL: '+e.message;}
}
function copyAll(){navigator.clipboard&&navigator.clipboard.writeText(rows.map(r=>r.url).join('\n'));}
function dlCsv(){
  if(!rows.length)gen();
  const csv='utm_source,utm_medium,utm_campaign,url\n'+rows.map(r=>[r.source,r.medium,r.campaign,'"'+r.url+'"'].join(',')).join('\n');
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'})); a.download='utm_links.csv'; a.click();
}
gen();
</script>
</body>
</html>
"""
