"""Pure-stdlib AI Backtest Realism & Friction Stress-Test Auditor ("BS Detector").

Zero external dependencies, zero financial advice, zero PII.
"""
from __future__ import annotations

import csv
import io
import math
from typing import Any

UPGRADE_URL = "https://nelsonite756.gumroad.com/l/ckhuakb"
FRICTION_LEVELS = (
    ("Zero Cost (0.00%)", 0.0),
    ("Base (0.10% RT)", 0.10),
    ("Realistic (0.25% RT)", 0.25),
    ("Heavy (0.50% RT)", 0.50),
)

DEMO_DATASETS: dict[str, dict[str, Any]] = {
    "ai_overfit": {
        "label": "AI Overfit Curve (Suspicious 89% WR)",
        "csv": "return_pct\n" + "\n".join(
            [
                "1.8", "2.1", "1.4", "3.2", "0.9", "2.4", "1.7", "2.8",
                "-0.4", "1.9", "2.2", "1.5", "3.6", "1.1", "2.0", "1.8",
                "-0.6", "2.5", "1.3", "2.9", "1.6", "2.1", "1.2", "2.7",
                "1.5", "2.0", "1.8", "2.3",
            ]
        ),
    },
    "churn_trap": {
        "label": "Over-Trading Churn Trap (120 Trades)",
        "csv": "return_pct\n" + "\n".join(
            (["0.75", "0.60", "-0.95", "0.85", "0.55", "-0.80", "0.70", "0.45", "-0.70", "0.65"] * 12)
        ),
    },
    "disciplined_swing": {
        "label": "Disciplined Swing (48 Realistic Trades)",
        "csv": "return_pct\n" + "\n".join(
            [
                "4.2", "-2.1", "6.8", "-1.9", "-2.4", "5.1", "3.4", "-1.5",
                "7.2", "-2.6", "2.8", "4.5", "-2.0", "-1.8", "6.1", "3.9",
                "-2.2", "5.6", "-1.7", "4.0", "-2.5", "3.2", "8.4", "-2.3",
                "2.9", "-1.6", "4.8", "-2.1", "5.3", "-1.9", "3.6", "-2.4",
                "6.4", "-1.8", "2.5", "4.7", "-2.0", "5.9", "-2.2", "3.1",
                "-1.5", "4.4", "-2.3", "6.0", "2.7", "-1.9", "3.8", "-1.7",
            ]
        ),
    },
}


def parse_returns_csv(csv_text: str) -> list[float]:
    """Parse percentage returns from CSV (return_pct, pct, return, pnl, or single numeric column)."""
    text = (csv_text or "").strip()
    if not text:
        raise ValueError("CSV text is empty.")

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("No rows found.")

    # Check if first line has alphabetic header
    first_has_alpha = any(ch.isalpha() for ch in lines[0].replace("%", "").replace("e", "").replace("E", ""))
    returns: list[float] = []

    if first_has_alpha and ("," in lines[0] or any(k in lines[0].lower() for k in ("return", "pct", "pnl", "profit"))):
        reader = csv.DictReader(io.StringIO("\n".join(lines)))
        fieldnames = reader.fieldnames or []
        col = None
        for cand in ("return_pct", "pct", "return", "ret", "pnl_pct", "pnl", "profit_pct", "profit"):
            for fn in fieldnames:
                if fn and fn.strip().lower() == cand:
                    col = fn
                    break
            if col:
                break
        if not col:
            col = fieldnames[-1] if fieldnames else None
        for row in reader:
            raw = (row.get(col) or "").strip().replace("%", "").replace(",", "")
            if not raw:
                continue
            try:
                returns.append(float(raw))
            except ValueError:
                continue
    else:
        for ln in lines:
            part = ln.split(",")[0].strip().replace("%", "")
            try:
                returns.append(float(part))
            except ValueError:
                continue

    if len(returns) < 5:
        raise ValueError(f"Need at least 5 numeric trades (found {len(returns)}).")
    return returns


def _downsample_curve(points: list[float], max_points: int = 60) -> list[float]:
    if len(points) <= max_points:
        return [round(p, 2) for p in points]
    step = (len(points) - 1) / (max_points - 1)
    sampled = [round(points[round(i * step)], 2) for i in range(max_points - 1)]
    sampled.append(round(points[-1], 2))
    return sampled


def _simulate_curve(returns_pct: list[float], initial_capital: float, cost_pct: float, monthly_withdrawal: float) -> dict[str, Any]:
    equity = float(initial_capital)
    peak = equity
    max_dd = 0.0
    ruined = False
    curve: list[float] = [round(equity, 2)]
    for idx, r in enumerate(returns_pct):
        net_r = (r - cost_pct) / 100.0
        equity *= max(0.0, 1.0 + net_r)
        if monthly_withdrawal > 0 and (idx + 1) % 4 == 0:
            equity = max(0.0, equity - monthly_withdrawal)
        curve.append(round(equity, 2))
        if equity > peak:
            peak = equity
        if peak > 0:
            dd = (peak - equity) / peak * 100.0
            if dd > max_dd:
                max_dd = dd
        if equity < initial_capital * 0.5:
            ruined = True
    net_ret = (equity - initial_capital) / initial_capital * 100.0 if initial_capital > 0 else 0.0
    return {
        "roundTripCostPct": cost_pct,
        "finalEquity": round(equity, 2),
        "netReturnPct": round(net_ret, 2),
        "maxDrawdownPct": round(max_dd, 2),
        "ruinBreach": ruined,
        "survivesFriction": equity > initial_capital and not ruined,
        "equityCurve": _downsample_curve(curve, max_points=60),
    }


def audit_backtest_csv(
    csv_text: str,
    initial_capital: float = 6000.0,
    monthly_withdrawal: float = 0.0,
) -> dict[str, Any]:
    """Run 5 realism & anti-overfitting checks on a trade return series."""
    returns = parse_returns_csv(csv_text)
    init_cap = max(100.0, float(initial_capital or 6000.0))
    withdrawal = max(0.0, float(monthly_withdrawal or 0.0))

    n = len(returns)
    wins = [r for r in returns if r > 0]
    losses = [r for r in returns if r <= 0]
    win_rate = len(wins) / n * 100.0
    avg_ret = sum(returns) / n
    var = sum((r - avg_ret) ** 2 for r in returns) / max(1, n - 1)
    std_ret = math.sqrt(var)
    t_stat = (avg_ret / (std_ret / math.sqrt(n))) if std_ret > 0 else 0.0
    gross_win = sum(wins)
    gross_loss = abs(sum(losses))
    profit_factor = round(gross_win / gross_loss, 2) if gross_loss > 0 else 99.9

    max_streak = 0
    cur_streak = 0
    for r in returns:
        if r <= 0:
            cur_streak += 1
            if cur_streak > max_streak:
                max_streak = cur_streak
        else:
            cur_streak = 0

    top3_sum = sum(sorted(wins, reverse=True)[:3])
    top3_conc = (top3_sum / gross_win * 100.0) if gross_win > 0 else 0.0

    friction_matrix = []
    for label, cost in FRICTION_LEVELS:
        row = _simulate_curve(returns, init_cap, cost, withdrawal)
        row["label"] = label
        friction_matrix.append(row)

    zero_row = friction_matrix[0]
    real_row = friction_matrix[2]  # 0.25% RT
    heavy_row = friction_matrix[3]  # 0.50% RT

    score = 100
    red_flags: list[dict[str, str]] = []

    # 1. Small sample / weak t-stat
    if n < 30:
        score -= 22
        red_flags.append({
            "severity": "HIGH",
            "check": "Small Sample Bias",
            "detail": f"Only {n} trades (recommend >= 30). High chance of random noise.",
        })
    elif t_stat < 1.65:
        score -= 15
        red_flags.append({
            "severity": "MEDIUM",
            "check": "Weak Statistical Edge",
            "detail": f"Approx t-stat is {t_stat:.2f} (< 1.65). Edge may not beat randomness.",
        })

    # 2. Look-ahead / overfitting signature
    if (win_rate > 78.0 and n < 80) or (max_streak <= 1 and n >= 15 and win_rate > 82.0):
        score -= 28
        red_flags.append({
            "severity": "CRITICAL",
            "check": "Look-Ahead / Overfit Signature",
            "detail": f"Win rate {win_rate:.1f}% with max losing streak {max_streak} on n={n} trades is suspiciously smooth. Verify no future bars leaked.",
        })

    # 3. Friction collapse
    if zero_row["netReturnPct"] > 0 and real_row["netReturnPct"] <= 0:
        score -= 32
        red_flags.append({
            "severity": "CRITICAL",
            "check": "Friction Collapse (Realistic 0.25% RT)",
            "detail": f"Gross return {zero_row['netReturnPct']:+.2f}% flips to {real_row['netReturnPct']:+.2f}% after realistic slippage + fees.",
        })
    elif zero_row["netReturnPct"] > 0 and heavy_row["netReturnPct"] <= 0:
        score -= 18
        red_flags.append({
            "severity": "HIGH",
            "check": "Heavy Friction Fragility (0.50% RT)",
            "detail": f"Profitable at 0% ({zero_row['netReturnPct']:+.2f}%) but drops to {heavy_row['netReturnPct']:+.2f}% under 0.50% stress.",
        })

    # 4. Lucky outlier dependency
    if top3_conc > 60.0:
        score -= 15
        red_flags.append({
            "severity": "MEDIUM",
            "check": "Lucky Outlier Dependency",
            "detail": f"Top 3 winning trades generate {top3_conc:.1f}% of gross profits (> 60%).",
        })

    # 5. Severe drawdown / small-account ruin warning
    if real_row["maxDrawdownPct"] > 35.0 or real_row["ruinBreach"]:
        score -= 18
        red_flags.append({
            "severity": "HIGH",
            "check": "Drawdown / Ruin Risk",
            "detail": f"Max drawdown reaches {real_row['maxDrawdownPct']:.1f}% under 0.25% RT cost" + (" (equity fell below 50% of start)." if real_row["ruinBreach"] else "."),
        })

    score = max(0, min(100, score))
    grade = "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 55 else "D" if score >= 40 else "F"
    verdict = (
        "Passes basic realism & friction stress checks (still verify live out-of-sample)."
        if score >= 75
        else "Needs caution — review flagged risks before risking real capital."
        if score >= 50
        else "HIGH BS RISK — curve likely collapses under real-world friction or overfitting."
    )

    md_lines = [
        "## F Labs Backtest Realism Audit",
        f"- **Realism Score**: **{score}/100 (Grade {grade})**",
        f"- **Verdict**: {verdict}",
        f"- **Stats**: `n={n}` | Win Rate `{win_rate:.1f}%` | PF `{profit_factor}` | t-stat `{t_stat:.2f}` | Max Loss Streak `{max_streak}`",
        "",
        "| Friction Tier | Final Equity | Net Return | Max DD | Survives? |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for r in friction_matrix:
        md_lines.append(
            f"| {r['label']} | ${r['finalEquity']:,.2f} | {r['netReturnPct']:+.2f}% | -{r['maxDrawdownPct']:.2f}% | {'YES' if r['survivesFriction'] else 'NO'} |"
        )
    if red_flags:
        md_lines.extend(["", "### Red Flags"])
        for fl in red_flags:
            md_lines.append(f"- **[{fl['severity']}] {fl['check']}**: {fl['detail']}")
    md_lines.extend(["", f"Upgrade to full WithdrawSim Pro + 2 Pine v6 Zero-Repaint Indicators ($19): {UPGRADE_URL}"])

    return {
        "realismScore": score,
        "grade": grade,
        "verdict": verdict,
        "tradeCount": n,
        "winRatePct": round(win_rate, 2),
        "avgReturnPct": round(avg_ret, 3),
        "profitFactor": profit_factor,
        "tStatApprox": round(t_stat, 2),
        "maxDrawdownPct": real_row["maxDrawdownPct"],
        "maxConsecutiveLosses": max_streak,
        "top3ProfitConcentrationPct": round(top3_conc, 2),
        "redFlags": red_flags,
        "frictionMatrix": friction_matrix,
        "markdownReport": "\n".join(md_lines),
        "upgradeUrl": UPGRADE_URL,
        "disclaimer": "Educational quantitative stress-test only. Not financial advice.",
    }
