"""Free interactive /cron-lab 5-field Cron Expression Explainer & Schedule Generator."""

CRON_LAB_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free Cron Expression Explainer &amp; Next-Run Calculator | F Labs</title>
<meta name="description" content="Explain 5-field cron schedules in plain English, preview next 10 UTC run times, and copy ready-to-use GitHub Actions, Vercel Cron, and Apify Schedule snippets." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:30px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(56,189,248,.16);color:#7dd3fc;border:1px solid rgba(56,189,248,.4);}
h1{margin:12px 0 6px;font-size:29px;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 20px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:220px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:#fcd34d;padding:11px 14px;font-size:18px;font-family:ui-monospace,Menlo,monospace;font-weight:700;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;background:var(--sky);color:#082f49;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:5px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
pre{background:#061024;border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto;font-size:12px;color:#cde2ff;margin:6px 0 0;}
.runs{display:grid;grid-template-columns:repeat(2,1fr);gap:6px;font-family:ui-monospace,Menlo,monospace;font-size:12.5px;}
@media(max-width:650px){.runs{grid-template-columns:1fr;}}
.run-item{background:var(--panel2);padding:7px 10px;border-radius:6px;border:1px solid var(--line);}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:24px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · 100% Local Dev Tool</span>
  <h1>Cron Expression Explainer &amp; Next-Run Calculator</h1>
  <p class="lead">Instant plain-English breakdown, next 10 UTC trigger times, and copy-paste snippets for <strong>GitHub Actions</strong>, <strong>Vercel Cron</strong>, and <strong>Apify Schedules</strong>.</p>
  <div class="bar">
    <input id="expr" type="text" value="0 9 * * 1" />
    <button class="btn" onclick="calc()">Explain &amp; Preview</button>
  </div>
  <div class="presets">
    <button onclick="setC('*/15 * * * *')">Every 15 min</button>
    <button onclick="setC('0 * * * *')">Hourly</button>
    <button onclick="setC('0 9 * * *')">Daily 09:00 UTC</button>
    <button onclick="setC('0 9 * * 1-5')">Weekdays 09:00 UTC</button>
    <button onclick="setC('0 9 * * 1')">Every Mon 09:00 UTC</button>
    <button onclick="setC('0 0 1 * *')">Monthly 1st</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Scheduling weekly EU compliance, AI Search, or MCP security audits?</strong> Run our public Apify Store Actors on cron at <strong>$0.01–$0.02/site</strong>!
    </div>
    <a href="https://apify.com/deft_pumice" target="_blank" rel="noopener">Explore Apify Actors →</a>
  </div>
  <div class="card">
    <div id="desc" style="font-size:18px;font-weight:800;color:#6ee7b7;margin-bottom:12px;"></div>
    <div class="runs" id="runs"></div>
  </div>
  <div class="card">
    <h3 style="margin:0;font-size:14px;">GitHub Actions</h3><pre id="gh"></pre>
    <h3 style="margin:14px 0 0;font-size:14px;">vercel.json Cron</h3><pre id="vc"></pre>
  </div>
  <div class="foot">F Labs Developer Tools · Runs 100% in your browser. Try <a href="/utm-builder" style="color:var(--sky);">UTM Builder</a> · <a href="/llms-audit" style="color:var(--sky);">/llms.txt Auditor</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function setC(v){document.getElementById('expr').value=v;calc();}
function matchField(tok,val,min,max){
  return tok.split(',').some(part=>{
    if(part==='*')return true;
    const [rng,stepS]=part.split('/'); const step=stepS?parseInt(stepS,10):1; if(!step||step<1)return false;
    if(rng==='*')return (val-min)%step===0;
    if(rng.includes('-')){const [a,b]=rng.split('-').map(Number);return val>=a&&val<=b&&(val-a)%step===0;}
    return Number(rng)===val;
  });
}
function explain(p){
  const [m,h,dom,mon,dow]=p;
  if(m.startsWith('*/')&&h==='*'&&dom==='*'&&mon==='*'&&dow==='*') return `Every ${m.slice(2)} minutes (UTC)`;
  const t=`${h==='*'?'every hour':h.padStart(2,'0')}:${m==='*'?'every min':m.padStart(2,'0')}`;
  if(dom==='*'&&mon==='*'&&dow==='*') return `Daily at ${t} UTC`;
  if(dom==='*'&&mon==='*'&&dow==='1-5') return `Every weekday (Mon–Fri) at ${t} UTC`;
  const days=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  if(dom==='*'&&mon==='*'&&/^[0-6]$/.test(dow)) return `Every ${days[Number(dow)]} at ${t} UTC`;
  if(mon==='*'&&dow==='*'&&/^\d+$/.test(dom)) return `Monthly on day ${dom} at ${t} UTC`;
  return `Runs on cron "${p.join(' ')}" (UTC)`;
}
function calc(){
  const raw=document.getElementById('expr').value.trim().split(/\s+/);
  const desc=document.getElementById('desc'), runs=document.getElementById('runs');
  if(raw.length!==5){desc.textContent='Enter exactly 5 space-separated fields: min hour dom mon dow';runs.innerHTML='';return;}
  const [m,h,dom,mon,dow]=raw;
  desc.textContent=explain(raw);
  const out=[]; const cur=new Date(); cur.setUTCSeconds(0,0); cur.setUTCMinutes(cur.getUTCMinutes()+1);
  let guard=0;
  while(out.length<10 && guard<600000){
    guard++;
    if(matchField(mon,cur.getUTCMonth()+1,1,12)&&matchField(dom,cur.getUTCDate(),1,31)&&matchField(dow,cur.getUTCDay(),0,6)&&matchField(h,cur.getUTCHours(),0,23)&&matchField(m,cur.getUTCMinutes(),0,59)){
      out.push(cur.toISOString().replace('T',' ').slice(0,16)+' UTC');
    }
    cur.setUTCMinutes(cur.getUTCMinutes()+1);
  }
  runs.innerHTML=out.map((s,i)=>`<div class="run-item">#${i+1} · ${s}</div>`).join('')||'<div class="run-item">No matches found in next ~1 year.</div>';
  const c=raw.join(' ');
  document.getElementById('gh').textContent=`on:\n  schedule:\n    - cron: "${c}"`;
  document.getElementById('vc').textContent=`{\n  "crons": [{ "path": "/api/job", "schedule": "${c}" }]\n}`;
}
calc();
</script>
</body>
</html>
"""
