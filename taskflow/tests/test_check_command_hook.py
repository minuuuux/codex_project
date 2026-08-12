import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest


HOOK_PATH = Path(__file__).parents[1] / ".codex" / "hooks" / "check_command.py"


def run_hook(command, log_path):
    payload = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command},
    }
    result = subprocess.run(
        [sys.executable, str(HOOK_PATH)],
        input=json.dumps(payload),
        capture_output=True,
        check=True,
        env={**os.environ, "CHECK_COMMAND_LOG_PATH": str(log_path)},
        text=True,
    )
    return json.loads(result.stdout)


def read_log(log_path):
    timestamp, decision, serialized_command = log_path.read_text(
        encoding="utf-8"
    ).rstrip().split("\t", 2)
    datetime.fromisoformat(timestamp)
    return decision, json.loads(serialized_command)


@pytest.mark.parametrize(
    "command",
    [
        "rm -rf /",
        "sudo mkfs.ext4 /dev/sda1",
        ":(){:|:&};:",
        "sudo dd if=/dev/zero of=/dev/sda",
        "echo broken > /dev/sda",
    ],
)
def test_dangerous_command_is_denied(command, tmp_path):
    log_path = tmp_path / "command_log.txt"
    result = run_hook(command, log_path)["hookSpecificOutput"]

    assert result["hookEventName"] == "PreToolUse"
    assert result["permissionDecision"] == "deny"
    assert "permissionDecisionReason" in result
    assert read_log(log_path) == ("DENY", command)


def test_safe_command_is_allowed(tmp_path):
    command = "printf 'hello\nworld'"
    log_path = tmp_path / "command_log.txt"
    result = run_hook(command, log_path)["hookSpecificOutput"]

    assert result == {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
    }
    assert len(log_path.read_text(encoding="utf-8").splitlines()) == 1
    assert read_log(log_path) == ("ALLOW", command)


def test_invalid_json_is_denied(tmp_path):
    log_path = tmp_path / "command_log.txt"
    result = subprocess.run(
        [sys.executable, str(HOOK_PATH)],
        input="not-json",
        capture_output=True,
        check=True,
        env={**os.environ, "CHECK_COMMAND_LOG_PATH": str(log_path)},
        text=True,
    )
    output = json.loads(result.stdout)["hookSpecificOutput"]

    assert output["permissionDecision"] == "deny"
    assert not log_path.exists()
