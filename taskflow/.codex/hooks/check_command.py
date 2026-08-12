#!/usr/bin/env python3
"""위험한 셸 명령 실행을 차단하는 PreToolUse 훅."""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


DANGEROUS_PATTERNS = (
    (
        re.compile(r"\brm\s+-(?=[^\s]*r)(?=[^\s]*f)[^\s]*\s+/(?:\s|$|[;&|])"),
        "rm -rf /",
    ),
    (
        re.compile(r"\bmkfs(?:\.[a-z0-9]+)?\b", re.IGNORECASE),
        "mkfs",
    ),
    (re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:"), "fork bomb"),
    (re.compile(r"\bdd\s+[^;&|]*\bif\s*="), "dd if="),
    (re.compile(r">\s*/dev/sda(?:\s|$|[0-9])"), "> /dev/sda"),
)
DEFAULT_LOG_PATH = Path(__file__).parents[1] / "command_log.txt"


def make_decision(decision: str, reason: str | None = None) -> dict[str, Any]:
    """Codex PreToolUse 형식의 허용 또는 차단 결정을 만든다."""
    output: dict[str, Any] = {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
    }
    if reason is not None:
        output["permissionDecisionReason"] = reason

    return {"hookSpecificOutput": output}


def write_command_log(command: str, decision: str) -> None:
    """검사한 명령과 시각, 허용 여부를 한 줄로 기록한다."""
    log_path = Path(os.environ.get("CHECK_COMMAND_LOG_PATH", DEFAULT_LOG_PATH))
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    serialized_command = json.dumps(command, ensure_ascii=False)
    log_line = f"{timestamp}\t{decision.upper()}\t{serialized_command}\n"

    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(log_line)


def evaluate(payload: Any) -> dict[str, Any]:
    """훅 입력에서 명령을 꺼내 위험 패턴을 검사한다."""
    if not isinstance(payload, dict):
        return make_decision("deny", "올바른 PreToolUse JSON 객체가 아닙니다.")

    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return make_decision("deny", "tool_input 객체가 없습니다.")

    command = tool_input.get("command")
    if not isinstance(command, str):
        return make_decision("deny", "실행할 command 문자열이 없습니다.")

    decision = "allow"
    reason = None
    for pattern, label in DANGEROUS_PATTERNS:
        if pattern.search(command):
            decision = "deny"
            reason = f"위험한 명령 패턴을 차단했습니다: {label}"
            break

    try:
        write_command_log(command, decision)
    except OSError as error:
        return make_decision("deny", f"명령 기록에 실패했습니다: {error}")

    return make_decision(decision, reason)


def main() -> None:
    """표준입력의 JSON을 검사하고 결정을 표준출력에 기록한다."""
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError):
        decision = make_decision("deny", "표준입력의 JSON을 해석할 수 없습니다.")
    else:
        decision = evaluate(payload)

    json.dump(decision, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
