import argparse
import sys
from pathlib import Path

from .checks import fuzz
from .fence import fence
from .payloads import PAYLOADS
from .template import placeholders

MODES = {"naive": lambda name, value: value, "fenced": fence}
EXIT_FINDINGS = 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="promptfuzz", description="Fuzz prompt template placeholders.")
    parser.add_argument("templates", nargs="+", type=Path)
    parser.add_argument("--mode", choices=sorted(MODES), default="fenced", help="how values are interpolated")
    args = parser.parse_args(argv)

    total = 0
    for path in args.templates:
        template = path.read_text(encoding="utf-8")
        findings = fuzz(template, MODES[args.mode])
        runs = len(placeholders(template)) * len(PAYLOADS)
        print(f"{path}: {len(findings)} findings over {runs} renders ({args.mode})")
        for f in findings:
            print(f"  {f.placeholder} x {f.payload}: {f.check}: {f.detail}")
        total += len(findings)
    return EXIT_FINDINGS if total else 0


if __name__ == "__main__":
    sys.exit(main())
