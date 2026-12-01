"""Unit and CLI smoke tests for the 20-turn Antigravity PreInvocation handoff reminder hook."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

VAULT_ROOT = Path(__file__).resolve().parent.parent
HOOKS_DIR = VAULT_ROOT / "00-AgentOS" / "hooks"
HOOK_SCRIPT = HOOKS_DIR / "handoff_reminder.py"
HOOKS_CONFIG = HOOKS_DIR / "antigravity_hooks.json"

if str(HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(HOOKS_DIR))

from handoff_reminder import count_user_turns, evaluate_payload


def _write_transcript(path: Path, user_turns: int, include_noise: bool = True) -> None:
    lines: list[str] = []
    for idx in range(user_turns):
        lines.append(
            json.dumps(
                {
                    "step_index": idx * 3,
                    "type": "USER_INPUT",
                    "source": "USER_EXPLICIT",
                    "content": f"<USER_REQUEST>\nturn {idx + 1}\n</USER_REQUEST>",
                }
            )
        )
        if include_noise:
            lines.append(
                json.dumps(
                    {
                        "step_index": idx * 3 + 1,
                        "type": "PLANNER_RESPONSE",
                        "source": "MODEL",
                        "content": "reply",
                    }
                )
            )
            lines.append(
                json.dumps(
                    {
                        "step_index": idx * 3 + 2,
                        "type": "SYSTEM_MESSAGE",
                        "source": "SYSTEM",
                        "content": "<USER_REQUEST>not explicit</USER_REQUEST>",
                    }
                )
            )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_hooks_config_references_handoff_reminder() -> None:
    cfg = json.loads(HOOKS_CONFIG.read_text(encoding="utf-8"))
    entries = cfg["handoff-turn-reminder"]["PreInvocation"]
    assert len(entries) == 1
    assert entries[0]["type"] == "command"
    assert "handoff_reminder.py" in entries[0]["command"]


def test_count_user_turns_ignores_noise_and_corrupt_lines(tmp_path: Path) -> None:
    transcript = tmp_path / "transcript.jsonl"
    _write_transcript(transcript, user_turns=5, include_noise=True)
    with transcript.open("a", encoding="utf-8") as handle:
        handle.write("{corrupt-json\n")
        handle.write(
            json.dumps({"type": "USER_INPUT", "source": "OTHER", "content": "<USER_REQUEST>x</USER_REQUEST>"}) + "\n"
        )
    assert count_user_turns(transcript) == 5


def test_evaluate_payload_triggers_only_at_20_and_every_10_turns(tmp_path: Path) -> None:
    transcript = tmp_path / "transcript.jsonl"
    for turns in (19, 21, 25):
        _write_transcript(transcript, user_turns=turns)
        assert evaluate_payload({"invocationNum": 1, "transcriptPath": str(transcript)}) == {}

    for turns in (20, 30):
        _write_transcript(transcript, user_turns=turns)
        res = evaluate_payload({"invocationNum": 1, "transcriptPath": str(transcript)})
        steps = res["injectSteps"]
        assert len(steps) == 1
        msg = steps[0]["systemMessage"]
        assert msg["systemMessage"] == ""
        md = msg["metadata"]["user_markdown"]
        assert f"第 {turns} 輪" in md
        assert "/handoff" in md
        assert "/compact" in md


def test_evaluate_payload_skips_non_first_invocation_and_missing_transcript(tmp_path: Path) -> None:
    transcript = tmp_path / "transcript.jsonl"
    _write_transcript(transcript, user_turns=20)
    assert evaluate_payload({"invocationNum": 2, "transcriptPath": str(transcript)}) == {}
    assert evaluate_payload({"invocationNum": 1, "transcriptPath": str(tmp_path / "missing.jsonl")}) == {}
    assert evaluate_payload({"invocationNum": 1}) == {}


def test_cli_smoke_and_fail_open(tmp_path: Path) -> None:
    transcript = tmp_path / "transcript.jsonl"
    _write_transcript(transcript, user_turns=20)

    proc_ok = subprocess.run(
        [sys.executable, str(HOOK_SCRIPT)],
        input=json.dumps({"invocationNum": 1, "transcriptPath": str(transcript)}),
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc_ok.returncode == 0
    parsed = json.loads(proc_ok.stdout)
    assert parsed["injectSteps"][0]["systemMessage"]["systemMessage"] == ""

    proc_bad = subprocess.run(
        [sys.executable, str(HOOK_SCRIPT)],
        input="{not-json",
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc_bad.returncode == 0
    assert json.loads(proc_bad.stdout) == {}
