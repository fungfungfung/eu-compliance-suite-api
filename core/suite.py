"""Unified EU 2026 Digital Compliance Suite orchestrator (AI Act Art. 50 + EmpCo Anti-Greenwashing)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .ai_act.auditor import audit_html as audit_ai_act_html
from .ai_act.auditor import discover_policy_links, normalize_url
from .empco.auditor import audit_html as audit_empco_html
from .empco.auditor import discover_sustainability_links


def _score_to_grade(score: int) -> tuple[str, str]:
    if score >= 90:
        return "A", "low"
    if score >= 75:
        return "B", "low"
    if score >= 60:
        return "C", "medium"
    if score >= 40:
        return "D", "high"
    return "F", "critical"


def audit_full_suite_html(
    url: str,
    html: str,
    *,
    http_status: int = 200,
    policy_pages: list[dict[str, str]] | None = None,
    sustainability_pages: list[dict[str, str]] | None = None,
    compact_output: bool = True,
) -> dict[str, Any]:
    """Run BOTH EU AI Act Article 50 and EU EmpCo Anti-Greenwashing audits in a single pass."""
    ai_act_report = audit_ai_act_html(
        url,
        html,
        http_status=http_status,
        policy_pages=policy_pages,
        compact_output=compact_output,
    )
    empco_report = audit_empco_html(
        url,
        html,
        http_status=http_status,
        sustainability_pages=sustainability_pages,
        compact_output=compact_output,
    )

    ai_score = int(ai_act_report["compliance_score"])
    empco_score = int(empco_report["compliance_score"])
    overall_score = round((ai_score + empco_score) / 2)
    # Cap overall grade if either framework has a critical failure (< 50)
    if min(ai_score, empco_score) < 50:
        overall_score = min(overall_score, 59)

    overall_grade, overall_risk = _score_to_grade(overall_score)
    total_issues = int(ai_act_report["findings_count"]) + int(empco_report["findings_count"])

    critical_flags: list[str] = []
    if ai_act_report.get("privacy_policy_fallacy"):
        critical_flags.append("EU AI Act Art. 50(1): Privacy Policy Fallacy detected")
    if ai_act_report.get("ai_chatbots_detected") and not ai_act_report.get("upfront_chatbot_disclosure_found"):
        critical_flags.append("EU AI Act Art. 50(1): Undisclosed AI chatbot detected")
    if ai_act_report.get("emotion_biometric_tools_detected"):
        critical_flags.append("EU AI Act Art. 50(3): Emotion/biometric SDK detected")
    if empco_report.get("offset_neutrality_risk"):
        critical_flags.append("EU EmpCo UCPD 4c: Blacklisted offset-based carbon-neutral claim")
    if empco_report.get("generic_green_claims_found") and not empco_report.get("recognized_certifications_found"):
        critical_flags.append("EU EmpCo UCPD 4a: Unsubstantiated generic green claims")

    return {
        "url": url,
        "status": "ok",
        "http_status": http_status,
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "suite": "F Labs EU 2026 Digital Compliance Suite (AI Act Art. 50 + EmpCo/ECGT)",
        "overall_compliance_score": overall_score,
        "overall_grade": overall_grade,
        "overall_risk_level": overall_risk,
        "total_actionable_issues": total_issues,
        "critical_flags": critical_flags,
        "ai_act_article50": ai_act_report,
        "empco_anti_greenwashing": empco_report,
    }


__all__ = [
    "audit_ai_act_html",
    "audit_empco_html",
    "audit_full_suite_html",
    "discover_policy_links",
    "discover_sustainability_links",
    "normalize_url",
]
