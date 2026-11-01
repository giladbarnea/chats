#!/usr/bin/env python3
"""A Codex `compacted` record renders as the shared compaction block.

Codex writes one top-level `{"type": "compacted", "payload": {"message": ...}}` record
where it cut the context. Older local compactions put the summary in `message`. Current
rollouts write `message: ""` and keep the summary encrypted or absent, so the block then
says that no readable summary exists. The block sits between the messages before and
after the cut, like Claude and Pi compactions.

Every claim is made through the public `ch` launcher, once for parse (Python) and once
for search (Rust), so the two paths cannot drift.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

CH_EXECUTABLE = Path(sys.executable).with_name("ch")

SESSION_ID = "20000000-0000-4000-8000-000000000001"
NO_READABLE_SUMMARY = "Context compacted. Codex stored no readable summary."


def _item(second: int, entry_type: str, payload: dict) -> dict:
    return {"timestamp": f"2026-10-26T10:00:{second:02d}.000Z", "type": entry_type, "payload": payload}


def _user(second: int, text: str) -> dict:
    return _item(second, "response_item", {"type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]})


def _assistant(second: int, text: str) -> dict:
    return _item(second, "response_item", {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]})


def _rollout(summary: str) -> list[dict]:
    return [
        _item(0, "session_meta", {"id": SESSION_ID, "timestamp": "2026-10-26T10:00:00.000Z", "cwd": "/tmp/project", "source": "cli"}),
        _user(1, "BEFORE_USER_MARKER"),
        _assistant(2, "BEFORE_ASSISTANT_MARKER"),
        _item(3, "compacted", {
            "message": summary,
            "replacement_history": [{"type": "message", "role": "user", "content": [{"type": "input_text", "text": "BEFORE_USER_MARKER"}]}],
        }),
        _user(4, "AFTER_USER_MARKER"),
        _assistant(5, "AFTER_ASSISTANT_MARKER"),
    ]


def _write_home(tmp_path: Path, summary: str) -> Path:
    home = tmp_path / "home"
    day = home / ".codex" / "sessions" / "2026" / "10" / "26"
    day.mkdir(parents=True)
    rollout = day / f"rollout-2026-10-26T12-00-00-{SESSION_ID}.jsonl"
    rollout.write_text("".join(json.dumps(entry) + "\n" for entry in _rollout(summary)), encoding="utf-8")
    return home


def _ch(home: Path, *arguments: str) -> str:
    result = subprocess.run(
        [str(CH_EXECUTABLE), *arguments, "--color", "never", "--no-paging"],
        cwd=Path(__file__).parent.parent,
        env={**os.environ, "HOME": str(home), "TZ": "Asia/Jerusalem", "COLUMNS": "200"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"`ch {' '.join(arguments)}` failed ({result.returncode}): {result.stderr}"
    return result.stdout


def test_parse_places_the_readable_summary_at_the_cut(tmp_path: Path):
    home = _write_home(tmp_path, "SUMMARY_MARKER of the earlier work")
    messages = json.loads(_ch(home, SESSION_ID, "-f", "json"))
    shape = [(message["type"], message["content"]) for message in messages]
    assert shape == [
        ("user-message", ["BEFORE_USER_MARKER"]),
        ("assistant-response", ["BEFORE_ASSISTANT_MARKER"]),
        ("compaction", ["SUMMARY_MARKER of the earlier work"]),
        ("user-message", ["AFTER_USER_MARKER"]),
        ("assistant-response", ["AFTER_ASSISTANT_MARKER"]),
    ], f"Expected the compaction block between the messages before and after the cut. Got: {shape}"
    xml = _ch(home, SESSION_ID)
    assert '<compaction i="3"' in xml and "## Compaction" in xml, f"Expected the shared XML wrapper. Got:\n{xml}"


def test_parse_marks_a_cut_without_a_readable_summary(tmp_path: Path):
    home = _write_home(tmp_path, "")
    messages = json.loads(_ch(home, SESSION_ID, "-f", "json"))
    compactions = [message for message in messages if message["type"] == "compaction"]
    assert [message["content"] for message in compactions] == [[NO_READABLE_SUMMARY]], (
        f"Expected one compaction block that says no readable summary exists. Got: {messages}"
    )
    assert messages.index(compactions[0]) == 2, f"Expected the block at the cut. Got: {messages}"


def test_compaction_hides_with_regular_user_messages(tmp_path: Path):
    home = _write_home(tmp_path, "SUMMARY_MARKER")
    output = _ch(home, SESSION_ID, "--only-assistant")
    assert "SUMMARY_MARKER" not in output, f"Expected --only-assistant to hide the compaction. Got:\n{output}"


def test_search_finds_the_no_readable_summary_text_absent_from_the_file(tmp_path: Path):
    home = _write_home(tmp_path, "")
    for pattern in ("stored no readable summary", "Context compacted", "CONTEXT COMPACTED. CODEX"):
        found = _ch(home, "search", pattern, "--only-id").split()
        assert found == [SESSION_ID], f"Expected search {pattern!r} to find the rendered block. Got: {found}"


def test_search_matches_and_renders_the_compaction(tmp_path: Path):
    home = _write_home(tmp_path, "SUMMARY_MARKER")
    assert _ch(home, "search", "SUMMARY_MARKER", "--only-id").split() == [SESSION_ID]
    output = _ch(home, "search", "SUMMARY_MARKER", "--no-metadata")
    assert "<compaction" in output and "SUMMARY_MARKER" in output, f"Expected the compaction hit rendered. Got:\n{output}"
    full = _ch(home, "search", "AFTER_USER_MARKER", "-f", "--no-metadata")
    assert full.index("BEFORE_ASSISTANT_MARKER") < full.index("<compaction") < full.index("AFTER_USER_MARKER"), (
        f"Expected search -f to show the compaction at the cut. Got:\n{full}"
    )
