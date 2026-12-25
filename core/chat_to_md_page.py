"""100% browser-local ChatGPT / Claude / Gemini to Obsidian Markdown converter (/chat-to-md)."""
from __future__ import annotations

CHAT_TO_MD_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>AI Chat to Obsidian Markdown Converter (100% Local) | F Labs</title>
  <meta name="description" content="Convert ChatGPT, Claude, or Gemini chat transcripts to clean Obsidian Markdown with YAML frontmatter and fixed LaTeX math delimiters. Zero uploads, zero tracking." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#a78bfa; --ok:#34d399; --cy:#38bdf8; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:1040px; margin:0 auto; padding:26px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#231b3d; color:var(--acc); font-size:12px; font-weight:700; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 16px; color:var(--mut); }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:14px; }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px; margin-bottom:14px; }
    textarea, input[type=text], select { width:100%; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:8px; padding:9px 11px; font-size:13px; }
    textarea { min-height:280px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:10px; }
    label.chk { display:flex; align-items:center; gap:6px; font-size:13px; color:#cbd5e1; cursor:pointer; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:8px 14px; font-weight:600; font-size:13px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--acc); color:#111827; }
    .btn-ok { background:var(--ok); color:#052e16; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--cy); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">ZERO UPLOAD &middot; 100% BROWSER LOCAL</span>
    <h1>AI Chat &rarr; Obsidian Markdown Converter</h1>
    <p class="sub">Paste any <b>ChatGPT</b>, <b>Claude</b>, or <b>Gemini</b> transcript. Adds clean Obsidian YAML frontmatter, normalizes LaTeX (<code>\\(...\\)</code> &rarr; <code>$...$</code>) without touching fenced code blocks, and exports <code>.md</code> instantly.</p>

    <div class="card">
      <div class="row">
        <input id="titleInput" type="text" value="AI Research Note" placeholder="Note title" style="flex:2;min-width:180px;" />
        <select id="srcInput" style="flex:1;min-width:120px;">
          <option value="ChatGPT">ChatGPT</option>
          <option value="Claude">Claude</option>
          <option value="Gemini">Gemini</option>
        </select>
        <input id="tagsInput" type="text" value="ai-chat,notes" placeholder="tags (comma-separated)" style="flex:1;min-width:140px;" />
      </div>
      <div class="row">
        <label class="chk"><input id="chkYaml" type="checkbox" checked onchange="convert()" /> Obsidian YAML Frontmatter</label>
        <label class="chk"><input id="chkLatex" type="checkbox" checked onchange="convert()" /> Normalize LaTeX Delimiters</label>
        <button class="btn-sec" onclick="loadSample()">Load Sample</button>
        <button class="btn-pri" onclick="convert()">Convert</button>
        <button class="btn-ok" onclick="copyOut()">Copy Markdown</button>
        <button class="btn-sec" onclick="downloadMd()">Download .md</button>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <div style="font-size:13px;color:var(--mut);margin-bottom:6px;">Raw Chat Input</div>
        <textarea id="rawIn" oninput="convert()" placeholder="Paste chat transcript here..."></textarea>
      </div>
      <div class="card">
        <div style="font-size:13px;color:var(--mut);margin-bottom:6px;">Clean Obsidian Markdown Output</div>
        <textarea id="mdOut" readonly></textarea>
      </div>
    </div>

    <div class="card" style="background:linear-gradient(135deg,#181430,#102229);border-color:#a78bfa44;">
      <div class="row" style="margin-bottom:0;">
        <div style="flex:1;min-width:240px;">
          <b style="color:var(--acc);">Want 1-Click Browser Export Directly Inside ChatGPT / Claude / Gemini?</b>
          <div style="font-size:13px;color:#cbd5e1;">Grab our open-source Manifest V3 extension (Chrome / Edge / Brave / Firefox, zero tracking).</div>
        </div>
        <a class="btn btn-pri" href="https://github.com/fungfungfung/flabs-ai-chat-to-obsidian" target="_blank" rel="noopener">Get Free Extension &rarr;</a>
        <a class="btn btn-sec" href="https://nelsonite756.gumroad.com/l/mcioxy" target="_blank" rel="noopener">LedgerMint Pro ($19)</a>
      </div>
    </div>

    <footer>Built by F Labs &middot; 100% client-side JavaScript &middot; <a href="/">F Labs Hub</a> &middot; <a href="/md-table">CSV &rarr; MD Table</a> &middot; <a href="/token-lab">Token Lab</a></footer>
  </div>

<script>
function normalizeLatexOutsideCode(text) {
  const parts = text.split(/(```[\\s\\S]*?```|`[^`\\n]+`)/g);
  return parts.map((p, i) => {
    if (i % 2 === 1) return p;
    return p
      .replace(/\\\\\\[([\\s\\S]*?)\\\\\\]/g, (_, m) => "\\n$$\\n" + m.trim() + "\\n$$\\n")
      .replace(/\\\\\\(([^\\n]*?)\\\\\\)/g, (_, m) => "$" + m.trim() + "$");
  }).join("");
}

function convert() {
  const title = (document.getElementById("titleInput").value || "AI Research Note").trim();
  const src = document.getElementById("srcInput").value;
  const tags = (document.getElementById("tagsInput").value || "ai-chat")
    .split(",").map(s => s.trim()).filter(Boolean);
  const useYaml = document.getElementById("chkYaml").checked;
  const useLatex = document.getElementById("chkLatex").checked;
  let body = document.getElementById("rawIn").value || "";
  if (useLatex) body = normalizeLatexOutsideCode(body);
  const date = new Date().toISOString().slice(0, 10);
  let out = "";
  if (useYaml) {
    out += "---\\n";
    out += `title: "${title.replace(/"/g, "'")}"\\n`;
    out += `source: ${src}\\n`;
    out += `date: ${date}\\n`;
    out += `tags: [${tags.join(", ")}]\\n`;
    out += "---\\n\\n";
  }
  out += `# ${title}\\n\\n` + body.trim() + "\\n";
  document.getElementById("mdOut").value = out;
}

function loadSample() {
  document.getElementById("rawIn").value =
    "User: How does compound growth work with 0.25% slippage?\\n\\n" +
    "Assistant: Expected return per trade is \\\\(E = pW - (1-p)L - c\\\\).\\n" +
    "With compounding across \\\\(N\\\\) trades:\\n\\\\[V_N = V_0 \\\\prod_{i=1}^N (1 + r_i - c)\\\\]\\n\\n" +
    "```python\\n# Inside code fences, \\\\(x\\\\) stays untouched\\ndef equity(rets, c=0.0025):\\n    v = 1.0\\n    for r in rets: v *= (1 + r - c)\\n    return v\\n```";
  convert();
}

function copyOut() {
  const val = document.getElementById("mdOut").value;
  if (val && navigator.clipboard) navigator.clipboard.writeText(val).then(() => alert("Copied Obsidian Markdown!"));
}

function downloadMd() {
  const title = (document.getElementById("titleInput").value || "ai-note").toLowerCase().replace(/[^a-z0-9]+/g, "-");
  const blob = new Blob([document.getElementById("mdOut").value], { type: "text/markdown;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = (title || "ai-note") + ".md";
  a.click();
}

loadSample();
</script>
</body>
</html>"""
