"""Free interactive /regex-lab Client-Side Regex Tester & Highlighter."""

REGEX_LAB_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free Online Regex Tester &amp; Match Highlighter | F Labs</title>
<meta name="description" content="Test JavaScript/ECMA regular expressions locally with live match highlighting, capture group preview, and common SEO/dev presets." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;--rose:#fb7185;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(245,158,11,.16);color:#fcd34d;border:1px solid rgba(245,158,11,.4);}
h1{margin:12px 0 6px;font-size:28px;}
.lead{color:var(--muted);font-size:14px;margin:0 0 16px;}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;}
.bar input{background:#070c17;border:1px solid var(--line2);border-radius:8px;color:#fcd34d;padding:10px 12px;font-family:ui-monospace,Menlo,monospace;font-size:14px;}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;}
.presets button{background:var(--panel2);border:1px solid var(--line2);color:#cbd5e1;padding:4px 10px;border-radius:6px;cursor:pointer;font-size:12px;}
textarea{width:100%;height:140px;background:#070c17;border:1px solid var(--line2);border-radius:10px;color:#e2e8f0;padding:12px;font-family:ui-monospace,Menlo,monospace;font-size:13px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;margin-top:12px;font-family:ui-monospace,Menlo,monospace;font-size:13px;white-space:pre-wrap;word-break:break-word;}
mark{background:rgba(16,185,129,.35);color:#fff;border-radius:3px;padding:0 2px;}
.cta{background:linear-gradient(135deg,#072c24,#0f172a);border:1px solid rgba(16,185,129,.4);border-radius:12px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:16px;}
.cta a{background:var(--emerald);color:#042f2e;text-decoration:none;font-weight:800;font-size:13px;padding:8px 14px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · 100% Browser-Local</span>
  <h1>Online Regex Tester &amp; Match Highlighter</h1>
  <p class="lead">Fast, private client-side regular expression debugger with instant highlighting and common web/SEO presets.</p>
  <div class="bar">
    <input id="pat" style="flex:1;min-width:240px;" value="https?://[^\s/$.?#].[^\s]*" oninput="run()" />
    <input id="flg" style="width:90px;" value="gi" oninput="run()" />
  </div>
  <div class="presets">
    <button onclick="setP('https?://[^\\s/$.?#].[^\\s]*','gi')">URLs</button>
    <button onclick="setP('[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}','gi')">Emails</button>
    <button onclick="setP('\\$[0-9,]+(?:\\.[0-9]{2})?','g')">USD Prices</button>
    <button onclick="setP('\\b\\d{4}-\\d{2}-\\d{2}\\b','g')">ISO Dates</button>
  </div>
  <textarea id="txt" oninput="run()">Check https://eu-compliance-suite-api-w9d7.vercel.app on 2026-12-25. Contact: hello@example.com — Bundle price $6.90 (reg $40.98).</textarea>
  <div id="cnt" style="color:var(--sky);font-size:13px;margin-top:10px;"></div>
  <div class="card" id="out"></div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Need automated EU compliance, AI Search, or pricing scraping?</strong> Run our public Apify Store Actors at <strong>$0.01–$0.02/URL</strong>!
    </div>
    <a href="https://apify.com/deft_pumice" target="_blank" rel="noopener">Browse Apify Store →</a>
  </div>
  <div class="foot">F Labs Developer Tools · Also try <a href="/json-format" style="color:var(--sky);">JSON Formatter</a> · <a href="/cron-lab" style="color:var(--sky);">Cron Explainer</a> · <a href="/utm-builder" style="color:var(--sky);">UTM Builder</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function setP(p,f){document.getElementById('pat').value=p;document.getElementById('flg').value=f;run();}
function run(){
  const p=document.getElementById('pat').value, f=document.getElementById('flg').value, t=document.getElementById('txt').value;
  try{
    const re=new RegExp(p,f.includes('g')?f:f+'g');
    let last=0, n=0, html='';
    for(const m of t.matchAll(re)){
      if(!m[0].length) continue;
      n++; html+=esc(t.slice(last,m.index))+'<mark>'+esc(m[0])+'</mark>'; last=m.index+m[0].length;
    }
    html+=esc(t.slice(last));
    document.getElementById('cnt').textContent=`Matches found: ${n}`;
    document.getElementById('out').innerHTML=html;
  }catch(e){
    document.getElementById('cnt').textContent='Regex error: '+e.message;
  }
}
run();
</script>
</body>
</html>
"""
