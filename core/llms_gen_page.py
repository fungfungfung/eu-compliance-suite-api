"""Free interactive /llms-gen llms.txt Generator ('Diagnose -> Fix' loop)."""

LLMS_GEN_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free /llms.txt Generator (llmstxt.org Format) | F Labs</title>
<meta name="description" content="Auto-generate a clean, llmstxt.org-compliant /llms.txt file from any website's homepage and sitemap.xml in 3 seconds." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--amber:#f59e0b;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.16);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:29px;}
.lead{color:var(--muted);font-size:14.5px;margin:0 0 18px;}
.bar{display:flex;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px;margin-bottom:14px;flex-wrap:wrap;}
.bar input{flex:1;min-width:250px;background:#070c17;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font-size:14px;}
.btn{border:0;border-radius:8px;padding:11px 20px;font-weight:800;font-size:14px;cursor:pointer;background:var(--emerald);color:#042f2e;}
.btn2{border:1px solid var(--line2);border-radius:8px;padding:8px 14px;font-weight:700;font-size:13px;cursor:pointer;background:var(--panel2);color:#e2e8f0;}
.cta{background:linear-gradient(135deg,#0c2640,#0f172a);border:1px solid rgba(56,189,248,.4);border-radius:12px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:18px;}
.cta a{background:var(--amber);color:#0f172a;text-decoration:none;font-weight:800;font-size:13px;padding:9px 16px;border-radius:8px;white-space:nowrap;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;}
textarea{width:100%;height:340px;background:#061024;border:1px solid var(--line2);border-radius:10px;color:#cde2ff;padding:14px;font-family:ui-monospace,Menlo,monospace;font-size:12.5px;margin-top:10px;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Fix Your AI Search Score</span>
  <h1>Auto-Generate <code>/llms.txt</code> in 3 Seconds</h1>
  <p class="lead">Crawl any public website's homepage metadata and <code>sitemap.xml</code> to output a clean, ready-to-upload <strong>llmstxt.org</strong> file for ChatGPT, Claude, and Perplexity.</p>
  <div class="bar">
    <input id="url-in" type="text" value="https://heyhafun.com" placeholder="https://example.com" />
    <button class="btn" id="go-btn" onclick="run()">Generate llms.txt</button>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Done uploading?</strong> Re-score with <a href="/llms-audit" style="background:none;color:#7dd3fc;padding:0;">/llms.txt Auditor</a> — or monitor 50–1,000 client sites automatically on <strong>Apify Store ($0.01/site)</strong>!
    </div>
    <a href="https://apify.com/deft_pumice/ai-search-llms-auditor" target="_blank" rel="noopener">Monitor on Apify →</a>
  </div>
  <div id="st" style="color:var(--sky);font-size:13px;margin-bottom:8px;"></div>
  <div class="card" id="box" style="display:none;">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <span id="meta" style="font-size:13px;color:var(--muted);"></span>
      <div style="display:flex;gap:8px;"><button class="btn2" onclick="copyTxt()">Copy llms.txt</button><button class="btn2" onclick="dlTxt()">Download llms.txt</button></div>
    </div>
    <textarea id="out"></textarea>
  </div>
  <div class="foot">F Labs Developer Tools · Free tier (30 req/hr/IP). Back to <a href="/" style="color:var(--sky);">F Labs Hub</a> · <a href="/site-audit" style="color:var(--sky);">5-in-1 Site Audit</a>.</div>
</div>
<script>
function copyTxt(){navigator.clipboard&&navigator.clipboard.writeText(document.getElementById('out').value);}
function dlTxt(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([document.getElementById('out').value],{type:'text/plain'}));a.download='llms.txt';a.click();}
async function run(){
  const u=document.getElementById('url-in').value.trim();if(!u)return;
  const st=document.getElementById('st'),btn=document.getElementById('go-btn'),box=document.getElementById('box');
  btn.disabled=true;st.textContent='Fetching homepage metadata & sitemap.xml...';box.style.display='none';
  try{
    const r=await fetch('/v1/free/llms-gen',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
    const d=await r.json();if(!r.ok)throw new Error(d.detail||'Failed');
    document.getElementById('out').value=d.llmsTxt||'';
    document.getElementById('meta').textContent=`Source: ${d.source} · ${d.linkCount} key links extracted`;
    box.style.display='block';st.textContent='Ready! Upload this file to '+d.origin+'/llms.txt';
  }catch(e){st.textContent='Error: '+e.message;}finally{btn.disabled=false;}
}
</script>
</body>
</html>
"""
