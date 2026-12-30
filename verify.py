"""Check the v1.0 paper and rerun its finite calculations with Python 3.11+."""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path


PAPER = Path(__file__).resolve().parent / "paper_ver1.0"
CHECKS = PAPER / "核验"


def check_files():
    checked = set()
    for line in (PAPER / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = (PAPER / name).resolve()
        if not path.is_relative_to(PAPER) or path in checked:
            raise SystemExit(f"Invalid checksum entry: {name}")
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Missing or modified file: {name}")
        checked.add(path)
    required = {PAPER / name for name in ("论文.md", "论文.pdf", "阅读版.html")}
    if not required <= checked:
        raise SystemExit("Incomplete checksum manifest")
    print(f"Verified {len(checked)} files.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--checksums-only", action="store_true", help="Verify files only")
    mode.add_argument("--stdlib", action="store_true", help="Omit the NumPy matrix checks")
    args = parser.parse_args()
    check_files()
    if args.checksums_only:
        return
    if not __debug__ or sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or newer with assertions enabled.")
    suites = ["example", "门槛", "有限份数", "指数复算"]
    if not args.stdlib:
        suites.append("矩阵对照")
    for name in suites:
        print(f"\nRunning {name}.py", flush=True)
        subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(CHECKS / f"{name}.py")],
            cwd=CHECKS,
            check=True,
        )
    print(f"\nAll {len(suites)} Python checks passed.")


if __name__ == "__main__":
    main()
