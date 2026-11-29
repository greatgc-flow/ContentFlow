"""Inspect an explicitly selected local AI environment."""
import argparse
import json
from pathlib import Path

from .hindsight import check_dependencies


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    probe = commands.add_parser("hindsight-dependencies", help="qualify the pinned Windows Hindsight venv")
    probe.add_argument("--base", type=Path, required=True)
    probe.add_argument("--venv", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        receipt = check_dependencies(args.base, args.venv)
    except (OSError, RuntimeError, ImportError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
