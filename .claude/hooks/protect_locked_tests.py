#!/usr/bin/env python3
"""PreToolUse hook: stop the agent changing the locked tests through the shell.

Instructor feedback on Milestone 2: the Edit and Write deny rules in .claude/settings.json do
not stop a shell write such as `sed -i` into a locked test file. This hook runs before every
Bash call. If the command names a locked path, every part of the command (split on ;, &&, ||
and |) must be a read-only command from READ_ONLY, and nothing may be redirected into a locked
path. Anything else is refused with exit code 2, which blocks the call and shows the reason to
the agent.

Locked (AGENTS.md, tag final-tests-locked): tests/api/, tests/test_s1_pipeline.py,
tests/test_s3_ranking.py. Only a team member edits them, by hand, with a ledger entry.

Known gaps: a script that writes a locked file without naming it on the command line (for
example a Python file, or a glob such as tests/a*i/), is not caught here. `make lock-check`
(git diff --stat final-tests-locked HEAD -- ...) catches any change afterwards.
"""

from __future__ import annotations

import json
import re
import shlex
import sys

LOCKED = re.compile(
    r"tests/+(api(/|\b)|test_s1_pipeline\.py|test_s3_ranking\.py)"
)

# Commands that only read. A command that names a locked path must be one of these.
READ_ONLY = {
    "cat", "less", "more", "head", "tail", "grep", "egrep", "fgrep", "rg", "ls", "wc",
    "diff", "file", "stat", "find", "tree", "nl", "sort", "uniq", "cut", "cd", "pwd",
    "echo", "pytest", "test", "[",
}
# python -m pytest, make test targets and read-only git subcommands are allowed too.
GIT_READ_ONLY = {"diff", "log", "show", "status", "blame", "grep", "ls-files", "add", "commit"}
MAKE_READ_ONLY = {"test", "test-api", "lock-check", "coverage"}
FIND_WRITES = {"-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fprintf", "-fls"}
# git's global options that take a separate value, so the value is not taken for the subcommand
# (`git -C <repo> log ...`, found by the reviewer, Entry 98).
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
# A sed script that only prints a line or a range: 12p, 1,20p, 5,$p.
SED_PRINT_LINES = re.compile(r"^\s*(\d+|\$)(\s*,\s*(\d+|\$))?\s*p\s*$")


def _git_subcommand(args: list[str]) -> str:
    i = 0
    while i < len(args):
        if args[i] in GIT_OPTIONS_WITH_VALUE:
            i += 2
        elif args[i].startswith("-"):
            i += 1
        else:
            return args[i]
    return ""

# ;, &&, ||, |, |&, newlines and a background &, but not the & of a redirect such as 2>&1 or &>.
SEPARATORS = re.compile(r"\|\||&&|\|&|;|\||\n|(?<![>&<])&(?![>&])")
REDIRECT_INTO_LOCKED = re.compile(r"(>>?|>\|)\s*['\"]?[^\s'\"]*" + LOCKED.pattern)


def _words(segment: str) -> list[str]:
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def _strip_env(words: list[str]) -> list[str]:
    """Drop leading VAR=value assignments and wrappers such as sudo, env, command."""
    i = 0
    while i < len(words) and (
        re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[i]) or words[i] in {"sudo", "env", "command"}
    ):
        i += 1
    return words[i:]


def segment_is_read_only(segment: str) -> bool:
    words = _strip_env(_words(segment.strip()))
    if not words:
        return True
    cmd = words[0].rsplit("/", 1)[-1]
    if cmd in {"python", "python3"} or re.match(r"^python3\.\d+$", cmd):
        return words[1:3] == ["-m", "pytest"]
    if cmd == "git":
        return _git_subcommand(words[1:]) in GIT_READ_ONLY
    if cmd == "sed":
        # Only `sed -n '<lines>p' FILE...`, which prints and cannot write (reviewer, Entry 98).
        return len(words) >= 3 and words[1] == "-n" and bool(SED_PRINT_LINES.match(words[2])) and \
            not any(w.startswith("-") for w in words[3:])
    if cmd == "make":
        targets = [w for w in words[1:] if not w.startswith("-")]
        return bool(targets) and all(t in MAKE_READ_ONLY for t in targets)
    if cmd == "find":
        return not any(w in FIND_WRITES for w in words[1:])
    return cmd in READ_ONLY


def check(command: str) -> str | None:
    """Return the reason to block the command, or None to let it run."""
    if not LOCKED.search(command):
        return None
    if REDIRECT_INTO_LOCKED.search(command):
        return "it redirects output into a locked test file"
    for segment in SEPARATORS.split(command):
        if not segment_is_read_only(segment):
            name = (_strip_env(_words(segment.strip())) or ["?"])[0]
            return f"`{name}` is not a read-only command, and the command names a locked test path"
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if event.get("tool_name") != "Bash":
        return 0
    command = str(event.get("tool_input", {}).get("command", ""))
    reason = check(command)
    if reason is None:
        return 0
    print(
        "Blocked by .claude/hooks/protect_locked_tests.py: " + reason + ". "
        "tests/api/, tests/test_s1_pipeline.py and tests/test_s3_ranking.py are locked "
        "(AGENTS.md, tag final-tests-locked). Only a team member edits them, by hand, with a "
        "ledger entry. Stop and tell the team member why you think the test is wrong.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
