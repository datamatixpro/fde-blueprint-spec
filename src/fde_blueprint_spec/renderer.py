"""Executive Client Architecture & Sign-Off Brief + Mermaid diagram renderer."""

from __future__ import annotations

from .schema import FDEBlueprint
from .validator import ValidationReport, validate_blueprint


def render_mermaid_diagram(bp: FDEBlueprint) -> str:
    """Render a clean Mermaid system architecture diagram for the blueprint."""
    lines = ["flowchart LR"]
    roles = ", ".join(bp.system_architecture.rbac_roles) if bp.system_architecture.rbac_roles else "Unrestricted"
    rbac_label = f"RBAC: {roles}" if bp.system_architecture.rbac_enabled else "RBAC: DISABLED"
    lines.append(f'    U["Client Users<br/>({rbac_label})"] --> ORCH["FDE Agent Orchestrator"]')

    if bp.system_architecture.models:
        primary = bp.system_architecture.models[0]
        fb = f"<br/>Fallback: {primary.fallback_model_id}" if primary.fallback_model_id else ""
        lines.append(f'    ORCH --> LLM["Model: {primary.provider}/{primary.model_id}{fb}"]')
    else:
        lines.append('    ORCH --> LLM["Model: UNCONFIGURED"]')

    ks = "ENABLED" if bp.governance.kill_switch_enabled else "MISSING"
    lines.append(f'    ORCH --> GOV["Governance & Kill-Switch ({ks})<br/>Spend Cap: ${bp.slos.max_monthly_spend_usd:,.0f}/mo"]')

    for idx, tool in enumerate(bp.system_architecture.tools, start=1):
        gate = " + Human Approval" if tool.name in bp.governance.human_approval_gates else ""
        lines.append(f'    GOV --> T{idx}["{tool.name}<br/>{tool.access_mode}{gate}"]')

    lines.append(f'    GOV --> AUD["Audit Trail ({bp.governance.audit_retention_days}d retention)"]')
    return "\n".join(lines)


def render_client_brief(bp: FDEBlueprint, report: ValidationReport | None = None) -> str:
    """Render a boardroom-ready Client Architecture & Sign-Off Brief in Markdown."""
    rep = report if report is not None else validate_blueprint(bp)
    verdict = "READY FOR PRODUCTION" if rep.ready_for_production else "BLOCKED — REMEDIATION REQUIRED"
    payback = (
        f"{rep.computed_roi['estimated_payback_days']:.0f} days"
        if rep.computed_roi["estimated_payback_days"] >= 0
        else "N/A"
    )

    lines = [
        f"# Client Architecture & Sign-Off Brief: {bp.title}",
        "",
        f"> **Deployment Readiness Score:** `{rep.score}/100 ({rep.grade})` — **{verdict}**  ",
        f"> **Engagement ID:** `{bp.engagement.engagement_id}` | **Client:** {bp.engagement.client_name} | **Spec:** FDEBlueprint v{bp.spec_version}",
        "",
        "---",
        "",
        "## 1. Engagement Overview",
        "",
        f"- **Executive Sponsor:** {bp.engagement.executive_sponsor or '_UNASSIGNED_'}",
        f"- **Forward-Deployed Lead:** {bp.engagement.fde_lead or '_UNASSIGNED_'}",
        f"- **Target Go-Live Window:** {bp.engagement.target_go_live_days} days",
        "",
        "### Sprint Milestones",
        "",
        "| Day | Deliverable | Owner | Exit Criteria |",
        "| --- | --- | --- | --- |",
    ]
    for m in bp.engagement.milestones:
        lines.append(f"| Day {m.day} | {m.deliverable} | {m.owner} | {m.exit_criteria} |")
    if not bp.engagement.milestones:
        lines.append("| — | _No milestones defined_ | — | — |")

    lines.extend(
        [
            "",
            "## 2. System Architecture",
            "",
            "```mermaid",
            render_mermaid_diagram(bp),
            "```",
            "",
            f"- **RBAC Enabled:** {'Yes (' + ', '.join(bp.system_architecture.rbac_roles) + ')' if bp.system_architecture.rbac_enabled else 'No'}",
            f"- **VPC Isolated:** {'Yes' if bp.system_architecture.vpc_isolated else 'No'}",
            f"- **Data Boundaries:** {'; '.join(bp.system_architecture.data_boundaries) if bp.system_architecture.data_boundaries else '_None declared_'}",
            "",
            "## 3. Governance, Safety & Rollback Controls",
            "",
            f"- **Kill-Switch:** {'Enabled' if bp.governance.kill_switch_enabled else 'MISSING'} (Owner: {bp.governance.kill_switch_owner or '_UNASSIGNED_'})",
            f"- **Rollback Plan:** {bp.governance.rollback_plan or '_MISSING_'} (Owner: {bp.governance.rollback_owner or '_UNASSIGNED_'})",
            f"- **PII Policy:** {bp.governance.pii_policy or '_MISSING_'}",
            f"- **Human Approval Gates:** {', '.join(bp.governance.human_approval_gates) if bp.governance.human_approval_gates else '_None_'}",
            f"- **Audit Retention:** {bp.governance.audit_retention_days} days",
            "",
            "## 4. Production SLOs & FinOps Guardrails",
            "",
            "| Metric | Production Target |",
            "| --- | --- |",
            f"| p95 Latency Ceiling | {bp.slos.p95_latency_ms:,.0f} ms |",
            f"| Deterministic Accuracy Floor | {bp.slos.accuracy_floor_pct:.1f}% |",
            f"| Hard Monthly Inference Spend Cap | ${bp.slos.max_monthly_spend_usd:,.2f} / month |",
            f"| Availability SLO | {bp.slos.availability_pct:.2f}% |",
            "",
            "## 5. Projected Business ROI & Payback",
            "",
            "| KPI | Value |",
            "| --- | --- |",
            f"| Baseline Manual Effort | {bp.roi_kpis.baseline_hours_per_month:,.0f} hrs/month |",
            f"| Target Effort Saved | {bp.roi_kpis.target_hours_saved_per_month:,.0f} hrs/month @ ${bp.roi_kpis.blended_hourly_rate_usd:,.2f}/hr |",
            f"| Projected Monthly Gross Savings | ${rep.computed_roi['monthly_gross_savings_usd']:,.2f} |",
            f"| Projected Monthly Net Savings (after AI spend) | ${rep.computed_roi['monthly_net_savings_usd']:,.2f} |",
            f"| Projected Annual Net Impact | ${rep.computed_roi['annual_net_savings_usd']:,.2f} |",
            f"| Estimated Payback Period | {payback} (target: {bp.roi_kpis.target_payback_days} days) |",
            "",
            "## 6. Readiness Audit Breakdown",
            "",
            "| Category | Score |",
            "| --- | --- |",
        ]
    )
    for cat, val in rep.category_scores.items():
        lines.append(f"| {cat} | {val} / 20 |")

    if rep.findings:
        lines.extend(["", "### Open Findings", ""])
        for f in rep.findings:
            lines.append(f"- **[{f.severity}] {f.rule_id}** ({f.category}): {f.message} _Remediation: {f.remediation}_")
    else:
        lines.extend(["", "Zero open linter findings. Blueprint cleared for production deployment."])

    lines.extend(
        [
            "",
            "---",
            "",
            "## 7. Executive Sign-Off",
            "",
            f"- [ ] **Client Sponsor:** {bp.engagement.executive_sponsor or '____________________'} — Date: ____________",
            f"- [ ] **FDE Lead:** {bp.engagement.fde_lead or '____________________'} — Date: ____________",
            "",
            "_Generated by [`fde-blueprint-spec`](https://github.com/datamatixpro/fde-blueprint-spec) — [Datamatix.pro](https://datamatix.pro)_",
            "",
        ]
    )
    return "\n".join(lines)
