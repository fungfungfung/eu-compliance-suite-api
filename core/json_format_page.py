"""Free interactive /json-format JSON Validator, Formatter & LLM Token Minifier."""

JSON_FORMAT_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free JSON Formatter, Validator &amp; LLM Token Minifier | F Labs</title>
<meta name="description" content="Format, validate, sort keys, and minify JSON 100% locally in your browser. Instantly see exact byte and LLM token savings." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;--rose:#fb7185;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:1020px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(16,185,129,.16);color:#6ee7b7;border:1px solid rgba(16,185,129,.4);}
h1{margin:12px 0 6px;font-size:28px;}
.lead{color:var(--muted);font-size:14px;margin:0 0 16px;}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;}
.btn{border:0;border-radius:8px;padding:9px 16px;font-weight:800;font-size:13px;cursor:pointer;background:var(--emerald);color:#042f2e;}
.btn2{border:1px solid var(--line2);border-radius:8px;padding:9px 14px;font-weight:700;font-size:13px;cursor:pointer;background:var(--panel2);color:#e2e8f0;}
textarea{width:100%;height:340px;background:#070c17;border:1px solid var(--line2);border-radius:12px;color:#cde2ff;padding:14px;font-family:ui-monospace,Menlo,monospace;font-size:12.5px;line-height:1.5;}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:10px 0;font-size:13px;color:var(--sky);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;}
.cta{background:linear-gradient(135deg,#0c2640,#0f172a);border:1px solid rgba(56,189,248,.4);border-radius:12px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:16px;}
.cta a{background:var(--sky);color:#082f49;text-decoration:none;font-weight:800;font-size:13px;padding:8px 14px;border-radius:8px;white-space:nowrap;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · 100% Local · Zero Data Uploaded</span>
  <h1>JSON Formatter, Validator &amp; LLM Token Minifier</h1>
  <p class="lead">Beautify, validate, sort keys, or compact MCP/OpenAPI JSON schemas directly in your browser to cut prompt token waste.</p>
  <div class="bar">
    <button class="btn" onclick="fmt(2)">Format (2 spaces)</button>
    <button class="btn2" onclick="fmt(0)">Minify (Save Tokens)</button>
    <button class="btn2" onclick="sortKeys()">Sort Keys A–Z</button>
    <button class="btn2" onclick="navigator.clipboard&&navigator.clipboard.writeText(document.getElementById('io').value)">Copy</button>
  </div>
  <textarea id="io">{
  "server": "eu-2026-digital-compliance-mcp",
  "tools": ["audit_eu_ai_act", "audit_jsonld_schema", "audit_security_headers"],
  "readOnly": true
}</textarea>
  <div class="stat" id="st">Ready.</div>
  <div class="cta">
    <div style="font-size:13px;color:#e2e8f0;flex:1;min-width:240px;">
      <strong>Building AI agents or MCP servers?</strong> Audit schema bloat &amp; security live with <strong>MCP Server Security Auditor</strong> ($0.01/endpoint on Apify)!
    </div>
    <a href="/mcp-audit">Try MCP Auditor Free →</a>
  </div>
  <div class="foot">F Labs Developer Tools · Also try <a href="/token-lab" style="color:var(--sky);">Token Lab</a> · <a href="/openapi-audit" style="color:var(--sky);">OpenAPI Linter</a> · <a href="/regex-lab" style="color:var(--sky);">Regex Tester</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
function sortObj(x){if(Array.isArray(x))return x.map(sortObj);if(x&&typeof x==='object'){const o={};Object.keys(x).sort().forEach(k=>o[k]=sortObj(x[k]));return o;}return x;}
function report(before,after,msg){
  const tb=Math.round(before/4), ta=Math.round(after/4), d=tb-ta;
  document.getElementById('st').innerHTML=`<span>${msg}</span><span>${before} → ${after} bytes (~${ta} tokens${d>0?', saved ~'+d+' tok':''})</span>`;
}
function fmt(sp){
  const el=document.getElementById('io'), b=el.value.length;
  try{const v=JSON.parse(el.value);el.value=JSON.stringify(v,null,sp);report(b,el.value.length,sp?'Valid JSON formatted.':'Valid JSON minified.');}
  catch(e){document.getElementById('st').innerHTML=`<span style="color:#fb7185;">Invalid JSON: ${e.message}</span>`;}
}
function sortKeys(){
  const el=document.getElementById('io'), b=el.value.length;
  try{const v=sortObj(JSON.parse(el.value));el.value=JSON.stringify(v,null,2);report(b,el.value.length,'Valid JSON sorted A–Z.');}
  catch(e){document.getElementById('st').innerHTML=`<span style="color:#fb7185;">Invalid JSON: ${e.message}</span>`;}
}
</script>
</body>
</html>
"""
