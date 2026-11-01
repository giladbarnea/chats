#!/usr/bin/env python3
"""Pi sessions follow the active path, like Claude: rewound branches need -b/--branches.

Pi appends a `/tree` rewind to the end of the file and points it at an earlier entry,
so the file holds every branch. Pi's leaf is the last entry in the file; the active
path is its `parentId` chain. Everything else is an abandoned branch.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from chats import ConversationFlags, parse_jsonl
from chats.formatting import format_to_xml

PI_SOURCE_PATH = Path.home() / ".pi" / "agent" / "sessions" / "project" / "session.jsonl"
SESSION_ID = "01a19700-0000-7000-8000-000000000001"
CH_EXECUTABLE = Path(sys.executable).with_name("ch")


def _message(entry_id: str, parent_id: str | None, role: str, text: str, minute: int) -> dict:
    return {
        "type": "message",
        "id": entry_id,
        "parentId": parent_id,
        "timestamp": f"2026-11-01T10:{minute:02d}:00.000Z",
        "message": {"role": role, "content": [{"type": "text", "text": text}]},
    }


HEADER = {"type": "session", "version": 3, "id": SESSION_ID, "timestamp": "2026-11-01T10:00:00.000Z", "cwd": "/tmp/project"}

# u2/a2 are a detour from a1 (rewound to a1, then u3). u4 is a detour from a3
# (rewound to a3, then u5). u5 is the last entry, so it is Pi's leaf.
BRANCHED_ENTRIES = [
    HEADER,
    _message("u1", None, "user", "first question", 1),
    _message("a1", "u1", "assistant", "first answer", 2),
    _message("u2", "a1", "user", "ABANDONED attempt one", 3),
    _message("a2", "u2", "assistant", "ABANDONED reply one", 4),
    _message("u3", "a1", "user", "KEPT retry", 5),
    _message("a3", "u3", "assistant", "KEPT reply", 6),
    _message("u4", "a3", "user", "ABANDONED attempt two", 7),
    _message("u5", "a3", "user", "KEPT final question", 8),
]


def _jsonl(entries: list[dict]) -> str:
    return "\n".join(json.dumps(entry) for entry in entries) + "\n"


def _parse(entries: list[dict], show_branches: bool) -> list:
    flags = ConversationFlags(color="never", show_branches=show_branches)
    return parse_jsonl(_jsonl(entries), flags, source_path=PI_SOURCE_PATH)


def test_abandoned_branches_hidden_by_default():
    texts = [message.text for message in _parse(BRANCHED_ENTRIES, show_branches=False)]
    assert texts == ["first question", "first answer", "KEPT retry", "KEPT reply", "KEPT final question"], (
        f"Expected only the active path, in order. Got: {texts}"
    )


def test_branches_flag_shows_and_numbers_each_detour():
    messages = _parse(BRANCHED_ENTRIES, show_branches=True)
    branches = {message.text: message.branch_id for message in messages}
    expected = {
        "first question": None,
        "first answer": None,
        "ABANDONED attempt one": "1",
        "ABANDONED reply one": "1",
        "KEPT retry": None,
        "KEPT reply": None,
        "ABANDONED attempt two": "2",
        "KEPT final question": None,
    }
    assert branches == expected, f"Expected branch ids {expected}, got {branches}"
    xml = format_to_xml(messages, ConversationFlags(color="never", show_branches=True), {})
    assert 'branch="1"' in xml and 'branch="2"' in xml, f"Expected branch attributes in XML:\n{xml}"


# Pi never wrote the entry a3 points to, so the path from the leaf breaks at a3.
BROKEN_CHAIN_ENTRIES = [
    HEADER,
    _message("u1", None, "user", "first question", 1),
    _message("a1", "u1", "assistant", "first answer", 2),
    _message("u2", "a1", "user", "UNPROVABLE detour before the gap", 3),
    _message("u3", "a1", "user", "retry before the gap", 4),
    _message("a3", "never-written", "assistant", "reply after the gap", 5),
    _message("u4", "a3", "user", "ABANDONED after the gap", 6),
    _message("u5", "a3", "user", "KEPT final question", 7),
]


def test_broken_parent_chain_hides_only_detours_off_the_walked_path():
    """A missing parent leaves the path before the gap unprovable, so it all stays.

    Real sessions point at entries Pi never wrote. Treating the gap as a root would
    hide the whole conversation before it.
    """
    texts = [message.text for message in _parse(BROKEN_CHAIN_ENTRIES, show_branches=False)]
    expected = [
        "first question",
        "first answer",
        "UNPROVABLE detour before the gap",
        "retry before the gap",
        "reply after the gap",
        "KEPT final question",
    ]
    assert texts == expected, f"Expected {expected}, got {texts}"


# ── Search path (native launcher) ─────────────────────────────────────────────


def _search(tmp_path: Path, *arguments: str, entries: list[dict] = BRANCHED_ENTRIES) -> subprocess.CompletedProcess[str]:
    home = tmp_path / "home"
    session_path = home / ".pi" / "agent" / "sessions" / "--tmp-project--" / f"2026-11-01T10-00-00-000Z_{SESSION_ID}.jsonl"
    session_path.parent.mkdir(parents=True, exist_ok=True)
    session_path.write_text(_jsonl(entries), encoding="utf-8")
    return subprocess.run(
        [str(CH_EXECUTABLE), "search", *arguments, "--only-id"],
        cwd=Path(__file__).parent.parent,
        env={**os.environ, "HOME": str(home), "TZ": "Asia/Jerusalem"},
        capture_output=True,
        text=True,
        check=False,
    )


def test_search_matches_abandoned_branches_only_with_branches_flag(tmp_path: Path):
    kept = _search(tmp_path, "KEPT reply")
    assert kept.stdout.strip() == SESSION_ID, f"Expected the active path searchable. stdout: {kept.stdout!r}; stderr: {kept.stderr!r}"
    for pattern in ("ABANDONED attempt one", "attempt"):
        hidden = _search(tmp_path, pattern)
        assert hidden.stdout.strip() == "", f"Expected `{pattern}` unsearchable by default. stdout: {hidden.stdout!r}"
        shown = _search(tmp_path, pattern, "--branches")
        assert shown.stdout.strip() == SESSION_ID, f"Expected `{pattern}` searchable with --branches. stdout: {shown.stdout!r}; stderr: {shown.stderr!r}"


def test_search_with_broken_parent_chain_hides_only_detours_off_the_walked_path(tmp_path: Path):
    for pattern, expected in (("first question", SESSION_ID), ("UNPROVABLE detour", SESSION_ID), ("ABANDONED after", "")):
        result = _search(tmp_path, pattern, entries=BROKEN_CHAIN_ENTRIES)
        assert result.stdout.strip() == expected, (
            f"Expected `{pattern}` to print {expected!r} when the parent chain is broken. stdout: {result.stdout!r}; stderr: {result.stderr!r}"
        )
