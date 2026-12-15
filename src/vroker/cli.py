# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import sys
from pathlib import Path

from vroker import __version__
from vroker.validator import validate_examples_dir

ROOT = Path(__file__).resolve().parents[2]


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    cmd = args[0] if args else "status"

    if cmd == "validate":
        count, errors = validate_examples_dir(ROOT / "examples")
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        print(f"OK: validated {count} VROKER.md example manifests.")
        return 0

    if cmd == "status":
        print(f"vroker {__version__} | modes=paid,volunteer,credit | standalone=true")
        return 0

    print(f"Unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
