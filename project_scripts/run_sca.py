from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
SRC_PATHS = ["core", "tests", "project_scripts"]


def run(label: str, cmd: list[str]) -> bool:
    print(f"\n{'=' * 60}")
    print(f"  {label}")
    print(f"{'=' * 60}")

    result = subprocess.run(cmd, cwd=ROOT)

    if result.returncode != 0:
        print(f"\n[FAIL] {label} reported issues.")
        return False

    print(f"\n[PASS] {label}")
    return True


def main() -> int:
    passed = []
    failed = []

    stages = [
        (
            "isort — import ordering",
            [sys.executable, "-m", "isort", "--check-only", "--diff", *SRC_PATHS],
        ),
        (
            "flake8 — style and complexity",
            [sys.executable, "-m", "flake8", *SRC_PATHS],
        ),
        (
            "ruff — lint",
            [sys.executable, "-m", "ruff", "check", *SRC_PATHS],
        ),
        (
            "ruff — format check",
            [sys.executable, "-m", "ruff", "format", "--check", *SRC_PATHS],
        ),
    ]

    for label, cmd in stages:
        if run(label, cmd):
            passed.append(label)
        else:
            failed.append(label)

    print(f"\n{'=' * 60}")
    print(f"  SCA summary: {len(passed)} passed / {len(failed)} failed")
    print(f"{'=' * 60}")

    if failed:
        print("\nFailed stages:")
        for name in failed:
            print(f"  ✗ {name}")
        return 1

    print("\nAll SCA stages passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
