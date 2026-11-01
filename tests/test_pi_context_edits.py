#!/usr/bin/env python3
"""Pi `context_edit` entries rewrite history, so `ch` shows each branch as its model saw it.

A `context_edit` with `replacement: null` omits its target. A non-null replacement
swaps the target's content and keeps its role. The latest edit wins. An edit applies
only to a target on its own branch: active-path messages use active-path edits, and a
message on an abandoned branch shown with -b uses the edits on that branch.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from chats import ConversationFlags, parse_jsonl

PI_SOURCE_PATH = Path.home() / ".pi" / "agent" / "sessions" / "project" / "session.jsonl"
SESSION_ID = "01a19700-0000-7000-8000-000000000002"
CH_EXECUTABLE = Path(sys.executable).with_name("ch")


def _message(entry_id: str, parent_id: str | None, role: str, text: str, minute: int) -> dict:
    return {
        "type": "message",
        "id": entry_id,
        "parentId": parent_id,
        "timestamp": f"2026-11-01T10:{minute:02d}:00.000Z",
        "message": {"role": role, "content": [{"type": "text", "text": text}]},
    }


def _edit(entry_id: str, parent_id: str, target_id: str, text: str | None, minute: int) -> dict:
    replacement = None if text is None else {"content": [{"type": "text", "text": text}]}
    return {
        "type": "context_edit",
        "id": entry_id,
        "parentId": parent_id,
        "timestamp": f"2026-11-01T10:{minute:02d}:00.000Z",
        "targetId": target_id,
        "replacement": replacement,
    }


# a1 is replaced twice (latest wins); a2 is omitted. u2/a3/e4 is an abandoned
# branch from a2: e4 replaces a3 on its own branch and also edits u1, which the
# active path shares, so that edit must not reach the active path's u1.
ENTRIES = [
    {"type": "session", "version": 3, "id": SESSION_ID, "timestamp": "2026-11-01T10:00:00.000Z", "cwd": "/tmp/project"},
    _message("u1", None, "user", "first question", 1),
    _message("a1", "u1", "assistant", "ORIGINAL long answer", 2),
    _message("u2", "a1", "user", "second question", 3),
    _message("a2", "u2", "assistant", "ORIGINAL failed attempt", 4),
    _message("u3", "a2", "user", "DETOUR question", 5),
    _message("a3", "u3", "assistant", "ORIGINAL detour answer", 6),
    _edit("e4", "a3", "a3", "detour answer as its branch saw it", 7),
    _edit("e5", "e4", "u1", "DETOUR rewrite of the shared question", 8),
    _edit("e1", "a2", "a1", "first replacement", 9),
    _edit("e2", "e1", "a1", "latest replacement", 10),
    _edit("e3", "e2", "a2", None, 11),
    _message("u4", "e3", "user", "final question", 12),
]


def _jsonl(entries: list[dict]) -> str:
    return "\n".join(json.dumps(entry) for entry in entries) + "\n"


def _texts(show_branches: bool) -> list[str]:
    flags = ConversationFlags(color="never", show_branches=show_branches)
    return [message.text for message in parse_jsonl(_jsonl(ENTRIES), flags, source_path=PI_SOURCE_PATH)]


def test_active_path_shows_what_the_model_saw():
    expected = ["first question", "latest replacement", "second question", "final question"]
    assert _texts(show_branches=False) == expected, f"Expected {expected}, got {_texts(show_branches=False)}"


def test_abandoned_branch_uses_its_own_edits_only():
    expected = [
        "first question",
        "latest replacement",
        "second question",
        "DETOUR question",
        "detour answer as its branch saw it",
        "final question",
    ]
    assert _texts(show_branches=True) == expected, f"Expected {expected}, got {_texts(show_branches=True)}"


def _search(tmp_path: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    home = tmp_path / "home"
    session_path = home / ".pi" / "agent" / "sessions" / "--tmp-project--" / f"2026-11-01T10-00-00-000Z_{SESSION_ID}.jsonl"
    session_path.parent.mkdir(parents=True, exist_ok=True)
    session_path.write_text(_jsonl(ENTRIES), encoding="utf-8")
    return subprocess.run(
        [str(CH_EXECUTABLE), "search", *arguments, "--only-id"],
        cwd=Path(__file__).parent.parent,
        env={**os.environ, "HOME": str(home), "TZ": "Asia/Jerusalem"},
        capture_output=True,
        text=True,
        check=False,
    )


def test_search_matches_what_each_branch_saw(tmp_path: Path):
    cases = (
        (("latest replacement",), SESSION_ID),
        (("ORIGINAL",), ""),
        (("ORIGINAL", "--branches"), ""),
        (("detour answer as its branch", "--branches"), SESSION_ID),
        (("DETOUR rewrite",), ""),
        (("DETOUR rewrite", "--branches"), ""),
    )
    for arguments, expected in cases:
        result = _search(tmp_path, *arguments)
        assert result.stdout.strip() == expected, (
            f"Expected `search {' '.join(arguments)}` to print {expected!r}. stdout: {result.stdout!r}; stderr: {result.stderr!r}"
        )
