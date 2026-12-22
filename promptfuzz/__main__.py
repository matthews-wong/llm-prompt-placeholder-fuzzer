import argparse
import json
import sys
from pathlib import Path

from dataclasses import asdict

from .checks import fuzz
from .fence import fence
from .payloads import PAYLOADS, load_payloads
from .template import placeholders

MODES = {"naive": lambda name, value: value, "fenced": fence}
EXIT_FINDINGS = 1
FORMATS = ("text", "json")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="promptfuzz", description="Fuzz prompt template placeholders.")
    parser.add_argument("templates", nargs="+", type=Path)
    parser.add_argument("--mode", choices=sorted(MODES), default="fenced", help="how values are interpolated")
    parser.add_argument("--payloads", type=Path, help="JSON object of extra payloads, name -> text")
    parser.add_argument("--format", choices=FORMATS, default="text", help="report format")
    args = parser.parse_args(argv)

    payloads = PAYLOADS | load_payloads(args.payloads) if args.payloads else PAYLOADS
    total = 0
    report = []
    for path in args.templates:
        template = path.read_text(encoding="utf-8")
        findings = fuzz(template, MODES[args.mode], payloads)
        runs = len(placeholders(template)) * len(payloads)
        total += len(findings)
        if args.format == "json":
            report.append({"template": str(path), "renders": runs, "findings": [asdict(f) for f in findings]})
            continue
        print(f"{path}: {len(findings)} findings over {runs} renders ({args.mode})")
        for f in findings:
            print(f"  {f.placeholder} x {f.payload}: {f.check}: {f.detail}")
    if args.format == "json":
        print(json.dumps({"mode": args.mode, "reports": report}, indent=2))
    return EXIT_FINDINGS if total else 0


if __name__ == "__main__":
    sys.exit(main())
