"""Pure client-side MCP Server Config Generator (/mcp-config) for Claude, Cursor, VS Code, Windsurf & Claude Code."""
from __future__ import annotations

MCP_CONFIG_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Free MCP Config Generator — Claude, Cursor, VS Code &amp; Windsurf | F Labs</title>
  <meta name="description" content="Generate ready-to-paste MCP server configs for Cursor, Claude Desktop, VS Code, Windsurf, and Claude Code CLI in 1 click. Includes F Labs free 11-tool Streamable HTTP MCP preset." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#38bdf8; --ok:#34d399; --am:#f59e0b; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:980px; margin:0 auto; padding:28px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#0c2b3b; color:var(--acc); font-size:12px; font-weight:700; letter-spacing:.04em; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 18px; color:var(--mut); }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:12px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin-bottom:12px; }
    label { font-size:13px; color:var(--mut); display:flex; flex-direction:column; gap:4px; }
    input, select { background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:8px; padding:9px 11px; font-size:14px; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:13.5px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--acc); color:#082f49; font-weight:700; }
    .btn-ok { background:var(--ok); color:#052e16; font-weight:700; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    .tab { background:#1e293b; color:#cbd5e1; border:1px solid var(--line); }
    .tab.active { background:var(--acc); color:#082f49; border-color:var(--acc); }
    pre { background:#070b14; border:1px solid var(--line); border-radius:10px; padding:14px; overflow-x:auto; font-size:13px; color:#bae6fd; margin:8px 0; }
    .hint { font-size:13px; color:var(--mut); }
    .cta { background:linear-gradient(135deg,#0f2a22,#14213d); border:1px solid #34d39955; }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--acc); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">F LABS DEV TOOLS &middot; 100% CLIENT-SIDE</span>
    <h1>MCP Server Config Generator</h1>
    <p class="sub">Generate clean, copy-paste JSON &amp; CLI configs for <b>Cursor</b>, <b>Claude Desktop</b>, <b>VS Code</b>, <b>Windsurf</b>, and <b>Claude Code</b>. Preloaded with F Labs' free 11-tool read-only Streamable HTTP MCP server (no API key required).</p>

    <div class="card">
      <div class="row">
        <span class="hint">Presets:</span>
        <button class="btn-ok" onclick="applyPreset('flabs')">F Labs 11-Tool MCP (Free)</button>
        <button class="btn-sec" onclick="applyPreset('remote')">Custom Remote HTTP MCP</button>
        <button class="btn-sec" onclick="applyPreset('stdio')">Custom Local Stdio MCP</button>
      </div>
      <div class="grid">
        <label>Server Name
          <input id="srvName" value="flabs-compliance-audit" oninput="render()" />
        </label>
        <label>Transport
          <select id="transport" onchange="toggleFields();render()">
            <option value="http" selected>Streamable HTTP (Remote URL)</option>
            <option value="stdio">Stdio (Local npx / uvx)</option>
          </select>
        </label>
        <label id="urlWrap">Remote MCP URL
          <input id="srvUrl" value="https://eu-compliance-suite-api-w9d7.vercel.app/mcp" oninput="render()" />
        </label>
        <label id="cmdWrap" style="display:none;">Command
          <input id="srvCmd" value="npx" oninput="render()" />
        </label>
        <label id="argsWrap" style="display:none;">Args (space-separated)
          <input id="srvArgs" value="-y @modelcontextprotocol/server-filesystem /path" oninput="render()" />
        </label>
      </div>
      <div class="row">
        <span class="hint">Client Target:</span>
        <button class="tab active" data-c="cursor" onclick="setClient('cursor',this)">Cursor</button>
        <button class="tab" data-c="claude" onclick="setClient('claude',this)">Claude Desktop</button>
        <button class="tab" data-c="vscode" onclick="setClient('vscode',this)">VS Code</button>
        <button class="tab" data-c="windsurf" onclick="setClient('windsurf',this)">Windsurf</button>
        <button class="tab" data-c="cli" onclick="setClient('cli',this)">Claude Code CLI</button>
      </div>
      <div id="fileHint" class="hint" style="margin-bottom:6px;"></div>
      <pre id="codeOut"></pre>
      <div class="row" style="margin-top:10px;margin-bottom:0;">
        <button class="btn-pri" onclick="copyText('codeOut','Config copied!')">Copy Config</button>
        <button class="btn-sec" onclick="downloadCfg()">Download File</button>
        <button class="btn-sec" onclick="copyCurl()">Copy Health Check (curl)</button>
      </div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--ok);">Verify Your Remote MCP Server Security &amp; Token Bloat</h3>
      <p style="margin:0 0 12px;color:#cbd5e1;font-size:14px;">Before adding any third-party MCP endpoint to your IDE, screen it for unauthenticated writes, SSRF, and oversized tool schemas.</p>
      <div class="row" style="margin-bottom:0;">
        <a class="btn btn-ok" href="/mcp-audit">Open /mcp-audit &rarr;</a>
        <a class="btn btn-sec" href="/token-lab">Token Cost Lab</a>
        <a class="btn btn-sec" href="/server.json">F Labs server.json</a>
        <a class="btn btn-sec" href="https://apify.com/deft_pumice/mcp-server-security-auditor" target="_blank" rel="noopener">Apify Bulk MCP Auditor</a>
      </div>
    </div>
    <footer>100% browser-local &middot; Zero data leaves your machine &middot; <a href="/">F Labs Hub</a></footer>
  </div>
<script>
let client = "cursor";
const FILE_MAP = {
  cursor: "~/.cursor/mcp.json (or project .cursor/mcp.json)",
  claude: "macOS: ~/Library/Application Support/Claude/claude_desktop_config.json",
  vscode: "Workspace .vscode/mcp.json",
  windsurf: "~/.codeium/windsurf/mcp_config.json",
  cli: "Run directly in terminal (Claude Code CLI)"
};
function toggleFields() {
  const isHttp = document.getElementById("transport").value === "http";
  document.getElementById("urlWrap").style.display = isHttp ? "flex" : "none";
  document.getElementById("cmdWrap").style.display = isHttp ? "none" : "flex";
  document.getElementById("argsWrap").style.display = isHttp ? "none" : "flex";
}
function applyPreset(p) {
  if (p === "flabs") {
    document.getElementById("srvName").value = "flabs-compliance-audit";
    document.getElementById("transport").value = "http";
    document.getElementById("srvUrl").value = "https://eu-compliance-suite-api-w9d7.vercel.app/mcp";
  } else if (p === "remote") {
    document.getElementById("srvName").value = "my-remote-mcp";
    document.getElementById("transport").value = "http";
    document.getElementById("srvUrl").value = "https://your-server.example.com/mcp";
  } else {
    document.getElementById("srvName").value = "local-filesystem";
    document.getElementById("transport").value = "stdio";
    document.getElementById("srvCmd").value = "npx";
    document.getElementById("srvArgs").value = "-y @modelcontextprotocol/server-filesystem /tmp";
  }
  toggleFields(); render();
}
function setClient(c, el) {
  client = c;
  document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
  el.classList.add("active");
  render();
}
function buildOutput() {
  const name = (document.getElementById("srvName").value || "mcp-server").trim();
  const isHttp = document.getElementById("transport").value === "http";
  const url = (document.getElementById("srvUrl").value || "").trim();
  const cmd = (document.getElementById("srvCmd").value || "npx").trim();
  const args = (document.getElementById("srvArgs").value || "").trim().split(/\s+/).filter(Boolean);
  if (client === "cli") {
    return isHttp
      ? `claude mcp add --transport http ${name} ${url}`
      : `claude mcp add ${name} -- ${cmd} ${args.join(" ")}`;
  }
  if (client === "vscode") {
    const entry = isHttp ? { type: "http", url } : { type: "stdio", command: cmd, args };
    return JSON.stringify({ servers: { [name]: entry } }, null, 2);
  }
  const entry = isHttp
    ? (client === "windsurf" ? { serverUrl: url } : { url })
    : { command: cmd, args };
  return JSON.stringify({ mcpServers: { [name]: entry } }, null, 2);
}
function render() {
  document.getElementById("fileHint").textContent = "Target: " + FILE_MAP[client];
  document.getElementById("codeOut").textContent = buildOutput();
}
function copyText(id, msg) {
  const txt = document.getElementById(id).textContent;
  if (navigator.clipboard) navigator.clipboard.writeText(txt).then(() => alert(msg));
}
function downloadCfg() {
  const txt = buildOutput();
  const fname = client === "cli" ? "add-mcp.sh" : (client === "claude" ? "claude_desktop_config.json" : "mcp.json");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([txt], { type: "text/plain" }));
  a.download = fname; a.click();
}
function copyCurl() {
  const url = (document.getElementById("srvUrl").value || "").trim();
  const cmd = `curl -sS -X POST "${url}" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'`;
  if (navigator.clipboard) navigator.clipboard.writeText(cmd).then(() => alert("curl command copied!"));
}
render();
</script>
</body>
</html>"""
