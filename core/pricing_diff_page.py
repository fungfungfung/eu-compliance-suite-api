"""Free interactive /pricing-diff SaaS pricing extractor funneling to Apify Store #6."""

PRICING_DIFF_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free SaaS Pricing-Page &amp; Competitor Offer Extractor | F Labs</title>
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(245,158,11,.16);color:#fcd34d;border:1px solid rgba(245,158,11,.4);}
h1{margin:12px 0 6px;font-size:29px;letter-spacing:-0.02em;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;max-width:760px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:250px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;}
.btn-go{background:var(--amber);color:#0f172a;}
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
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:10px;}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Diff-Ready Competitor Intel</span>
  <h1>SaaS Pricing-Page &amp; Competitor Offer Extractor</h1>
  <p class="lead">Extract structured pricing tiers, billing intervals, annual discounts, free/enterprise flags, and a deterministic SHA-256 <code>pricingHash</code> for automated change alerts.</p>
  <div class="bar">
    <input id="url-in" type="text" value="https://linear.app/pricing" placeholder="https://competitor.com/pricing" />
    <button class="btn btn-go" id="go-btn" onclick="run()">Extract Pricing</button>
  </div>
  <div class="presets">
    <span>Try:</span>
    <button onclick="pick('https://linear.app/pricing')">linear.app/pricing</button>
    <button onclick="pick('https://vercel.com/pricing')">vercel.com/pricing</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Monitor 50–1,000 competitor pricing pages on schedule?</strong> Plug our Apify Store Actor into n8n/Make at <strong>$0.01/page</strong>!
    </div>
    <a href="https://apify.com/deft_pumice/saas-pricing-page-extractor" target="_blank" rel="noopener">Schedule on Apify →</a>
  </div>
  <div id="status" style="color:var(--sky);font-size:13px;margin-bottom:10px;"></div>
  <div id="out" style="display:none;"></div>
  <div class="foot">F Labs Developer Tools · Rate-limited free tier (30 req/hr/IP). Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function pick(u){document.getElementById('url-in').value=u;run();}
async function run(){
  const u=document.getElementById('url-in').value.trim(); if(!u) return;
  const st=document.getElementById('status'), out=document.getElementById('out'), btn=document.getElementById('go-btn');
  btn.disabled=true; st.textContent='Extracting pricing tiers & computing SHA-256 pricingHash...'; out.style.display='none';
  try{
    const r=await fetch('/v1/free/pricing-diff',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json(); if(!r.ok) throw new Error(d.detail||'Failed');
    const rows=(d.pricesFound||[]).map(p=>`<tr><td><b>${p.raw}</b></td><td>${p.currency}</td><td>${p.amount}</td><td>${p.interval}</td></tr>`).join('')||'<tr><td colspan="4">No explicit numeric prices found (possible JS-only or custom pricing).</td></tr>';
    out.innerHTML=`<div class="card">
      <div style="font-size:12px;color:var(--muted);">Diff Hash (SHA-256): <code style="color:#6ee7b7;font-size:14px;">${d.pricingHash||'n/a'}</code></div>
      <div class="kpis">
        <div class="kpi"><div class="lbl">Min / Max Paid</div><div class="val">${d.minPrice||0} – ${d.maxPrice||0}</div></div>
        <div class="kpi"><div class="lbl">Plans Detected</div><div class="val">${d.planCount||0}</div></div>
        <div class="kpi"><div class="lbl">Free / Ent</div><div class="val" style="font-size:15px;">${d.hasFreeTier?'FREE ':'NO FREE '}· ${d.hasEnterpriseCustom?'ENT':'NO ENT'}</div></div>
        <div class="kpi"><div class="lbl">Annual % Off</div><div class="val">${d.annualDiscountPct?d.annualDiscountPct+'%':'n/a'}</div></div>
      </div>
      <div style="font-size:12.5px;color:var(--muted);margin-bottom:8px;">Tiers: <b>${(d.planHeadings||[]).join(', ')||'None detected'}</b></div>
      <table><thead><tr><th>Raw</th><th>Curr</th><th>Amount</th><th>Interval</th></tr></thead><tbody>${rows}</tbody></table>
    </div>`;
    out.style.display='block'; st.textContent='Done.';
  }catch(e){st.textContent='Error: '+e.message;}
  finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
