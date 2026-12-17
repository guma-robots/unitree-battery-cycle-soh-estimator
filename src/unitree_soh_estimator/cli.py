"""Command-line interface for unitree-soh-check."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .estimator import evaluate_fleet_csv, evaluate_pack
from .profiles import PACK_PROFILES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-soh-check",
        description="Zero-dependency Unitree battery cycle-life SOH, mV delta grading & swap-window CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    profiles = sorted(PACK_PROFILES.keys())

    for cmd_name, desc in (
        ("check", "Grade a single battery pack by cycle count, FCC, age, and mV delta."),
        ("demo", "Run a built-in G1 EDU Grade-A pre-owned pack assessment."),
    ):
        p = sub.add_parser(cmd_name, help=desc)
        p.add_argument("--profile", choices=profiles, default="g1-edu")
        p.add_argument("--pack-id", default="pack-01")
        p.add_argument("--cycles", type=int, default=48)
        p.add_argument("--months", type=int, default=6)
        p.add_argument("--fcc-mah", type=float, default=None)
        p.add_argument("--delta-mv", type=float, default=12.0)
        p.add_argument("--ir-mohm", type=float, default=None)
        p.add_argument("--cycles-per-week", type=float, default=4.0)
        p.add_argument("--swelling", action="store_true")
        p.add_argument("--strict", action="store_true", help="Exit code 2 on WARN (Grade B).")
        p.add_argument("--format", choices=["text", "json"], default="text")
        p.add_argument("--out", help="Write report output to a file path.")

    p_fl = sub.add_parser("fleet", help="Batch-grade a fleet CSV file.")
    p_fl.add_argument("--csv", required=True, help="Path to fleet CSV file.")
    p_fl.add_argument("--strict", action="store_true")
    p_fl.add_argument("--format", choices=["text", "json"], default="text")
    p_fl.add_argument("--out", help="Write output to a file path.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "fleet":
        reports = evaluate_fleet_csv(args.csv)
        if args.format == "json":
            rendered = json.dumps([r.to_dict() for r in reports], indent=2)
        else:
            rendered = "\n\n".join(r.to_text() for r in reports)
        if args.out:
            Path(args.out).write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)
        if any(r.status == "REJECT" for r in reports):
            return 1
        if args.strict and any(r.status == "WARN" for r in reports):
            return 2
        return 0

    rep = evaluate_pack(
        args.profile,
        pack_id=args.pack_id,
        cycle_count=args.cycles,
        months_old=args.months,
        measured_fcc_mah=args.fcc_mah,
        cell_delta_mv=args.delta_mv,
        measured_ir_mohm=args.ir_mohm,
        cycles_per_week=args.cycles_per_week,
        pack_swelling=args.swelling,
    )
    rendered = json.dumps(rep.to_dict(), indent=2) if args.format == "json" else rep.to_text()
    if args.out:
        Path(args.out).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

    if rep.status == "REJECT":
        return 1
    if rep.status == "WARN" and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
