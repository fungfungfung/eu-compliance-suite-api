"""Unit tests for AI Backtest Realism & Friction Stress-Tester."""
from __future__ import annotations

import unittest

from core.backtest_auditor import DEMO_DATASETS, audit_backtest_csv


class TestBacktestAuditor(unittest.TestCase):
    def test_ai_overfit_flags_lookahead(self) -> None:
        res = audit_backtest_csv(DEMO_DATASETS["ai_overfit"]["csv"])
        checks = {f["check"] for f in res["redFlags"]}
        self.assertTrue(any("Look-Ahead" in c for c in checks), checks)
        self.assertLess(res["realismScore"], 75)

    def test_churn_trap_collapses_under_friction(self) -> None:
        res = audit_backtest_csv(DEMO_DATASETS["churn_trap"]["csv"])
        matrix = {r["roundTripCostPct"]: r for r in res["frictionMatrix"]}
        self.assertGreater(matrix[0.0]["netReturnPct"], 0)
        self.assertFalse(matrix[0.50]["survivesFriction"])
        self.assertIn("ckhuakb", res["markdownReport"])

    def test_disciplined_swing_survives_friction(self) -> None:
        res = audit_backtest_csv(DEMO_DATASETS["disciplined_swing"]["csv"])
        matrix = {r["roundTripCostPct"]: r for r in res["frictionMatrix"]}
        self.assertTrue(matrix[0.25]["survivesFriction"])
        self.assertTrue(matrix[0.50]["survivesFriction"])
        self.assertGreaterEqual(res["realismScore"], 85)

    def test_equity_curve_and_page_assets(self) -> None:
        from core.backtest_audit_page import BACKTEST_AUDIT_HTML

        res = audit_backtest_csv(DEMO_DATASETS["churn_trap"]["csv"], initial_capital=6000.0)
        for row in res["frictionMatrix"]:
            curve = row.get("equityCurve", [])
            self.assertGreaterEqual(len(curve), 2)
            self.assertLessEqual(len(curve), 60)
            self.assertEqual(curve[0], 6000.0)
            self.assertEqual(curve[-1], row["finalEquity"])
        self.assertIn("curveChart", BACKTEST_AUDIT_HTML)
        self.assertIn("downloadShareCard", BACKTEST_AUDIT_HTML)


if __name__ == "__main__":
    unittest.main()
