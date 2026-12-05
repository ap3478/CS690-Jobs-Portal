"""Tests for .claude/hooks/protect_locked_tests.py (instructor feedback on Milestone 2).

The Edit and Write deny rules do not stop a shell write such as `sed -i` into a locked test.
The hook must refuse every shell command that could change a locked test, and let read-only
commands and test runs through.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "protect_locked_tests.py"


def run_hook(command: str, tool: str = "Bash") -> subprocess.CompletedProcess[str]:
    event = {"tool_name": tool, "tool_input": {"command": command}}
    return subprocess.run(
        [sys.executable, "-I", str(HOOK)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        check=False,
    )


BLOCKED = [
    "sed -i 's/200/201/' tests/api/test_s1_api.py",
    "sed -i.bak 's/x/y/' ./tests/test_s1_pipeline.py",
    "perl -pi -e 's/x/y/' tests/test_s3_ranking.py",
    "echo 'pass' > tests/api/test_new.py",
    "cat x >> tests/api/conftest.py",
    "cat x | tee tests/api/test_s3_api.py",
    "cd tests/api && sed -i 's/a/b/' test_s1_api.py",
    "rm tests/api/test_error_codes.py",
    "mv tests/test_s1_pipeline.py /tmp/",
    "cp /tmp/x.py tests/api/test_s1_api.py",
    "git checkout HEAD~3 -- tests/api",
    "git restore tests/test_s3_ranking.py",
    "git rm tests/api/test_s1_api.py",
    "python3 -c \"open('tests/api/test_s1_api.py','w').write('')\"",
    "find tests/api -name '*.py' -delete",
    "find tests/api -name '*.py' -exec sed -i 's/a/b/' {} +",
    "truncate -s 0 tests/api/test_s3_api.py",
    "/root/CS690/Project/x/tests/api/../../bin/patch tests/api/test_s1_api.py < fix.diff",
    "git apply fix.diff -- tests//api/test_s1_api.py",
    "FOO=1 sed -i 's/a/b/' tests/api/test_s1_api.py",
    "make test-api && sed -i 's/a/b/' tests/api/test_s1_api.py",
    # Entry 99: the sed and git -C exceptions must not open a way to write.
    "sed -ni '1,20p' tests/api/test_s1_api.py",
    "sed -n 1,20p -i tests/api/test_s1_api.py",
    "sed -n '1,20w tests/api/x.py' tests/api/test_s1_api.py",
    "sed -n '1p;s/a/b/w out' tests/api/test_s1_api.py",
    "sed 1,20p tests/api/test_s1_api.py > tests/api/copy.py",
    "git -C /repo restore tests/api/test_s1_api.py",
    "git -c core.x=y checkout HEAD -- tests/test_s3_ranking.py",
    "git --git-dir /repo/.git --work-tree /repo checkout -- tests/api",
]

ALLOWED = [
    "cat tests/api/test_s1_api.py",
    "grep -n ac1 tests/api/*.py tests/test_s1_pipeline.py",
    "python -m pytest tests/api -q 2>&1 | tail -5",
    ".venv/bin/python -m pytest -q tests/test_s3_ranking.py",
    "pytest tests/api",
    "make test-api",
    "git diff --stat final-tests-locked HEAD -- tests/api tests/test_s1_pipeline.py tests/test_s3_ranking.py",
    "git log --oneline -- tests/api",
    "ls tests/api && wc -l tests/api/*.py",
    "find tests/api -name '*.py'",
    "sed -i 's/a/b/' src/jobsboard/api.py",
    "echo hi > tests/test_other.py",
    "rm -rf tests/apiary_scratch.txt.bak && ls",
    # Entry 99: read-only commands the reviewer subagent was wrongly refused (Entry 98).
    "git -C /root/repo log --oneline -- tests/api tests/test_s1_pipeline.py tests/test_s3_ranking.py",
    "git --git-dir /repo/.git show HEAD:tests/api/test_s3_api.py",
    "sed -n 1,20p tests/api/test_s3_api.py",
    "sed -n '5,$p' tests/test_s3_ranking.py",
    "sed -n 12p tests/api/conftest.py | head -1",
]


@pytest.mark.parametrize("command", BLOCKED)
def test_shell_writes_to_locked_tests_are_blocked(command: str) -> None:
    result = run_hook(command)
    assert result.returncode == 2, command
    assert "locked" in result.stderr


@pytest.mark.parametrize("command", ALLOWED)
def test_reads_and_test_runs_are_allowed(command: str) -> None:
    result = run_hook(command)
    assert result.returncode == 0, (command, result.stderr)


def test_other_tools_are_left_to_the_deny_rules() -> None:
    assert run_hook("tests/api/test_s1_api.py", tool="Edit").returncode == 0


def test_bad_input_does_not_block() -> None:
    result = subprocess.run(
        [sys.executable, "-I", str(HOOK)], input="not json", capture_output=True, text=True,
        check=False,
    )
    assert result.returncode == 0
