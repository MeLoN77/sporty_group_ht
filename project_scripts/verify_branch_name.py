import re
import subprocess
import sys

VALID_PATTERN = re.compile(r"^(feature|bugfix|hotfix|chore)/[a-z0-9][a-z0-9\-]{0,62}$")
EXEMPT_BRANCHES = {"main", "master", "develop"}


def get_current_branch() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def main() -> int:
    branch = get_current_branch()

    if branch in EXEMPT_BRANCHES:
        return 0

    if not VALID_PATTERN.match(branch):
        print(
            f"\n[branch-check] Invalid branch name: '{branch}'\n"
            f"  Expected pattern : <type>/<short-description>\n"
            f"  Valid types      : feature | bugfix | hotfix | chore\n"
            f"  Description rules: lowercase, hyphens only, max 63 chars\n"
            f"  Examples         : feature/add-api-tests\n"
            f"                     bugfix/fix-bet-slip-selector\n"
            f"                     chore/update-deps\n"
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
