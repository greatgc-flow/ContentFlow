"""Inspect an explicitly selected local AI environment."""
import argparse
import json
from pathlib import Path

from .hindsight import check_dependencies


def main(argv=None):
    parser = argparse.ArgumentParser(prog="engram-ai", description=__doc__)
    commands = parser.add_subparsers(required=True, metavar="PROVIDER")
    hindsight = commands.add_parser("hindsight", help="inspect the local Hindsight provider")
    actions = hindsight.add_subparsers(required=True, metavar="ACTION")
    canonical = actions.add_parser("check-dependencies", help="qualify the pinned Windows Hindsight venv")
    legacy = commands.add_parser("hindsight-dependencies", help="compatibility form of hindsight check-dependencies")
    for probe in (canonical, legacy):
        probe.add_argument("--base", type=Path, metavar="DIR", required=True,
                           help="base directory of the pinned CPython 3.14.10 x64 runtime")
        probe.add_argument("--venv", type=Path, metavar="DIR", required=True,
                           help="separate venv that is running this command")
    args = parser.parse_args(argv)
    try:
        receipt = check_dependencies(args.base, args.venv)
    except (OSError, RuntimeError, ImportError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
