"""Antigravity PreInvocation hook: remind user to /handoff or /compact every 10 turns from turn 20."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def count_user_turns(transcript_path: Path) -> int:
    """Count explicit user turns in an Antigravity transcript.jsonl file."""
    count = 0
    with transcript_path.open("r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (
                entry.get("type") == "USER_INPUT"
                and entry.get("source") == "USER_EXPLICIT"
                and "<USER_REQUEST>" in str(entry.get("content", ""))
            ):
                count += 1
    return count


def evaluate_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Return a zero-token user_markdown reminder payload on turn 20, 30, 40, ..."""
    if payload.get("invocationNum", 1) != 1:
        return {}

    raw_path = payload.get("transcriptPath")
    if not isinstance(raw_path, str) or not raw_path.strip():
        return {}

    transcript_path = Path(raw_path)
    if not transcript_path.is_file():
        return {}

    turns = count_user_turns(transcript_path)
    if turns < 20 or (turns - 20) % 10 != 0:
        return {}

    notice = (
        f"💡 **上下文提醒（第 {turns} 輪）**：本對話已累積 {turns} 輪，"
        "建議執行 `/handoff` 更新 `CONTEXT.md` 後開新視窗，"
        "或使用 `/compact` 壓縮上下文以節省 Token。"
    )
    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": "",
                    "metadata": {"user_markdown": notice},
                }
            }
        ]
    }


def main() -> int:
    """Fail-open CLI entrypoint reading Antigravity PreInvocation JSON from stdin."""
    try:
        raw_input = sys.stdin.read()
        payload = json.loads(raw_input) if raw_input.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
        output = evaluate_payload(payload)
    except (OSError, ValueError):
        output = {}

    sys.stdout.write(json.dumps(output, ensure_ascii=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
