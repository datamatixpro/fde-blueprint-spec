"""Comprehensive test suite for fde-blueprint-spec."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from fde_blueprint_spec import (
    FDEBlueprint,
    create_starter_blueprint,
    render_client_brief,
    render_mermaid_diagram,
    validate_blueprint,
)

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"
ENTERPRISE_PATH = EXAMPLES_DIR / "enterprise_invoice_fde.json"
INCOMPLETE_PATH = EXAMPLES_DIR / "incomplete_pilot_fde.json"


def test_enterprise_blueprint_scores_100_and_is_production_ready() -> None:
    bp = FDEBlueprint.from_file(ENTERPRISE_PATH)
    report = validate_blueprint(bp)

    assert report.score == 100
    assert report.grade == "A+"
    assert report.ready_for_production is True
    assert report.findings == []
    assert report.computed_roi["monthly_gross_savings_usd"] == 26400.0
    assert report.computed_roi["monthly_net_savings_usd"] == 24600.0
    assert report.computed_roi["estimated_payback_days"] < 45.0


def test_incomplete_pilot_catches_all_critical_production_blockers() -> None:
    bp = FDEBlueprint.from_file(INCOMPLETE_PATH)
    report = validate_blueprint(bp)

    assert report.ready_for_production is False
    assert report.score < 40
    assert report.grade == "F"

    rule_ids = {f.rule_id for f in report.findings}
    assert "ENG-002" in rule_ids   # missing executive sponsor
    assert "ARCH-003" in rule_ids  # missing RBAC
    assert "GOV-001" in rule_ids   # missing kill-switch
    assert "GOV-002" in rule_ids   # unowned rollback plan
    assert "GOV-003" in rule_ids   # missing PII policy
    assert "GOV-004" in rule_ids   # ungated GATED_WRITE tool (stripe_issue_refund)
    assert "SLO-001" in rule_ids   # unbounded monthly spend


def test_starter_blueprint_roundtrips_and_validates_cleanly(tmp_path: Path) -> None:
    starter = create_starter_blueprint(client_name="Orbit Energy", title="Grid Dispatch Agent")
    out_file = tmp_path / "starter.json"
    starter.save(out_file)

    reloaded = FDEBlueprint.from_file(out_file)
    assert reloaded.engagement.client_name == "Orbit Energy"
    report = validate_blueprint(reloaded)
    assert report.ready_for_production is True
    assert report.score == 100


def test_renderer_outputs_mermaid_and_executive_signoff_brief() -> None:
    bp = FDEBlueprint.from_file(ENTERPRISE_PATH)
    diagram = render_mermaid_diagram(bp)
    assert "flowchart LR" in diagram
    assert "erp_approve_invoice" in diagram
    assert "Human Approval" in diagram

    brief = render_client_brief(bp)
    assert "# Client Architecture & Sign-Off Brief:" in brief
    assert "100/100 (A+)" in brief
    assert "READY FOR PRODUCTION" in brief
    assert "```mermaid" in brief
    assert "## 7. Executive Sign-Off" in brief


def test_cli_init_validate_score_and_render_brief(tmp_path: Path) -> None:
    init_file = tmp_path / "new_fde.json"
    brief_file = tmp_path / "brief.md"

    r_init = subprocess.run(
        [sys.executable, "-m", "fde_blueprint_spec.cli", "init", "--out", str(init_file), "--client", "Titan Logistics"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_init.returncode == 0
    assert init_file.exists()

    r_val_ok = subprocess.run(
        [sys.executable, "-m", "fde_blueprint_spec.cli", "validate", "--file", str(ENTERPRISE_PATH)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_val_ok.returncode == 0
    assert "100/100 (Grade A+)" in r_val_ok.stdout

    r_val_bad = subprocess.run(
        [sys.executable, "-m", "fde_blueprint_spec.cli", "validate", "--file", str(INCOMPLETE_PATH), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_val_bad.returncode == 1
    payload = json.loads(r_val_bad.stdout)
    assert payload["ready_for_production"] is False

    r_score = subprocess.run(
        [sys.executable, "-m", "fde_blueprint_spec.cli", "score", "--file", str(ENTERPRISE_PATH)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_score.returncode == 0
    assert "Deployment Readiness Score: 100/100" in r_score.stdout

    r_brief = subprocess.run(
        [sys.executable, "-m", "fde_blueprint_spec.cli", "render-brief", "--file", str(ENTERPRISE_PATH), "--out", str(brief_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_brief.returncode == 0
    assert brief_file.exists()
    assert "Meridian Global Manufacturing" in brief_file.read_text(encoding="utf-8")
