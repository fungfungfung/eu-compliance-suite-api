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
          <div style="margin-left:auto;display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn-pri" onclick="downloadShareCard()">Download Share Card (PNG)</button>
            <button class="btn-sec" onclick="copyMd()">Copy Markdown Report</button>
          </div>
        </div>
        <div id="statsRow" style="margin-top:12px;font-size:13px;color:var(--mut);"></div>
      </div>

      <div class="card">
        <h3 style="margin:0 0 8px;">Friction Stress Matrix (Slippage + Fees per Round-Trip)</h3>
        <div id="curveChart" style="margin:6px 0 12px;background:#090d16;border:1px solid var(--line);border-radius:10px;padding:10px;"></div>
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
const TIER_COLORS = ["#34d399", "#38bdf8", "#f59e0b", "#f87171"];
let lastMd = "";
let lastAuditData = null;
let lastInitCap = 6000;

function loadDemo(key) {{
  document.getElementById("csvInput").value = DEMOS[key].csv;
  runAudit();
}}

function renderEquitySvg(matrix, initCap) {{
  const box = document.getElementById("curveChart");
  if (!matrix || !matrix.length || !matrix[0].equityCurve || !matrix[0].equityCurve.length) {{
    box.innerHTML = "";
    return;
  }}
  const W = 860, H = 220, PL = 56, PR = 112, PT = 16, PB = 26;
  const cw = W - PL - PR, ch = H - PT - PB;
  let allVals = [initCap];
  matrix.forEach(r => (r.equityCurve || []).forEach(v => allVals.push(v)));
  const minV = Math.min(...allVals);
  const maxV = Math.max(...allVals);
  const span = Math.max(1, maxV - minV);
  const padMin = Math.max(0, minV - span * 0.08);
  const padMax = maxV + span * 0.08;
  const denom = Math.max(1, padMax - padMin);
  const yOf = v => PT + ch - ((v - padMin) / denom) * ch;
  const xOf = (i, len) => PL + (len > 1 ? (i / (len - 1)) * cw : cw / 2);

  const baseY = yOf(initCap);
  let paths = `<line x1="${{PL}}" y1="${{baseY.toFixed(1)}}" x2="${{W - PR}}" y2="${{baseY.toFixed(1)}}" stroke="#475569" stroke-dasharray="5,5" stroke-width="1"/>`;
  paths += `<text x="${{PL - 8}}" y="${{(baseY + 4).toFixed(1)}}" fill="#94a3b8" font-size="11" text-anchor="end">$${{Math.round(initCap).toLocaleString()}}</text>`;
  paths += `<text x="${{PL - 8}}" y="${{PT + 8}}" fill="#64748b" font-size="10" text-anchor="end">$${{Math.round(padMax).toLocaleString()}}</text>`;
  paths += `<text x="${{PL - 8}}" y="${{PT + ch}}" fill="#64748b" font-size="10" text-anchor="end">$${{Math.round(padMin).toLocaleString()}}</text>`;

  let legend = "";
  matrix.forEach((r, idx) => {{
    const col = TIER_COLORS[idx % TIER_COLORS.length];
    const pts = (r.equityCurve || []).map((v, i, arr) => `${{xOf(i, arr.length).toFixed(1)}},${{yOf(v).toFixed(1)}}`).join(" ");
    const endV = r.equityCurve[r.equityCurve.length - 1];
    const endY = Math.max(PT + 10, Math.min(PT + ch, yOf(endV) + (idx - 1.5) * 3));
    paths += `<polyline fill="none" stroke="${{col}}" stroke-width="2.4" stroke-linejoin="round" points="${{pts}}"/>`;
    paths += `<circle cx="${{xOf(r.equityCurve.length - 1, r.equityCurve.length).toFixed(1)}}" cy="${{yOf(endV).toFixed(1)}}" r="3" fill="${{col}}"/>`;
    paths += `<text x="${{W - PR + 8}}" y="${{(endY + 4).toFixed(1)}}" fill="${{col}}" font-size="11" font-weight="600">$${{Math.round(endV).toLocaleString()}}</text>`;
    legend += `<span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;color:#cbd5e1;margin-right:14px;"><i style="display:inline-block;width:12px;height:3px;background:${{col}};border-radius:2px;"></i>${{r.label}}</span>`;
  }});

  box.innerHTML = `<div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px;">${{legend}}</div>` +
    `<svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%;height:auto;display:block;" role="img" aria-label="4-tier slippage equity curves">${{paths}}` +
    `<text x="${{PL}}" y="${{H - 6}}" fill="#64748b" font-size="10">Start</text>` +
    `<text x="${{W - PR}}" y="${{H - 6}}" fill="#64748b" font-size="10" text-anchor="end">End of Sample</text></svg>`;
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
    lastAuditData = data;
    lastInitCap = initial_capital;
    const sc = data.realismScore;
    const sb = document.getElementById("scoreBig");
    sb.textContent = sc;
    sb.style.color = sc >= 75 ? "var(--ok)" : (sc >= 50 ? "var(--acc)" : "var(--bad)");
    document.getElementById("gradeText").textContent = "Grade " + data.grade + " / 100 Realism Score";
    document.getElementById("verdictText").textContent = data.verdict;
    document.getElementById("statsRow").textContent =
      `Trades: ${{data.tradeCount}}  |  Win Rate: ${{data.winRatePct}}%  |  Avg Trade: ${{data.avgReturnPct}}%  |  PF: ${{data.profitFactor}}  |  t-stat: ${{data.tStatApprox}}  |  Max Loss Streak: ${{data.maxConsecutiveLosses}}  |  Top-3 Concentration: ${{data.top3ProfitConcentrationPct}}%`;

    renderEquitySvg(data.frictionMatrix, initial_capital);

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

function downloadShareCard() {{
  if (!lastAuditData) return;
  const d = lastAuditData;
  const cv = document.createElement("canvas");
  cv.width = 1200;
  cv.height = 630;
  const ctx = cv.getContext("2d");

  ctx.fillStyle = "#0b0f19";
  ctx.fillRect(0, 0, 1200, 630);
  const grad = ctx.createLinearGradient(0, 0, 1200, 630);
  grad.addColorStop(0, "rgba(245,158,11,0.12)");
  grad.addColorStop(1, "rgba(56,189,248,0.10)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1200, 630);

  ctx.strokeStyle = "#243047";
  ctx.lineWidth = 2;
  ctx.strokeRect(28, 28, 1144, 574);

  ctx.fillStyle = "#f59e0b";
  ctx.font = "700 20px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText("F LABS QUANT  \u00B7  AI BACKTEST BS DETECTOR", 64, 84);

  const sc = d.realismScore;
  const scCol = sc >= 75 ? "#34d399" : (sc >= 50 ? "#f59e0b" : "#f87171");
  ctx.fillStyle = scCol;
  ctx.font = "800 120px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText(String(sc), 64, 218);

  ctx.fillStyle = "#e5ecff";
  ctx.font = "700 34px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText("Grade " + d.grade + " / 100 Realism Score", 280, 162);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "500 22px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  const vText = (d.verdict || "").slice(0, 66);
  ctx.fillText(vText, 280, 206);

  ctx.fillStyle = "#121826";
  ctx.fillRect(64, 256, 1072, 218);
  ctx.strokeStyle = "#243047";
  ctx.strokeRect(64, 256, 1072, 218);

  const matrix = d.frictionMatrix || [];
  let vals = [lastInitCap];
  matrix.forEach(r => (r.equityCurve || []).forEach(v => vals.push(v)));
  const minV = Math.min(...vals), maxV = Math.max(...vals);
  const padMin = Math.max(0, minV - Math.max(1, maxV - minV) * 0.1);
  const denom = Math.max(1, (maxV + Math.max(1, maxV - minV) * 0.1) - padMin);
  const cx0 = 96, cy0 = 282, cw = 820, ch = 166;
  const xOf = (i, n) => cx0 + (n > 1 ? (i / (n - 1)) * cw : cw / 2);
  const yOf = v => cy0 + ch - ((v - padMin) / denom) * ch;

  ctx.setLineDash([6, 6]);
  ctx.strokeStyle = "#475569";
  ctx.beginPath();
  ctx.moveTo(cx0, yOf(lastInitCap));
  ctx.lineTo(cx0 + cw, yOf(lastInitCap));
  ctx.stroke();
  ctx.setLineDash([]);

  matrix.forEach((r, idx) => {{
    const col = TIER_COLORS[idx % TIER_COLORS.length];
    const arr = r.equityCurve || [];
    if (!arr.length) return;
    ctx.strokeStyle = col;
    ctx.lineWidth = 4;
    ctx.beginPath();
    arr.forEach((v, i) => {{
      if (i === 0) ctx.moveTo(xOf(i, arr.length), yOf(v));
      else ctx.lineTo(xOf(i, arr.length), yOf(v));
    }});
    ctx.stroke();
    ctx.fillStyle = col;
    ctx.font = "700 18px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
    ctx.fillText(r.roundTripCostPct.toFixed(2) + "%: $" + Math.round(r.finalEquity).toLocaleString(), 940, 314 + idx * 38);
  }});

  ctx.fillStyle = "#cbd5e1";
  ctx.font = "600 22px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillText(
    "Trades: " + d.tradeCount + "   |   Win Rate: " + d.winRatePct + "%   |   PF: " + d.profitFactor + "   |   Max DD (0.25%): -" + d.maxDrawdownPct + "%   |   Red Flags: " + (d.redFlags ? d.redFlags.length : 0),
    64, 520
  );

  ctx.fillStyle = "#38bdf8";
  ctx.font = "600 20px ui-monospace, SFMono-Regular, Menlo, monospace";
  ctx.fillText("eu-compliance-suite-api-w9d7.vercel.app/backtest-audit", 64, 568);
  ctx.fillStyle = "#64748b";
  ctx.font = "500 18px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.textAlign = "right";
  ctx.fillText("Free Zero-Upload Stress-Test", 1136, 568);

  const a = document.createElement("a");
  a.href = cv.toDataURL("image/png");
  a.download = "flabs-backtest-audit-scorecard.png";
  a.click();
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
