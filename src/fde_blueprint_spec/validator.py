"""Strict production-readiness linter & 0-100 Deployment Readiness Scorer for FDEBlueprint."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .schema import FDEBlueprint


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str  # "CRITICAL" | "WARNING" | "INFO"
    category: str
    message: str
    remediation: str
    penalty: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "category": self.category,
            "message": self.message,
            "remediation": self.remediation,
            "penalty": self.penalty,
        }


@dataclass(frozen=True)
class ValidationReport:
    blueprint_title: str
    spec_version: str
    score: int
    grade: str
    ready_for_production: bool
    findings: list[Finding]
    category_scores: dict[str, int]
    computed_roi: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "blueprint_title": self.blueprint_title,
            "spec_version": self.spec_version,
            "score": self.score,
            "grade": self.grade,
            "ready_for_production": self.ready_for_production,
            "category_scores": self.category_scores,
            "computed_roi": self.computed_roi,
            "findings": [f.to_dict() for f in self.findings],
        }


def _compute_grade(score: int) -> str:
    if score >= 95:
        return "A+"
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 55:
        return "D"
    return "F"


def validate_blueprint(bp: FDEBlueprint) -> ValidationReport:
    """Validate an FDEBlueprint and compute its 0-100 Deployment Readiness Score."""
    findings: list[Finding] = []
    category_scores = {
        "engagement": 20,
        "architecture": 20,
        "governance": 20,
        "slos": 20,
        "roi_kpis": 20,
    }

    def flag(
        rule_id: str,
        severity: str,
        category: str,
        message: str,
        remediation: str,
        penalty: int,
    ) -> None:
        findings.append(
            Finding(
                rule_id=rule_id,
                severity=severity,
                category=category,
                message=message,
                remediation=remediation,
                penalty=penalty,
            )
        )
        category_scores[category] = max(0, category_scores[category] - penalty)

    # 1. Engagement (20 pts)
    eng = bp.engagement
    if not eng.client_name.strip():
        flag("ENG-001", "CRITICAL", "engagement", "Client name is missing.", "Set engagement.client_name.", 6)
    if not eng.executive_sponsor.strip():
        flag(
            "ENG-002",
            "CRITICAL",
            "engagement",
            "Executive sponsor is unassigned.",
            "Name the client executive sponsor accountable for sign-off.",
            7,
        )
    if not eng.fde_lead.strip():
        flag("ENG-003", "WARNING", "engagement", "FDE lead is unassigned.", "Assign engagement.fde_lead.", 3)
    if len(eng.milestones) < 2:
        flag(
            "ENG-004",
            "WARNING",
            "engagement",
            f"Only {len(eng.milestones)} sprint milestone(s) defined.",
            "Define at least 2 concrete sprint milestones with exit criteria (e.g. Day 3, Day 7, Day 14).",
            4,
        )
    elif any(not m.exit_criteria.strip() or not m.owner.strip() for m in eng.milestones):
        flag(
            "ENG-005",
            "WARNING",
            "engagement",
            "One or more sprint milestones lack an owner or measurable exit criteria.",
            "Populate owner and exit_criteria on every milestone.",
            3,
        )

    # 2. System Architecture (20 pts)
    arch = bp.system_architecture
    if not arch.models:
        flag(
            "ARCH-001",
            "CRITICAL",
            "architecture",
            "No inference model configured.",
            "Declare at least one primary ModelConfig in system_architecture.models.",
            8,
        )
    elif not any(m.fallback_model_id for m in arch.models):
        flag(
            "ARCH-002",
            "WARNING",
            "architecture",
            "No fallback model configured for provider outages or rate limits.",
            "Set fallback_model_id on the primary model configuration.",
            3,
        )
    if not arch.rbac_enabled or not arch.rbac_roles:
        flag(
            "ARCH-003",
            "CRITICAL",
            "architecture",
            "Role-Based Access Control (RBAC) is disabled or has no roles defined.",
            "Enable system_architecture.rbac_enabled=true and list least-privilege rbac_roles.",
            7,
        )
    if not arch.data_boundaries:
        flag(
            "ARCH-004",
            "WARNING",
            "architecture",
            "No data boundaries or residency controls declared.",
            "Specify data_boundaries (e.g. zero data retention, region pinning, PII redaction).",
            4,
        )
    if not arch.tools:
        flag(
            "ARCH-005",
            "INFO",
            "architecture",
            "No external tool integrations declared.",
            "List all READ_ONLY and GATED_WRITE tools in system_architecture.tools.",
            2,
        )

    # 3. Governance (20 pts)
    gov = bp.governance
    if not gov.kill_switch_enabled or not gov.kill_switch_owner.strip():
        flag(
            "GOV-001",
            "CRITICAL",
            "governance",
            "Production kill-switch is missing or has no named owner.",
            "Set governance.kill_switch_enabled=true and assign governance.kill_switch_owner.",
            8,
        )
    if not gov.rollback_plan.strip() or not gov.rollback_owner.strip():
        flag(
            "GOV-002",
            "CRITICAL",
            "governance",
            "Rollback plan is missing or unowned.",
            "Document governance.rollback_plan and assign governance.rollback_owner.",
            6,
        )
    if not gov.pii_policy.strip():
        flag(
            "GOV-003",
            "CRITICAL",
            "governance",
            "No PII handling or redaction policy declared.",
            "Specify governance.pii_policy before connecting enterprise data.",
            4,
        )
    write_tools = [t.name for t in arch.tools if t.access_mode == "GATED_WRITE"]
    ungated_writes = [t for t in write_tools if t not in gov.human_approval_gates]
    if ungated_writes:
        flag(
            "GOV-004",
            "CRITICAL",
            "governance",
            f"Mutating tool(s) lack human approval gates: {', '.join(ungated_writes)}.",
            "Add every GATED_WRITE tool to governance.human_approval_gates.",
            5,
        )
    if gov.audit_retention_days < 90:
        flag(
            "GOV-005",
            "WARNING",
            "governance",
            f"Audit log retention ({gov.audit_retention_days} days) is below the 90-day enterprise floor.",
            "Set governance.audit_retention_days >= 90 (365 recommended).",
            2,
        )

    # 4. SLOs (20 pts)
    slos = bp.slos
    if slos.max_monthly_spend_usd <= 0:
        flag(
            "SLO-001",
            "CRITICAL",
            "slos",
            "Monthly token/inference spend budget is unbounded (<= 0).",
            "Set slos.max_monthly_spend_usd to a hard monthly cap.",
            8,
        )
    if slos.p95_latency_ms <= 0:
        flag(
            "SLO-002",
            "WARNING",
            "slos",
            "p95 latency SLO is unset.",
            "Define slos.p95_latency_ms (e.g. 2000ms).",
            4,
        )
    if slos.accuracy_floor_pct < 90.0:
        flag(
            "SLO-003",
            "WARNING",
            "slos",
            f"Accuracy floor ({slos.accuracy_floor_pct:.1f}%) is below 90% production standard.",
            "Set slos.accuracy_floor_pct >= 90.0 and enforce via CI/CD evals.",
            4,
        )
    if slos.availability_pct < 99.0:
        flag(
            "SLO-004",
            "WARNING",
            "slos",
            f"Availability SLO ({slos.availability_pct:.2f}%) is below 99.0%.",
            "Set slos.availability_pct >= 99.0 (99.9 recommended).",
            4,
        )

    # 5. ROI & Business KPIs (20 pts)
    roi = bp.roi_kpis
    monthly_gross_savings = max(0.0, roi.target_hours_saved_per_month * roi.blended_hourly_rate_usd)
    monthly_net_savings = monthly_gross_savings - max(0.0, slos.max_monthly_spend_usd)
    annual_net_savings = monthly_net_savings * 12.0
    estimated_payback_days = (
        (roi.implementation_cost_usd / (monthly_net_savings / 30.0))
        if monthly_net_savings > 0 and roi.implementation_cost_usd > 0
        else float("inf")
    )

    if roi.baseline_hours_per_month <= 0 or roi.target_hours_saved_per_month <= 0:
        flag(
            "ROI-001",
            "WARNING",
            "roi_kpis",
            "Baseline labor hours or target hours saved are not quantified.",
            "Populate roi_kpis.baseline_hours_per_month and target_hours_saved_per_month.",
            8,
        )
    elif roi.target_hours_saved_per_month > roi.baseline_hours_per_month:
        flag(
            "ROI-002",
            "CRITICAL",
            "roi_kpis",
            "Target hours saved exceeds baseline hours per month.",
            "Ensure target_hours_saved_per_month <= baseline_hours_per_month.",
            8,
        )
    if roi.blended_hourly_rate_usd <= 0:
        flag(
            "ROI-003",
            "WARNING",
            "roi_kpis",
            "Blended hourly labor rate is unset.",
            "Set roi_kpis.blended_hourly_rate_usd to compute verifiable ROI.",
            6,
        )
    if monthly_net_savings <= 0 and roi.baseline_hours_per_month > 0 and roi.blended_hourly_rate_usd > 0:
        flag(
            "ROI-004",
            "WARNING",
            "roi_kpis",
            f"Projected monthly net savings (${monthly_net_savings:,.2f}) is non-positive after inference spend.",
            "Reduce slos.max_monthly_spend_usd or expand workflow automation scope.",
            6,
        )
    elif roi.target_payback_days > 0 and estimated_payback_days > roi.target_payback_days:
        flag(
            "ROI-005",
            "INFO",
            "roi_kpis",
            f"Estimated payback ({estimated_payback_days:.0f} days) exceeds target ({roi.target_payback_days} days).",
            "Revisit implementation scope or target_payback_days with sponsor.",
            2,
        )

    total_score = sum(category_scores.values())
    has_critical = any(f.severity == "CRITICAL" for f in findings)
    ready = (not has_critical) and total_score >= 80

    computed_roi = {
        "monthly_gross_savings_usd": round(monthly_gross_savings, 2),
        "monthly_net_savings_usd": round(monthly_net_savings, 2),
        "annual_net_savings_usd": round(annual_net_savings, 2),
        "estimated_payback_days": round(estimated_payback_days, 1) if estimated_payback_days != float("inf") else -1.0,
    }

    return ValidationReport(
        blueprint_title=bp.title,
        spec_version=bp.spec_version,
        score=total_score,
        grade=_compute_grade(total_score),
        ready_for_production=ready,
        findings=findings,
        category_scores=category_scores,
        computed_roi=computed_roi,
    )
