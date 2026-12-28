"""commit-msg hook: enforce the commit convention from AGENTS.md."""

import re
import sys
from pathlib import Path

SUBJECT = re.compile(
    r"(feat|fix|test|refactor|chore|docs)\([a-z0-9-]+\): \[[A-Za-z0-9.-]+\] [^A-Z\s].*[^.\s]"
)


def errors(message: str) -> list[str]:
    lines = [line for line in message.splitlines() if not line.startswith("#")]
    subject = lines[0] if lines else ""
    found: list[str] = []
    if not (subject.startswith(("Merge ", "Revert ")) or SUBJECT.fullmatch(subject)):
        found.append("subject must be '<type>(<scope>): [<task-id>] <description>'")
    if any(line.lower().startswith("co-authored-by:") for line in lines):
        found.append("remove the Co-authored-by trailer")
    return found


if __name__ == "__main__":
    problems = errors(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for problem in problems:
        sys.stderr.write(f"commit-msg: {problem}\n")
    sys.exit(1 if problems else 0)
