"""CLI entry point for fde-spec (init, validate, score, render-brief)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .renderer import render_client_brief
from .schema import FDEBlueprint, create_starter_blueprint
from .validator import validate_blueprint


def cmd_init(args: argparse.Namespace) -> int:
    bp = create_starter_blueprint(client_name=args.client, title=args.title)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bp.save(out_path)
    print(f"Initialized FDEBlueprint v{bp.spec_version} starter spec -> {out_path}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    bp = FDEBlueprint.from_file(args.file)
    report = validate_blueprint(bp)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        status = "READY FOR PRODUCTION" if report.ready_for_production else "BLOCKED"
        print(f"Blueprint : {report.blueprint_title} (v{report.spec_version})")
        print(f"Score     : {report.score}/100 (Grade {report.grade}) — {status}")
        if report.findings:
            print(f"Findings  : {len(report.findings)}")
            for f in report.findings:
                print(f"  [{f.severity:<8}] {f.rule_id} ({f.category}): {f.message}")
                print(f"             -> Fix: {f.remediation}")
        else:
            print("Findings  : 0 (all production guardrails verified)")
    return 0 if report.ready_for_production else 1


def cmd_score(args: argparse.Namespace) -> int:
    bp = FDEBlueprint.from_file(args.file)
    report = validate_blueprint(bp)
    if args.json:
        print(
            json.dumps(
                {
                    "title": report.blueprint_title,
                    "score": report.score,
                    "grade": report.grade,
                    "ready_for_production": report.ready_for_production,
                    "category_scores": report.category_scores,
                    "computed_roi": report.computed_roi,
                },
                indent=2,
            )
        )
    else:
        print(f"Deployment Readiness Score: {report.score}/100 ({report.grade}) | Production Ready: {'YES' if report.ready_for_production else 'NO'}")
        for cat, pts in report.category_scores.items():
            bar = "#" * pts + "." * (20 - pts)
            print(f"  {cat:<14} [{bar}] {pts:2d}/20")
        roi = report.computed_roi
        print(
            f"Projected Net Impact: ${roi['monthly_net_savings_usd']:,.2f}/mo (${roi['annual_net_savings_usd']:,.2f}/yr) | Est. Payback: {roi['estimated_payback_days']} days"
        )
    return 0 if report.ready_for_production else 1


def cmd_render_brief(args: argparse.Namespace) -> int:
    bp = FDEBlueprint.from_file(args.file)
    brief = render_client_brief(bp)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(brief, encoding="utf-8")
        print(f"Rendered Client Architecture & Sign-Off Brief -> {out_path}")
    else:
        print(brief)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fde-spec",
        description="Open Standard Declarative Spec, Validator & Readiness Scorer for Forward-Deployed AI Engineering (https://datamatix.pro)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a starter FDEBlueprint v1.0 JSON file")
    p_init.add_argument("--out", required=True, help="Output JSON path")
    p_init.add_argument("--client", default="Acme Corp", help="Client organization name")
    p_init.add_argument("--title", default="Autonomous Enterprise Workflow Agent", help="Engagement title")
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate", help="Lint an FDEBlueprint for production readiness")
    p_val.add_argument("--file", required=True, help="Path to blueprint JSON")
    p_val.add_argument("--json", action="store_true", help="Emit JSON output")
    p_val.set_defaults(func=cmd_validate)

    p_score = sub.add_parser("score", help="Compute 0-100 Deployment Readiness Score and category bars")
    p_score.add_argument("--file", required=True, help="Path to blueprint JSON")
    p_score.add_argument("--json", action="store_true", help="Emit JSON output")
    p_score.set_defaults(func=cmd_score)

    p_brief = sub.add_parser("render-brief", help="Render executive Client Architecture & Sign-Off Brief (Markdown + Mermaid)")
    p_brief.add_argument("--file", required=True, help="Path to blueprint JSON")
    p_brief.add_argument("--out", help="Optional output Markdown path (prints to stdout if omitted)")
    p_brief.set_defaults(func=cmd_render_brief)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
