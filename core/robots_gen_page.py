"""Pure client-side AI Crawler robots.txt Policy Generator (/robots-gen)."""
from __future__ import annotations

ROBOTS_GEN_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>AI Crawler robots.txt Policy Generator (2026) | F Labs</title>
  <meta name="description" content="Generate clean robots.txt policies for GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot, and more. 100% browser-local." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#38bdf8; --ok:#34d399; --am:#f59e0b; --bad:#f87171; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:980px; margin:0 auto; padding:28px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#0f2942; color:var(--acc); font-size:12px; font-weight:700; letter-spacing:.04em; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 18px; color:var(--mut); }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:12px; }
    .grid2 { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:14px; }
    input[type="text"], textarea { width:100%; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:10px; padding:10px 12px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12.5px; }
    textarea { min-height:280px; }
    .bots { display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:8px; margin-top:8px; }
    .bot { display:flex; justify-content:space-between; align-items:center; background:#090d16; border:1px solid var(--line); border-radius:9px; padding:8px 10px; font-size:12.5px; }
    .bot small { display:block; color:var(--mut); font-size:11px; }
    .bot select { background:#162033; color:var(--fg); border:1px solid var(--line); border-radius:6px; padding:4px 6px; font-size:12px; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:13.5px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--ok); color:#052e16; font-weight:700; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    .btn-acc { background:var(--acc); color:#082f49; font-weight:700; }
    .cta { background:linear-gradient(135deg,#0f2a22,#14213d); border:1px solid #38bdf855; }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--acc); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">100% BROWSER-LOCAL &middot; 11 AI CRAWLERS</span>
    <h1>AI Crawler robots.txt Policy Generator</h1>
    <p class="sub">Control which AI search engines and model-training bots can crawl your site in 2026. Pick a preset or tune each bot individually, then copy or download <code>robots.txt</code>.</p>

    <div class="card">
      <div class="row">
        <span style="font-size:13px;color:var(--mut);">Presets:</span>
        <button class="btn-acc" onclick="applyPreset('recommended')">Recommended 2026 (Allow Search, Block Training)</button>
        <button class="btn-pri" onclick="applyPreset('welcome')">Full AI Welcome</button>
        <button class="btn-sec" onclick="applyPreset('strict')">Strict Block All AI</button>
      </div>
      <div class="grid2" style="margin-bottom:12px;">
        <div>
          <label style="font-size:12.5px;color:var(--mut);display:block;margin-bottom:4px;">Sitemap URL (optional)</label>
          <input type="text" id="sitemapUrl" value="https://example.com/sitemap.xml" oninput="render()" />
        </div>
        <div>
          <label style="font-size:12.5px;color:var(--mut);display:block;margin-bottom:4px;">Default Disallow Paths (comma-separated)</label>
          <input type="text" id="disallowPaths" value="/admin/, /api/private/" oninput="render()" />
        </div>
      </div>
      <div class="bots" id="botGrid"></div>
    </div>

    <div class="card">
      <div class="row" style="justify-content:space-between;">
        <strong style="color:var(--ok);">Generated robots.txt</strong>
        <div class="row" style="margin-bottom:0;">
          <button class="btn-pri" onclick="copyOut()">Copy robots.txt</button>
          <button class="btn-sec" onclick="downloadOut()">Download File</button>
        </div>
      </div>
      <textarea id="outTxt" readonly></textarea>
      <div id="msg" style="font-size:12px;color:var(--ok);margin-top:6px;"></div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--acc);">Verify Your Live Site &amp; AI Search Readiness</h3>
      <div class="row" style="margin-bottom:0;">
        <a class="btn btn-sec" href="/robots-audit">robots.txt Live Auditor</a>
        <a class="btn btn-sec" href="/llms-gen">/llms.txt Generator</a>
        <a class="btn btn-sec" href="/site-audit">5-in-1 Site Audit</a>
        <a class="btn btn-sec" href="https://apify.com/deft_pumice/ai-search-llms-auditor" target="_blank" rel="noopener">Apify AI Search Auditor</a>
      </div>
    </div>
    <footer>Runs 100% locally in your browser &middot; Zero uploads &middot; <a href="/">F Labs Hub</a></footer>
  </div>
<script>
const BOTS = [
  { name: "OAI-SearchBot", role: "AI Search (ChatGPT)", type: "search" },
  { name: "ChatGPT-User", role: "User Browse (ChatGPT)", type: "search" },
  { name: "PerplexityBot", role: "AI Search (Perplexity)", type: "search" },
  { name: "Claude-SearchBot", role: "AI Search (Anthropic)", type: "search" },
  { name: "Googlebot", role: "Google Search Index", type: "search" },
  { name: "Bingbot", role: "Bing / Copilot Index", type: "search" },
  { name: "GPTBot", role: "Model Training (OpenAI)", type: "train" },
  { name: "ClaudeBot", role: "Model Training (Anthropic)", type: "train" },
  { name: "Google-Extended", role: "Gemini Training Control", type: "train" },
  { name: "CCBot", role: "Common Crawl Dataset", type: "train" },
  { name: "Bytespider", role: "ByteDance Training", type: "train" }
];
const state = {};
function init() {
  const grid = document.getElementById("botGrid");
  grid.innerHTML = BOTS.map((b, i) => `
    <div class="bot">
      <div><strong>${b.name}</strong><small>${b.role}</small></div>
      <select id="b_${i}" onchange="setBot('${b.name}', this.value)">
        <option value="allow">Allow</option>
        <option value="disallow">Block</option>
      </select>
    </div>`).join("");
  applyPreset("recommended");
}
function setBot(name, val) { state[name] = val; render(); }
function applyPreset(preset) {
  BOTS.forEach((b, i) => {
    let val = "allow";
    if (preset === "recommended") val = b.type === "train" ? "disallow" : "allow";
    if (preset === "strict") val = b.name === "Googlebot" || b.name === "Bingbot" ? "allow" : "disallow";
    state[b.name] = val;
    const el = document.getElementById("b_" + i);
    if (el) el.value = val;
  });
  render();
}
function render() {
  const disallow = document.getElementById("disallowPaths").value.split(",").map(s => s.trim()).filter(Boolean);
  const sitemap = document.getElementById("sitemapUrl").value.trim();
  const lines = ["# Generated by F Labs AI Crawler robots.txt Policy Generator (2026)", "User-agent: *", "Allow: /"];
  disallow.forEach(p => lines.push("Disallow: " + (p.startsWith("/") ? p : "/" + p)));
  lines.push("");
  BOTS.forEach(b => {
    lines.push("User-agent: " + b.name);
    if (state[b.name] === "disallow") {
      lines.push("Disallow: /");
    } else {
      lines.push("Allow: /");
      disallow.forEach(p => lines.push("Disallow: " + (p.startsWith("/") ? p : "/" + p)));
    }
    lines.push("");
  });
  if (sitemap) lines.push("Sitemap: " + sitemap);
  document.getElementById("outTxt").value = lines.join("\n").trim() + "\n";
}
function copyOut() {
  navigator.clipboard.writeText(document.getElementById("outTxt").value);
  document.getElementById("msg").textContent = "Copied robots.txt to clipboard.";
}
function downloadOut() {
  const blob = new Blob([document.getElementById("outTxt").value], { type: "text/plain" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "robots.txt";
  a.click();
  URL.revokeObjectURL(a.href);
  document.getElementById("msg").textContent = "Downloaded robots.txt.";
}
init();
</script>
</body>
</html>
"""
