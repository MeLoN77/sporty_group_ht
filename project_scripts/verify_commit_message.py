import re
import sys

VALID_PATTERN = re.compile(r"^\[(NOJIRA|[A-Z]+-\d+)\] .{3,}$")


def main() -> int:
    if len(sys.argv) < 2:
        print("[commit-msg] No commit message file provided.")
        return 1

    commit_msg_file = sys.argv[1]

    with open(commit_msg_file, encoding="utf-8") as f:
        message = f.readline().strip()

    if not VALID_PATTERN.match(message):
        print(
            f"\n[commit-msg] Invalid commit message: '{message}'\n"
            f"  Expected pattern : [<ticket>] <description>\n"
            f"  Valid types      : NOJIRA or ticket (e.g. SPORT-123)\n"
            f"  Examples         : [NOJIRA] fix bet slip selector\n"
            f"                     [SPORT-123] add place bet api tests\n"
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
