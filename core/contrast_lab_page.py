"""Free interactive /contrast-lab WCAG 2.1 AA/AAA Color Contrast Checker."""

CONTRAST_LAB_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free WCAG Color Contrast Checker (AA / AAA) | F Labs</title>
<meta name="description" content="Check foreground and background hex colors against WCAG 2.1 AA and AAA contrast ratios for normal text, large text, and UI components." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:920px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.16);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:28px;}
.lead{color:var(--muted);font-size:14px;margin:0 0 18px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:16px;}
.pickers{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
@media(max-width:600px){.pickers{grid-template-columns:1fr;}}
.prow{display:flex;gap:8px;align-items:center;margin-top:6px;}
input[type=color]{width:54px;height:42px;border:1px solid var(--line2);background:none;border-radius:8px;cursor:pointer;}
input[type=text]{flex:1;background:#070c17;border:1px solid var(--line2);border-radius:8px;color:var(--text);padding:10px 12px;font-family:ui-monospace,Menlo,monospace;font-size:15px;}
.prev{border-radius:12px;padding:26px;text-align:center;margin:14px 0;border:1px solid var(--line2);}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;}
@media(max-width:650px){.kpis{grid-template-columns:repeat(2,1fr);}}
.kpi{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;text-align:center;}
.kpi .lbl{font-size:11px;color:var(--muted);font-weight:700;}.kpi .val{font-size:18px;font-weight:900;margin-top:4px;}
.ok{color:#34d399;}.bad{color:#fb7185;}
.cta{background:linear-gradient(135deg,#0c2640,#0f172a);border:1px solid rgba(56,189,248,.4);border-radius:12px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:16px;}
.cta a{background:var(--sky);color:#082f49;text-decoration:none;font-weight:800;font-size:13px;padding:8px 14px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · WCAG 2.1 Accessibility</span>
  <h1>Color Contrast Checker (AA / AAA)</h1>
  <p class="lead">Instant luminance &amp; contrast ratio check for normal text (4.5:1 AA / 7:1 AAA), large text (3:1 AA / 4.5:1 AAA), and buttons.</p>
  <div class="card">
    <div class="pickers">
      <div><label>Foreground Text</label><div class="prow"><input type="color" id="fgp" value="#f8fafc" oninput="sync('fgp','fgt')"><input type="text" id="fgt" value="#f8fafc" oninput="sync('fgt','fgp')"></div></div>
      <div><label>Background Color</label><div class="prow"><input type="color" id="bgp" value="#0f172a" oninput="sync('bgp','bgt')"><input type="text" id="bgt" value="#0f172a" oninput="sync('bgt','bgp')"></div></div>
    </div>
    <div class="prev" id="prev"><div style="font-size:26px;font-weight:900;">Accessible Headline Sample</div><div style="font-size:15px;margin-top:6px;">Readable body copy helps every visitor — and prepares your site for EU Accessibility Act checks.</div></div>
    <div class="kpis">
      <div class="kpi"><div class="lbl">Contrast Ratio</div><div class="val" id="rat">-</div></div>
      <div class="kpi"><div class="lbl">Normal AA (4.5:1)</div><div class="val" id="aa">-</div></div>
      <div class="kpi"><div class="lbl">Normal AAA (7:1)</div><div class="val" id="aaa">-</div></div>
      <div class="kpi"><div class="lbl">Large AA (3:1)</div><div class="val" id="laa">-</div></div>
    </div>
  </div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;"><strong>Want a full site accessibility &amp; SEO check?</strong> Run our free <a href="/a11y-audit" style="background:none;color:#7dd3fc;padding:0;">WCAG Quick Auditor</a> or 5-in-1 Site Audit!</div>
    <a href="/site-audit">Open 5-in-1 Site Audit →</a>
  </div>
  <div class="foot">F Labs Developer Tools · Runs 100% locally. Back to <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function hexRgb(h){h=h.replace('#','');if(h.length===3)h=h.split('').map(c=>c+c).join('');if(!/^[0-9a-f]{6}$/i.test(h))return null;return[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];}
function lum(rgb){return rgb.map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}).reduce((a,v,i)=>a+v*[0.2126,0.7152,0.0722][i],0);}
function sync(src,dst){document.getElementById(dst).value=document.getElementById(src).value;calc();}
function badge(id,ok){const e=document.getElementById(id);e.textContent=ok?'PASS':'FAIL';e.className='val '+(ok?'ok':'bad');}
function calc(){
  const fg=hexRgb(document.getElementById('fgt').value), bg=hexRgb(document.getElementById('bgt').value);
  if(!fg||!bg)return;
  const l1=lum(fg),l2=lum(bg),r=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
  document.getElementById('rat').textContent=r.toFixed(2)+':1';
  document.getElementById('prev').style.color=document.getElementById('fgt').value;
  document.getElementById('prev').style.background=document.getElementById('bgt').value;
  badge('aa',r>=4.5);badge('aaa',r>=7);badge('laa',r>=3);
}
calc();
</script>
</body>
</html>
"""
