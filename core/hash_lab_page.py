"""Free browser-local /hash-lab SHA-256/512 Hasher, UUID v4 & Password Generator."""

HASH_LAB_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Free Local SHA-256 Hash, UUID v4 &amp; Password Generator | F Labs</title>
<meta name="description" content="Generate SHA-256/SHA-512 hashes, batch UUID v4 identifiers, and cryptographically strong passwords locally using Web Crypto API." />
<style>
:root{--bg:#0b1120;--panel:#0f172a;--panel2:#131f37;--line:#1e293b;--line2:#334155;--text:#f8fafc;--muted:#94a3b8;--emerald:#10b981;--sky:#38bdf8;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;line-height:1.5;padding:0 0 60px;}
.wrap{max-width:920px;margin:0 auto;padding:28px 20px;}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:rgba(56,189,248,.16);color:#7dd3fc;border:1px solid rgba(56,189,248,.4);}
h1{margin:12px 0 6px;font-size:28px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;margin-bottom:14px;}
textarea,input{width:100%;background:#070c17;border:1px solid var(--line2);border-radius:8px;color:#cde2ff;padding:10px 12px;font-family:ui-monospace,Menlo,monospace;font-size:13px;}
.btn{border:0;border-radius:8px;padding:9px 15px;font-weight:800;font-size:13px;cursor:pointer;background:var(--emerald);color:#042f2e;margin-top:8px;}
pre{background:#061024;border:1px solid var(--line);border-radius:8px;padding:10px;overflow-x:auto;font-size:12px;color:#6ee7b7;word-break:break-all;margin:8px 0 0;}
.foot{font-size:11.5px;color:#64748b;border-top:1px solid var(--line);padding-top:14px;margin-top:20px;}
</style>
</head>
<body>
<div class="wrap">
  <span class="badge">F Labs · Web Crypto · Zero Upload</span>
  <h1>SHA-256 Hash, UUID v4 &amp; Password Generator</h1>
  <div class="card"><h3 style="margin:0 0 8px;">1. SHA-256 / SHA-512 Hash</h3><textarea id="txt" rows="2" oninput="doHash()">hello world</textarea><pre id="h256"></pre><pre id="h512"></pre></div>
  <div class="card"><h3 style="margin:0 0 8px;">2. Batch UUID v4</h3><button class="btn" onclick="doUuids()">Generate 10 UUIDs</button><pre id="uu"></pre></div>
  <div class="card"><h3 style="margin:0 0 8px;">3. Secure Random Password (24 chars)</h3><button class="btn" onclick="doPw()">Generate Strong Password</button><pre id="pw"></pre></div>
  <div class="foot">F Labs Developer Tools · Also try <a href="/jwt-decode" style="color:var(--sky);">JWT Decoder</a> · <a href="/site-audit" style="color:var(--sky);">5-in-1 Site Audit</a> · <a href="/" style="color:var(--sky);">F Labs Hub</a>.</div>
</div>
<script>
async function digest(alg,t){const b=await crypto.subtle.digest(alg,new TextEncoder().encode(t));return Array.from(new Uint8Array(b)).map(x=>x.toString(16).padStart(2,'0')).join('');}
async function doHash(){const t=document.getElementById('txt').value;document.getElementById('h256').textContent='SHA-256: '+await digest('SHA-256',t);document.getElementById('h512').textContent='SHA-512: '+await digest('SHA-512',t);}
function doUuids(){const a=[];for(let i=0;i<10;i++)a.push(crypto.randomUUID());document.getElementById('uu').textContent=a.join('\n');}
function doPw(){const ch='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%^&*-_',r=new Uint32Array(24);crypto.getRandomValues(r);document.getElementById('pw').textContent=Array.from(r,x=>ch[x%ch.length]).join('');}
doHash();doUuids();doPw();
</script>
</body>
</html>
"""
