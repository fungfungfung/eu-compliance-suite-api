"""Dark-mode interactive HTML page for /backtest-audit (AI Backtest BS Detector)."""
from __future__ import annotations

import json
from core.backtest_auditor import DEMO_DATASETS, UPGRADE_URL

_DEMOS_JSON = json.dumps(DEMO_DATASETS)

BACKTEST_AUDIT_HTML = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>AI Backtest BS Detector — Realism & Friction Stress-Tester | F Labs Quant</title>
  <meta name="description" content="Paste trade returns CSV to detect look-ahead overfitting, slippage collapse, small-sample bias, and drawdown ruin risk in 3 seconds." />
  <style>
    :root {{ --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#f59e0b; --ok:#34d399; --bad:#f87171; --cy:#38bdf8; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }}
    .wrap {{ max-width:960px; margin:0 auto; padding:28px 18px 60px; }}
    .badge {{ display:inline-block; padding:4px 10px; border-radius:999px; background:#1e293b; color:var(--acc); font-size:12px; font-weight:700; letter-spacing:.04em; }}
    h1 {{ margin:10px 0 8px; font-size:28px; }}
    p.sub {{ margin:0 0 18px; color:var(--mut); }}
    .card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }}
    .row {{ display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:12px; }}
    button, .btn {{ cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:14px; text-decoration:none; display:inline-block; }}
    .btn-pri {{ background:var(--acc); color:#111827; }}
    .btn-sec {{ background:#1e293b; color:var(--fg); border:1px solid var(--line); }}
    .btn-cta {{ background:#10b981; color:#052e16; font-weight:700; }}
    textarea {{ width:100%; min-height:150px; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:10px; padding:12px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:13px; }}
    input[type=number] {{ width:130px; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:8px; padding:7px 10px; font-size:14px; }}
    label {{ font-size:13px; color:var(--mut); display:flex; flex-direction:column; gap:4px; }}
    table {{ width:100%; border-collapse:collapse; margin-top:10px; font-size:14px; }}
    th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); }}
    th {{ color:var(--mut); font-weight:600; }}
    .scorebox {{ display:flex; align-items:center; gap:18px; flex-wrap:wrap; }}
    .big {{ font-size:42px; font-weight:800; line-height:1; }}
    .flag {{ padding:10px 12px; border-radius:8px; background:#1b1520; border-left:4px solid var(--bad); margin-top:8px; font-size:14px; }}
    .flag.MEDIUM {{ border-left-color:var(--acc); background:#1d1a14; }}
    .okbox {{ color:var(--ok); font-weight:600; }}
    .badbox {{ color:var(--bad); font-weight:600; }}
    .cta {{ background:linear-gradient(135deg,#0f2a22,#14213d); border:1px solid #10b98155; }}
    footer {{ color:var(--mut); font-size:12px; text-align:center; margin-top:26px; }}
    a {{ color:var(--cy); }}
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">F LABS QUANT &middot; ZERO-UPLOAD PRIVACY</span>
    <h1>AI Backtest BS Detector</h1>
    <p class="sub">Did an AI script show you a smooth 85% win-rate equity curve? Paste the trade return percentages (<code>return_pct</code> CSV) to stress-test look-ahead bias, realistic slippage/fee collapse, outlier luck, and small-account drawdown in 3 seconds.</p>

    <div class="card">
      <div class="row">
        <span style="font-size:13px;color:var(--mut);">Load Demo:</span>
        <button class="btn-sec" onclick="loadDemo('ai_overfit')">AI Overfit (89% WR)</button>
        <button class="btn-sec" onclick="loadDemo('churn_trap')">Churn Trap (120 Trades)</button>
        <button class="btn-sec" onclick="loadDemo('disciplined_swing')">Disciplined Swing (48)</button>
      </div>
      <textarea id="csvInput" placeholder="return_pct&#10;3.2&#10;-1.8&#10;4.5&#10;..."></textarea>
      <div class="row" style="margin-top:12px;">
        <label>Initial Capital ($)
          <input id="initCap" type="number" value="6000" min="100" step="500" />
        </label>
        <label>Monthly Withdrawal ($ / 4 trades)
          <input id="withdraw" type="number" value="0" min="0" step="50" />
        </label>
        <button class="btn-pri" style="margin-top:18px;" onclick="runAudit()">Run Realism Audit</button>
      </div>
      <div id="err" style="color:var(--bad);font-size:13px;"></div>
    </div>

    <div id="result" style="display:none;">
      <div class="card">
        <div class="scorebox">
          <div id="scoreBig" class="big">--</div>
          <div>
            <div id="gradeText" style="font-size:18px;font-weight:700;"></div>
            <div id="verdictText" style="color:var(--mut);font-size:14px;"></div>
          </div>
          <button class="btn-sec" style="margin-left:auto;" onclick="copyMd()">Copy Markdown Report</button>
        </div>
        <div id="statsRow" style="margin-top:12px;font-size:13px;color:var(--mut);"></div>
      </div>

      <div class="card">
        <h3 style="margin:0 0 8px;">Friction Stress Matrix (Slippage + Fees per Round-Trip)</h3>
        <table>
          <thead><tr><th>Tier</th><th>Final Equity</th><th>Net Return</th><th>Max DD</th><th>Survives?</th></tr></thead>
          <tbody id="matrixBody"></tbody>
        </table>
      </div>

      <div class="card">
        <h3 style="margin:0 0 6px;">Red Flags Detected</h3>
        <div id="flagsBox"></div>
      </div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--ok);">Stop Guessing With Backtests — Run It Offline &amp; Zero-Repaint</h3>
      <p style="margin:0 0 12px;color:#cbd5e1;font-size:14px;">Get the complete <b>F Labs Quant Kit ($19 one-time)</b>: offline <b>WithdrawSim Pro</b> small-account survival workbench + <b>2 TradingView Pine Script v6 zero-repaint indicators</b> + <b>5-page P4.2 368-stock regime study PDF</b>.</p>
      <div class="row" style="margin-bottom:0;">
        <a class="btn btn-cta" href="{UPGRADE_URL}" target="_blank" rel="noopener">Get F Labs Quant Kit ($19) &rarr;</a>
        <a class="btn btn-sec" href="/withdraw-sim">Try /withdraw-sim</a>
        <a class="btn btn-sec" href="/polyquant">Try /polyquant</a>
      </div>
    </div>

    <footer>Educational quantitative stress-test only &middot; Not financial advice &middot; <a href="/">F Labs Hub</a> &middot; MCP Tool: <code>audit_backtest_realism</code></footer>
  </div>

<script>
const DEMOS = {_DEMOS_JSON};
let lastMd = "";

function loadDemo(key) {{
  document.getElementById("csvInput").value = DEMOS[key].csv;
  runAudit();
}}

async function runAudit() {{
  const err = document.getElementById("err");
  err.textContent = "";
  const csv_text = document.getElementById("csvInput").value;
  const initial_capital = parseFloat(document.getElementById("initCap").value) || 6000;
  const monthly_withdrawal = parseFloat(document.getElementById("withdraw").value) || 0;
  try {{
    const res = await fetch("/v1/free/backtest-audit", {{
      method: "POST",
      headers: {{"Content-Type": "application/json"}},
      body: JSON.stringify({{ csv_text, initial_capital, monthly_withdrawal }})
    }});
    const data = await res.json();
    if (!res.ok) {{ err.textContent = data.detail || "Audit error."; return; }}
    lastMd = data.markdownReport || "";
    const sc = data.realismScore;
    const sb = document.getElementById("scoreBig");
    sb.textContent = sc;
    sb.style.color = sc >= 75 ? "var(--ok)" : (sc >= 50 ? "var(--acc)" : "var(--bad)");
    document.getElementById("gradeText").textContent = "Grade " + data.grade + " / 100 Realism Score";
    document.getElementById("verdictText").textContent = data.verdict;
    document.getElementById("statsRow").textContent =
      `Trades: ${{data.tradeCount}}  |  Win Rate: ${{data.winRatePct}}%  |  Avg Trade: ${{data.avgReturnPct}}%  |  PF: ${{data.profitFactor}}  |  t-stat: ${{data.tStatApprox}}  |  Max Loss Streak: ${{data.maxConsecutiveLosses}}  |  Top-3 Concentration: ${{data.top3ProfitConcentrationPct}}%`;

    const mb = document.getElementById("matrixBody");
    mb.innerHTML = "";
    data.frictionMatrix.forEach(r => {{
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${{r.label}}</td><td>$${{r.finalEquity.toLocaleString()}}</td><td class="${{r.netReturnPct > 0 ? 'okbox':'badbox'}}">${{r.netReturnPct > 0 ? '+':''}}${{r.netReturnPct.toFixed(2)}}%</td><td>-${{r.maxDrawdownPct.toFixed(2)}}%</td><td class="${{r.survivesFriction ? 'okbox':'badbox'}}">${{r.survivesFriction ? 'SURVIVES':'FAILS'}}</td>`;
      mb.appendChild(tr);
    }});

    const fb = document.getElementById("flagsBox");
    fb.innerHTML = "";
    if (!data.redFlags.length) {{
      fb.innerHTML = '<div class="okbox">No major red flags triggered. Always verify out-of-sample before live trading.</div>';
    }} else {{
      data.redFlags.forEach(fl => {{
        const div = document.createElement("div");
        div.className = "flag " + fl.severity;
        div.innerHTML = `<b>[${{fl.severity}}] ${{fl.check}}</b><br>${{fl.detail}}`;
        fb.appendChild(div);
      }});
    }}
    document.getElementById("result").style.display = "block";
  }} catch (e) {{
    err.textContent = "Network error: " + e.message;
  }}
}}

function copyMd() {{
  if (lastMd && navigator.clipboard) {{
    navigator.clipboard.writeText(lastMd).then(() => alert("Markdown report copied!"));
  }}
}}

loadDemo("churn_trap");
</script>
</body>
</html>"""
