"""fde-blueprint-spec: Open Standard Spec, Validator & Readiness Scorer for FDE Engagements."""

from .renderer import render_client_brief, render_mermaid_diagram
from .schema import (
    EngagementSpec,
    FDEBlueprint,
    GovernanceSpec,
    ModelConfig,
    ROIKPISpec,
    SLOSpec,
    SprintMilestone,
    SystemArchitectureSpec,
    ToolIntegration,
    create_starter_blueprint,
)
from .validator import Finding, ValidationReport, validate_blueprint

__all__ = [
    "EngagementSpec",
    "FDEBlueprint",
    "Finding",
    "GovernanceSpec",
    "ModelConfig",
    "ROIKPISpec",
    "SLOSpec",
    "SprintMilestone",
    "SystemArchitectureSpec",
    "ToolIntegration",
    "ValidationReport",
    "create_starter_blueprint",
    "render_client_brief",
    "render_mermaid_diagram",
    "validate_blueprint",
]

__version__ = "0.1.0"
