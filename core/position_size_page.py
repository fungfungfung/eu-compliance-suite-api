"""Pure client-side Whole-Share Position Sizer & ATR Stop Calculator (/position-size)."""
from __future__ import annotations

POSITION_SIZE_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Whole-Share Position Sizer &amp; ATR Stop Calculator | F Labs</title>
  <meta name="description" content="Calculate exact whole-share position size, ATR catastrophe stop loss, friction-adjusted dollar risk, and 2R/3R targets for small US equity accounts. Export a 1200x630 PNG risk plan card." />
  <style>
    :root { --bg:#0b0f19; --card:#121826; --line:#243047; --fg:#e5ecff; --mut:#94a3b8; --acc:#38bdf8; --ok:#34d399; --am:#f59e0b; --bad:#f87171; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--fg); line-height:1.5; }
    .wrap { max-width:980px; margin:0 auto; padding:28px 18px 60px; }
    .badge { display:inline-block; padding:4px 10px; border-radius:999px; background:#0f2942; color:var(--acc); font-size:12px; font-weight:700; letter-spacing:.04em; }
    h1 { margin:10px 0 8px; font-size:28px; }
    p.sub { margin:0 0 18px; color:var(--mut); }
    .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:16px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:12px; }
    label { display:block; font-size:12px; color:var(--mut); margin-bottom:4px; }
    input, select { width:100%; background:#090d16; color:var(--fg); border:1px solid var(--line); border-radius:9px; padding:9px 11px; font-size:14px; }
    .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-top:12px; }
    .stat { background:#090d16; border:1px solid var(--line); border-radius:10px; padding:12px; }
    .stat small { display:block; color:var(--mut); font-size:11.5px; }
    .stat b { display:block; font-size:22px; margin-top:3px; color:var(--ok); }
    .stat.warn b { color:var(--am); }
    .stat.bad b { color:var(--bad); }
    .stat.acc b { color:var(--acc); }
    .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-top:14px; }
    button, .btn { cursor:pointer; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:13.5px; text-decoration:none; display:inline-block; }
    .btn-pri { background:var(--ok); color:#052e16; font-weight:700; }
    .btn-acc { background:var(--acc); color:#082f49; font-weight:700; }
    .btn-sec { background:#1e293b; color:var(--fg); border:1px solid var(--line); }
    .cta { background:linear-gradient(135deg,#0f2a22,#14213d); border:1px solid #34d39955; }
    .note { font-size:12.5px; color:var(--mut); margin-top:10px; }
    footer { color:var(--mut); font-size:12px; text-align:center; margin-top:24px; }
    a { color:var(--acc); }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">100% BROWSER-LOCAL &middot; ZERO DATA UPLOAD &middot; SMALL-ACCOUNT RISK MATH</span>
    <h1>Whole-Share Position Sizer &amp; ATR Stop Calculator</h1>
    <p class="sub">Size US equity swing positions for small accounts (e.g. <b>$6,000</b>) with whole shares, volatility-based ATR catastrophe stops (<code>2× / 3× / 5× ATR14</code>), friction drag, and 2R/3R reward targets.</p>

    <div class="card">
      <div class="grid">
        <div><label>Ticker (optional)</label><input id="ticker" type="text" value="NVDA" oninput="calc()" /></div>
        <div><label>Account Equity ($)</label><input id="equity" type="number" min="100" step="100" value="6000" oninput="calc()" /></div>
        <div><label>Risk per Trade (%)</label><input id="riskPct" type="number" min="0.1" max="10" step="0.1" value="1.5" oninput="calc()" /></div>
        <div><label>Max Single-Position Weight (%)</label><input id="maxWt" type="number" min="5" max="100" step="1" value="33.3" oninput="calc()" /></div>
        <div><label>Entry Price ($)</label><input id="entry" type="number" min="0.01" step="0.01" value="140" oninput="calc()" /></div>
        <div><label>ATR(14) ($)</label><input id="atr" type="number" min="0.01" step="0.01" value="4.20" oninput="calc()" /></div>
        <div><label>ATR Stop Multiplier</label>
          <select id="mult" onchange="calc()">
            <option value="2">2× ATR (Tight)</option>
            <option value="3">3× ATR (Swing)</option>
            <option value="5" selected>5× ATR (Catastrophe Breaker)</option>
          </select>
        </div>
        <div><label>Round-Trip Fees &amp; Slippage ($)</label><input id="fees" type="number" min="0" step="0.5" value="8" oninput="calc()" /></div>
      </div>

      <div class="stats" id="outGrid">
        <div class="stat"><small>Whole Shares to Buy</small><b id="oShares">—</b></div>
        <div class="stat acc"><small>Position Cost (% Equity)</small><b id="oCost">—</b></div>
        <div class="stat bad"><small>Hard Stop Price</small><b id="oStop">—</b></div>
        <div class="stat warn"><small>Dollar Risk at Stop (incl. fees)</small><b id="oRisk">—</b></div>
        <div class="stat"><small>2R Target Price</small><b id="oT2">—</b></div>
        <div class="stat"><small>3R Target Price</small><b id="oT3">—</b></div>
      </div>
      <div class="note" id="oNote"></div>
      <div class="row">
        <button class="btn-acc" onclick="downloadPositionCard()">Download 1200×630 PNG Card</button>
        <button class="btn-sec" onclick="copyPlanMd()">Copy Trade Plan Markdown</button>
      </div>
    </div>

    <div class="card cta">
      <h3 style="margin:0 0 6px;color:var(--ok);">Stress-Test Your Entire Strategy Before Risking Real Capital</h3>
      <p style="margin:0 0 12px;color:#cbd5e1;font-size:13.5px;">Pair exact ATR sizing with our free Backtest BS Detector &amp; Small-Account Withdrawal Simulator — or unlock the offline Pro Workbench + 2 Zero-Repaint Pine Script v6 Indicators.</p>
      <div class="row" style="margin-top:0;">
        <a class="btn btn-pri" href="https://nelsonite756.gumroad.com/l/ckhuakb" target="_blank" rel="noopener">Get F Labs Quant Kit ($19)</a>
        <a class="btn btn-sec" href="/backtest-audit">AI Backtest BS Detector</a>
        <a class="btn btn-sec" href="/withdraw-sim">WithdrawSim Stress-Tester</a>
        <a class="btn btn-sec" href="https://github.com/fungfungfung/flabs-backtest-audit" target="_blank" rel="noopener">Open-Source CLI</a>
      </div>
    </div>
    <footer>Educational risk-math calculator only &middot; Not financial advice &middot; Zero uploads &middot; <a href="/">F Labs Hub</a></footer>
  </div>
<script>
let lastPlan = null;
function fmt(n) { return "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function calc() {
  const ticker = (document.getElementById("ticker").value || "STOCK").trim().toUpperCase();
  const eq = Math.max(100, Number(document.getElementById("equity").value) || 6000);
  const riskPct = Math.max(0.1, Number(document.getElementById("riskPct").value) || 1.5);
  const maxWt = Math.max(5, Math.min(100, Number(document.getElementById("maxWt").value) || 33.3));
  const entry = Math.max(0.01, Number(document.getElementById("entry").value) || 140);
  const atr = Math.max(0.01, Number(document.getElementById("atr").value) || 4.2);
  const mult = Number(document.getElementById("mult").value) || 5;
  const fees = Math.max(0, Number(document.getElementById("fees").value) || 0);

  const riskBudget = eq * (riskPct / 100);
  const stopDist = atr * mult;
  const stopPx = Math.max(0.01, entry - stopDist);
  const perShareRisk = Math.max(0.01, entry - stopPx);
  const sharesByRisk = Math.floor(Math.max(0, riskBudget - fees) / perShareRisk);
  const sharesByCap = Math.floor((eq * (maxWt / 100)) / entry);
  const shares = Math.max(0, Math.min(sharesByRisk, sharesByCap));
  const cost = shares * entry;
  const pctEq = (cost / eq) * 100;
  const totalRisk = shares > 0 ? shares * perShareRisk + fees : 0;
  const t2 = entry + 2 * perShareRisk;
  const t3 = entry + 3 * perShareRisk;
  const limiter = sharesByRisk < sharesByCap ? "risk-budget limit" : "max-weight cap";

  document.getElementById("oShares").textContent = shares + " sh";
  document.getElementById("oCost").textContent = fmt(cost) + " (" + pctEq.toFixed(1) + "%)";
  document.getElementById("oStop").textContent = fmt(stopPx);
  document.getElementById("oRisk").textContent = fmt(totalRisk) + " (" + ((totalRisk / eq) * 100).toFixed(2) + "%)";
  document.getElementById("oT2").textContent = fmt(t2);
  document.getElementById("oT3").textContent = fmt(t3);
  document.getElementById("oNote").textContent =
    `Sizing constrained by ${limiter} (by risk: ${sharesByRisk} sh, by ${maxWt}% cap: ${sharesByCap} sh). Stop distance = ${mult}×ATR14 (${fmt(stopDist)}/sh).`;
  lastPlan = { ticker, eq, riskPct, maxWt, entry, atr, mult, fees, shares, cost, pctEq, stopPx, totalRisk, t2, t3 };
}
function copyPlanMd() {
  if (!lastPlan) calc();
  const p = lastPlan;
  const md = [
    `## Trade Risk Plan — ${p.ticker}`,
    `- Account Equity: ${fmt(p.eq)} | Max Risk: ${p.riskPct}% | Max Weight: ${p.maxWt}%`,
    `- Entry: ${fmt(p.entry)} | ATR(14): ${fmt(p.atr)} | Stop: **${fmt(p.stopPx)}** (${p.mult}×ATR)`,
    `- **Whole Shares: ${p.shares}** (${fmt(p.cost)} / ${p.pctEq.toFixed(1)}% of equity)`,
    `- Dollar Risk incl. fees (${fmt(p.fees)}): **${fmt(p.totalRisk)}**`,
    `- Targets: 2R ${fmt(p.t2)} | 3R ${fmt(p.t3)}`,
    `- Sized via F Labs: https://eu-compliance-suite-api-w9d7.vercel.app/position-size`
  ].join("\n");
  if (navigator.clipboard) navigator.clipboard.writeText(md).then(() => alert("Trade Plan Markdown copied!"));
}
function downloadPositionCard() {
  if (!lastPlan) calc();
  const p = lastPlan;
  const cv = document.createElement("canvas");
  cv.width = 1200; cv.height = 630;
  const ctx = cv.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 1200, 630);
  g.addColorStop(0, "#0b0f19"); g.addColorStop(1, "#10233a");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 1200, 630);
  ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 6; ctx.strokeRect(18, 18, 1164, 594);
  ctx.fillStyle = "#38bdf8"; ctx.font = "bold 24px sans-serif";
  ctx.fillText("F LABS · WHOLE-SHARE POSITION & ATR RISK CARD", 58, 78);
  ctx.fillStyle = "#e5ecff"; ctx.font = "bold 54px sans-serif";
  ctx.fillText(`${p.ticker}  —  BUY ${p.shares} SHARES`, 58, 152);
  ctx.fillStyle = "#94a3b8"; ctx.font = "26px sans-serif";
  ctx.fillText(`Equity ${fmt(p.eq)} · Entry ${fmt(p.entry)} · ${p.mult}×ATR(14) Stop`, 58, 202);
  const boxes = [
    ["POSITION COST", fmt(p.cost), `${p.pctEq.toFixed(1)}% of equity`, "#38bdf8"],
    ["HARD STOP", fmt(p.stopPx), `${p.mult}×ATR (${fmt(p.atr)})`, "#f87171"],
    ["TOTAL RISK", fmt(p.totalRisk), `incl. ${fmt(p.fees)} fees`, "#f59e0b"],
    ["2R / 3R TARGET", fmt(p.t2), `3R: ${fmt(p.t3)}`, "#34d399"]
  ];
  boxes.forEach((b, i) => {
    const x = 58 + i * 275;
    ctx.fillStyle = "#121826"; ctx.fillRect(x, 260, 255, 220);
    ctx.strokeStyle = b[3]; ctx.lineWidth = 3; ctx.strokeRect(x, 260, 255, 220);
    ctx.fillStyle = "#94a3b8"; ctx.font = "bold 18px sans-serif"; ctx.fillText(b[0], x + 22, 305);
    ctx.fillStyle = b[3]; ctx.font = "bold 34px sans-serif"; ctx.fillText(b[1], x + 22, 375);
    ctx.fillStyle = "#cbd5e1"; ctx.font = "20px sans-serif"; ctx.fillText(b[2], x + 22, 425);
  });
  ctx.fillStyle = "#64748b"; ctx.font = "20px sans-serif";
  ctx.fillText("eu-compliance-suite-api-w9d7.vercel.app/position-size · Educational risk math, not financial advice.", 58, 565);
  const a = document.createElement("a");
  a.href = cv.toDataURL("image/png");
  a.download = `flabs-position-card-${p.ticker}.png`;
  a.click();
}
calc();
</script>
</body>
</html>
"""
