"""Free browser-local /md-table CSV/TSV to Markdown Table Converter."""

MD_TABLE_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free CSV / Excel to Markdown Table Converter | F Labs</title>
<meta name="description" content="Paste CSV, TSV, or Excel cells and convert instantly into a clean, aligned GitHub-Flavored Markdown table locally in your browser." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:960px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.16);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:28px;}
textarea{width:100%;height:180px;background:#070c17;border:1px solid var(--line2);border-radius:10px;color:#cde2ff;padding:12px;font-family:ui-monospace,Menlo,monospace;font-size:13px;}
.btn{border:0;border-radius:8px;padding:9px 16px;font-weight:800;font-size:13px;cursor:pointer;background:var(--emerald);color:#042f2e;margin:10px 8px 10px 0;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:20px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · 100% Local Dev &amp; Docs Tool</span>
  <h1>CSV / TSV / Excel → Markdown Table Converter</h1>
  <textarea id="in" oninput="conv()">Tool,Cost,Best For
/site-audit,Free,5-in-1 Website Audit
/llms-gen,Free,Generate llms.txt
Apify Store,$0.01/site,Batch Automation</textarea>
  <div><button class="btn" onclick="conv('left')">Left Align</button><button class="btn" onclick="conv('center')">Center Align</button><button class="btn" onclick="navigator.clipboard&&navigator.clipboard.writeText(document.getElementById('out').value)">Copy Markdown</button></div>
  <textarea id="out" readonly></textarea>
  <div class="foot">F Labs Developer Tools · Also try <a href="/llms-gen" style="color:var(--sky);">llms.txt Generator</a> · <a href="/json-format" style="color:var(--sky);">JSON Formatter</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function conv(al='left'){
  const lines=document.getElementById('in').value.trim().split('\n').filter(Boolean);
  if(!lines.length)return;
  const sep=lines[0].includes('\t')?'\t':',';
  const rows=lines.map(l=>l.split(sep).map(c=>c.trim()));
  const cols=Math.max(...rows.map(r=>r.length));
  const norm=rows.map(r=>{while(r.length<cols)r.push('');return r;});
  const dv=al==='center'?':---:':':---';
  const out=['| '+norm[0].join(' | ')+' |','| '+Array(cols).fill(dv).join(' | ')+' |',...norm.slice(1).map(r=>'| '+r.join(' | ')+' |')].join('\n');
  document.getElementById('out').value=out;
}
conv();
</script>
</body>
</html>
"""
