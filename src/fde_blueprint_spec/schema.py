"""Typed dataclass schema for FDEBlueprint v1.0 (Python 3.10+ stdlib)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SprintMilestone:
    day: int
    deliverable: str
    owner: str
    exit_criteria: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SprintMilestone":
        return cls(
            day=int(data.get("day", 0)),
            deliverable=str(data.get("deliverable", "")),
            owner=str(data.get("owner", "")),
            exit_criteria=str(data.get("exit_criteria", "")),
        )


@dataclass(frozen=True)
class EngagementSpec:
    engagement_id: str
    client_name: str
    executive_sponsor: str
    fde_lead: str
    target_go_live_days: int = 14
    milestones: tuple[SprintMilestone, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EngagementSpec":
        return cls(
            engagement_id=str(data.get("engagement_id", "")),
            client_name=str(data.get("client_name", "")),
            executive_sponsor=str(data.get("executive_sponsor", "")),
            fde_lead=str(data.get("fde_lead", "")),
            target_go_live_days=int(data.get("target_go_live_days", 14)),
            milestones=tuple(SprintMilestone.from_dict(m) for m in data.get("milestones", [])),
        )


@dataclass(frozen=True)
class ModelConfig:
    provider: str
    model_id: str
    role: str = "primary"
    fallback_model_id: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelConfig":
        fb = data.get("fallback_model_id")
        return cls(
            provider=str(data.get("provider", "")),
            model_id=str(data.get("model_id", "")),
            role=str(data.get("role", "primary")),
            fallback_model_id=str(fb) if fb else None,
        )


@dataclass(frozen=True)
class ToolIntegration:
    name: str
    access_mode: str  # "READ_ONLY" | "GATED_WRITE"
    auth_method: str
    owner: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ToolIntegration":
        return cls(
            name=str(data.get("name", "")),
            access_mode=str(data.get("access_mode", "READ_ONLY")).upper(),
            auth_method=str(data.get("auth_method", "")),
            owner=str(data.get("owner", "")),
        )


@dataclass(frozen=True)
class SystemArchitectureSpec:
    models: tuple[ModelConfig, ...] = field(default_factory=tuple)
    tools: tuple[ToolIntegration, ...] = field(default_factory=tuple)
    data_boundaries: tuple[str, ...] = field(default_factory=tuple)
    rbac_enabled: bool = False
    rbac_roles: tuple[str, ...] = field(default_factory=tuple)
    vpc_isolated: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SystemArchitectureSpec":
        return cls(
            models=tuple(ModelConfig.from_dict(m) for m in data.get("models", [])),
            tools=tuple(ToolIntegration.from_dict(t) for t in data.get("tools", [])),
            data_boundaries=tuple(str(b) for b in data.get("data_boundaries", [])),
            rbac_enabled=bool(data.get("rbac_enabled", False)),
            rbac_roles=tuple(str(r) for r in data.get("rbac_roles", [])),
            vpc_isolated=bool(data.get("vpc_isolated", False)),
        )


@dataclass(frozen=True)
class GovernanceSpec:
    human_approval_gates: tuple[str, ...] = field(default_factory=tuple)
    pii_policy: str = ""
    kill_switch_enabled: bool = False
    kill_switch_owner: str = ""
    rollback_plan: str = ""
    rollback_owner: str = ""
    audit_retention_days: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GovernanceSpec":
        return cls(
            human_approval_gates=tuple(str(g) for g in data.get("human_approval_gates", [])),
            pii_policy=str(data.get("pii_policy", "")),
            kill_switch_enabled=bool(data.get("kill_switch_enabled", False)),
            kill_switch_owner=str(data.get("kill_switch_owner", "")),
            rollback_plan=str(data.get("rollback_plan", "")),
            rollback_owner=str(data.get("rollback_owner", "")),
            audit_retention_days=int(data.get("audit_retention_days", 0)),
        )


@dataclass(frozen=True)
class SLOSpec:
    p95_latency_ms: float = 0.0
    accuracy_floor_pct: float = 0.0
    max_monthly_spend_usd: float = 0.0
    availability_pct: float = 0.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SLOSpec":
        return cls(
            p95_latency_ms=float(data.get("p95_latency_ms", 0.0)),
            accuracy_floor_pct=float(data.get("accuracy_floor_pct", 0.0)),
            max_monthly_spend_usd=float(data.get("max_monthly_spend_usd", 0.0)),
            availability_pct=float(data.get("availability_pct", 0.0)),
        )


@dataclass(frozen=True)
class ROIKPISpec:
    baseline_hours_per_month: float = 0.0
    target_hours_saved_per_month: float = 0.0
    blended_hourly_rate_usd: float = 0.0
    implementation_cost_usd: float = 0.0
    target_payback_days: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ROIKPISpec":
        return cls(
            baseline_hours_per_month=float(data.get("baseline_hours_per_month", 0.0)),
            target_hours_saved_per_month=float(data.get("target_hours_saved_per_month", 0.0)),
            blended_hourly_rate_usd=float(data.get("blended_hourly_rate_usd", 0.0)),
            implementation_cost_usd=float(data.get("implementation_cost_usd", 0.0)),
            target_payback_days=int(data.get("target_payback_days", 0)),
        )


@dataclass(frozen=True)
class FDEBlueprint:
    """Declarative v1.0 specification for a Forward-Deployed AI Engineering engagement."""

    spec_version: str
    title: str
    engagement: EngagementSpec
    system_architecture: SystemArchitectureSpec
    governance: GovernanceSpec
    slos: SLOSpec
    roi_kpis: ROIKPISpec

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FDEBlueprint":
        return cls(
            spec_version=str(data.get("spec_version", "1.0")),
            title=str(data.get("title", "Untitled FDE Engagement")),
            engagement=EngagementSpec.from_dict(data.get("engagement", {})),
            system_architecture=SystemArchitectureSpec.from_dict(data.get("system_architecture", {})),
            governance=GovernanceSpec.from_dict(data.get("governance", {})),
            slos=SLOSpec.from_dict(data.get("slos", {})),
            roi_kpis=ROIKPISpec.from_dict(data.get("roi_kpis", {})),
        )

    @classmethod
    def from_file(cls, path: str | Path) -> "FDEBlueprint":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(payload)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")


def create_starter_blueprint(
    client_name: str = "Acme Corp",
    title: str = "Autonomous Enterprise Workflow Agent",
) -> FDEBlueprint:
    """Generate a production-ready FDEBlueprint v1.0 starter template."""
    return FDEBlueprint(
        spec_version="1.0",
        title=title,
        engagement=EngagementSpec(
            engagement_id="FDE-2026-001",
            client_name=client_name,
            executive_sponsor="VP of Operations",
            fde_lead="Forward-Deployed AI Lead (Datamatix.pro)",
            target_go_live_days=14,
            milestones=(
                SprintMilestone(
                    day=3,
                    deliverable="Data boundary audit & read-only MCP connectors wired in staging",
                    owner="FDE Lead + Client Security",
                    exit_criteria="100% read-only tool calls passing dry-run verification",
                ),
                SprintMilestone(
                    day=7,
                    deliverable="Shadow-mode agent deployment with deterministic eval suite",
                    owner="FDE Lead",
                    exit_criteria=">= 95% pass rate on golden dataset; p95 latency within SLO",
                ),
                SprintMilestone(
                    day=14,
                    deliverable="Production cutover with kill-switch drill & executive sign-off",
                    owner="Executive Sponsor + FDE Lead",
                    exit_criteria="Zero critical linter findings; rollback drill verified < 5 min",
                ),
            ),
        ),
        system_architecture=SystemArchitectureSpec(
            models=(
                ModelConfig(
                    provider="xai",
                    model_id="grok-3",
                    role="primary",
                    fallback_model_id="grok-3-mini",
                ),
            ),
            tools=(
                ToolIntegration(
                    name="erp_read_ledger",
                    access_mode="READ_ONLY",
                    auth_method="OAuth2 Client Credentials (scoped read)",
                    owner="Finance IT",
                ),
                ToolIntegration(
                    name="erp_approve_invoice",
                    access_mode="GATED_WRITE",
                    auth_method="mTLS + Human Approval Token",
                    owner="Controller",
                ),
            ),
            data_boundaries=(
                "Zero training on client data (ZDR contract)",
                "PII masked prior to LLM prompt assembly",
                "Region-pinned storage (US-East / India-West)",
            ),
            rbac_enabled=True,
            rbac_roles=("fde_operator", "finance_approver", "security_auditor"),
            vpc_isolated=True,
        ),
        governance=GovernanceSpec(
            human_approval_gates=("erp_approve_invoice",),
            pii_policy="Regex + NER redaction before inference; zero PII in logs",
            kill_switch_enabled=True,
            kill_switch_owner="Head of Platform Engineering",
            rollback_plan="Flip feature flag FDE_AGENT_ENABLED=0 and route queue back to human inbox within 2 minutes",
            rollback_owner="On-Call SRE Lead",
            audit_retention_days=365,
        ),
        slos=SLOSpec(
            p95_latency_ms=1800.0,
            accuracy_floor_pct=96.0,
            max_monthly_spend_usd=2500.0,
            availability_pct=99.9,
        ),
        roi_kpis=ROIKPISpec(
            baseline_hours_per_month=400.0,
            target_hours_saved_per_month=280.0,
            blended_hourly_rate_usd=65.0,
            implementation_cost_usd=25000.0,
            target_payback_days=60,
        ),
    )
