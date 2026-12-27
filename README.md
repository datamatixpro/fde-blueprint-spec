# fde-blueprint-spec

**Open Standard Declarative Spec, Production-Readiness Validator (0–100 Score), & Executive Brief Renderer for Forward-Deployed AI Engineering (FDE)**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python >= 3.10](https://img.shields.io/badge/python-%3E%3D3.10-blue.svg)](https://www.python.org)
[![Zero Dependencies](https://img.shields.io/badge/runtime%20deps-0-success.svg)](pyproject.toml)

Built by **[Datamatix.pro](https://datamatix.pro)** — Forward-Deployed AI Engineering for production enterprise systems.

Enterprise AI pilots fail when teams jump straight to prompts without declaring **data boundaries, RBAC, kill-switch owners, rollback SLAs, hard monthly spend caps, or verifiable CFO payback**. `fde-blueprint-spec` establishes an open, machine-validatable `FDEBlueprint v1.0` schema, a strict 0–100 Deployment Readiness Linter, and a one-command **Client Architecture & Sign-Off Brief** generator — with zero external runtime dependencies.

---

## Architecture

```mermaid
flowchart LR
    A[FDEBlueprint v1.0 JSON<br/>Engagement + Arch + Gov + SLOs + ROI] --> B[schema.py<br/>Typed Dataclass Loader]
    B --> C[validator.py<br/>0-100 Deployment Readiness Scorer<br/>5 Categories x 20 pts]
    C --> D{Production Gate<br/>Score >= 80 & 0 CRITICAL}
    B --> E[renderer.py<br/>Client Architecture & Sign-Off Brief<br/>Markdown + Mermaid Diagram]
    C --> E
```

---

## Scoring Dimensions (100 Points Total)

| Category | Max Points | Key Production Checks |
| --- | --- | --- |
| **Engagement** | 20 | Executive sponsor, FDE lead, 14-day sprint milestones with owners & exit criteria |
| **Architecture** | 20 | Primary + fallback inference models, RBAC roles, data residency boundaries, tool inventory |
| **Governance** | 20 | Kill-switch + owner, rollback plan + owner, PII policy, human gates on all `GATED_WRITE` tools, >=90d audit retention |
| **SLOs** | 20 | Hard monthly spend cap, p95 latency ceiling, >=90% accuracy floor, >=99.0% availability |
| **ROI & KPIs** | 20 | Quantified baseline hours, realistic target savings, hourly rate, net savings after AI spend, payback days |

> Any `CRITICAL` finding (e.g., missing kill-switch, unowned rollback, unbounded spend, disabled RBAC, or ungated write tool) automatically blocks `ready_for_production`.

---

## Quick Start

```bash
pip install -e ".[dev]"

# Initialize a new production-ready FDEBlueprint v1.0 starter spec
fde-spec init --out my_engagement.json --client "Acme Corp" --title "Autonomous AP Agent"

# Score an enterprise blueprint (0-100 + ROI payback)
fde-spec score --file examples/enterprise_invoice_fde.json

# Lint an unfinished pilot (catches CRITICAL blockers & exits 1 in CI)
fde-spec validate --file examples/incomplete_pilot_fde.json

# Render an executive Client Architecture & Sign-Off Brief (Markdown + Mermaid)
fde-spec render-brief --file examples/enterprise_invoice_fde.json --out client_brief.md
```

### Real CLI Output

```text
$ fde-spec score --file examples/enterprise_invoice_fde.json
Deployment Readiness Score: 100/100 (A+) | Production Ready: YES
  engagement     [####################] 20/20
  architecture   [####################] 20/20
  governance     [####################] 20/20
  slos           [####################] 20/20
  roi_kpis       [####################] 20/20
Projected Net Impact: $24,600.00/mo ($295,200.00/yr) | Est. Payback: 36.6 days
```

```text
$ fde-spec validate --file examples/incomplete_pilot_fde.json
Blueprint : Unfinished Support Chatbot Pilot (v1.0)
Score     : 16/100 (Grade F) — BLOCKED
Findings  : 18
  [CRITICAL] ENG-002 (engagement): Executive sponsor is unassigned.
             -> Fix: Name the client executive sponsor accountable for sign-off.
  [CRITICAL] ARCH-003 (architecture): Role-Based Access Control (RBAC) is disabled or has no roles defined.
             -> Fix: Enable system_architecture.rbac_enabled=true and list least-privilege rbac_roles.
  [CRITICAL] GOV-001 (governance): Production kill-switch is missing or has no named owner.
             -> Fix: Set governance.kill_switch_enabled=true and assign governance.kill_switch_owner.
  [CRITICAL] GOV-002 (governance): Rollback plan is missing or unowned.
             -> Fix: Document governance.rollback_plan and assign governance.rollback_owner.
  [CRITICAL] GOV-004 (governance): Mutating tool(s) lack human approval gates: stripe_issue_refund.
             -> Fix: Add every GATED_WRITE tool to governance.human_approval_gates.
  [CRITICAL] SLO-001 (slos): Monthly token/inference spend budget is unbounded (<= 0).
             -> Fix: Set slos.max_monthly_spend_usd to a hard monthly cap.
```

---

## Programmatic Usage

```python
from fde_blueprint_spec import FDEBlueprint, render_client_brief, validate_blueprint

bp = FDEBlueprint.from_file("examples/enterprise_invoice_fde.json")
report = validate_blueprint(bp)

assert report.ready_for_production, [f.rule_id for f in report.findings]
brief_md = render_client_brief(bp, report)
```

---

## Running Tests

```bash
pytest -v
```

---

## Enterprise Forward-Deployed AI Engineering

Want a 14-day Forward-Deployed AI Engineering sprint from blueprint to audited production cutover? Visit **[Datamatix.pro](https://datamatix.pro)**.

## License

Apache-2.0 — see [LICENSE](LICENSE).

---

## Enterprise, Pro Packs & Forward-Deployed Engineering

**Start free. Deploy with an engineering partner.** The single-node `fde-blueprint-spec` engine is open source under the [Apache License 2.0](LICENSE), and you can use, modify, and self-host it under those terms.

When your team needs to turn a validated blueprint into a deployed, governed agent system, **[Datamatix.pro](https://datamatix.pro/)** offers commercial Pro Packs, ready-to-deploy governed agent kits, and **14-day Forward-Deployed Engineering sprints** that take a scoped workflow from discovery to production.

- **Forward-Deployed Engineering:** [Discuss a Pro Pack or enterprise deployment](mailto:info@datamatix.pro?subject=fde-blueprint-spec%20-%20Enterprise%20inquiry).
- **Related DMX Pack:** [FDE Discovery & System-Mapping Kit](https://datamatix.pro/product/fde-discovery-kit/).
- **Explore the stack:** [All nine Datamatix.pro open-core engines](https://github.com/datamatixpro/datamatixpro).
- **Talk to engineering:** [info@datamatix.pro](mailto:info@datamatix.pro) · [datamatix.pro](https://datamatix.pro/)
