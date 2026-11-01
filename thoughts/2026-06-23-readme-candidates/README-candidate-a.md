# ch

`ch` reads your AI coding-agent conversation history. Claude Code, Codex, PI, and Antigravity each leave their sessions as JSONL files scattered across your home directory; `ch` turns those files into something you can actually read, search, and pipe — one command, one set of flags, all four tools.

[Install](#install) • [How to use](#how-to-use) • [Search](#search) • [Output formats](#output-formats)

## Highlights

- **One pool** // Claude Code, Codex, PI, and Antigravity sessions share a single address space — resolve any of them by id, by name, or by recency.
- **Readable** // Each turn renders as its own panel with markdown, syntax highlighting, and diffs — or as plain XML, JSON, or raw markdown the moment you pipe it.
- **Searchable** // Regex with `and`/`or` operators across every session, streaming the first hit in well under a second.
- **Honest about the mess** // Rewound branches, compaction seams, and background `/fork` agents get untangled, not flattened.

## Demo

![ch rendering a conversation](demo.png)

## Install

`ch` is a Python 3.13+ package. Clone the repository, then from its root install it with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install -e . --force
```

`ch` is now on your `PATH`. Run `ch --help` for the full flag reference, or read on.

## How to use

### Show me a session

The fastest way in is recency. `-1` is the session you touched most recently across all four tools; `-2` is the one before that.

```bash
ch -1          # newest session, rendered in your terminal
ch -2
```

You can also name a session directly — by its id, its filename, a substring of its current title, or the start of one of its summaries:

```bash
ch b177e4f8-bb24-43e9-8a53-4e064be4457d
ch "patch endpoint"        # case-insensitive title match
ch "Extract PII"           # summary prefix
cat session.jsonl | ch     # or pipe one in
```

Scope recency to one tool or one project with filters that apply to the `-N` selectors:

```bash
ch -p codex -1             # newest Codex session
ch -d ~/dev/proj -1        # newest session whose working directory was this project
```

### Slice it

Positional selectors after the session use Python slice notation. Pass several and they are OR'd together.

```bash
ch -1 "1"          # first message
ch -1 "-1"         # last message
ch -1 "-5:"        # last five
ch -1 "2:5" "-2"   # a range plus the second-to-last
```

### Show more, or less

By default `ch` shows the conversation — user and assistant text, recaps, and compaction summaries. The noisier layers are opt-in:

```bash
ch -1 -T           # thinking
ch -1 -t           # tool calls and results
ch -1 -t Read:o:s  # only Read outputs, shortened
ch -1 -a           # subagent transcripts
ch -1 -A           # everything
```

`-t` takes a small filter language — by name (`Bash`, `!Bash`), direction (`i`/`o`), errors (`e`), and shortening (`s`), combined as `Read:o:s`. [TOOL_SPEC.md](TOOL_SPEC.md) has the full grammar. A tool call renders as a `⏺` header over a colored rail; an `Edit` becomes a unified diff:

![ch rendering an Edit as a unified diff](demo-edit.png)

## Search

`ch search` runs a regex over every session's rendered content, summaries, and title, newest first, and streams each match the moment it is confirmed.

```bash
ch search "rate limit"
ch search "implement.*retry"              # it is a regex
ch search 'docker and (staging or prod)'  # boolean operators
ch search -l "bug fix"                     # just the matching files
ch search -p claude -ca 1w "deploy"        # Claude only, created this week
```

Once a query contains a bare `and` or `or`, multi-word terms must be quoted: `'"hello world" and foo'`. The visibility flags carry over from parse — if thinking is hidden, a hit that only appears inside thinking does not count.

## The other commands

| Command | What it does |
|---------|--------------|
| `ch fork <session>` | Duplicate a session into a thinner, resumable copy — thinking, tools, plans, and sidechains stripped by default, opted back in with the same flags. |
| `ch info <session>` | Per-session statistics: wall and API durations, per-model token usage, message counts, and computed cost. `-f json` for `jq`. |
| `ch rename <session> "title"` | Give a session a memorable name (`--auto` generates one), written back in each provider's native format. |
| `ch rm <session>` | Delete a session and every sidecar file it left behind, after a preview and a confirmation prompt. |
| `ch catalog <session>` | Summarize a session into a `sessions.yaml` catalog. |

## Output formats

In a terminal you get colored panels. Redirect or pipe, and `ch` falls back to plain text built for the next program:

- **`xml`** (default) — each message wrapped in a tagged block, predictable for an LLM to read.
- **`json`** — the structured message model, with typed content blocks rather than XML-in-strings. `ch -1 -f json | jq`.
- **`raw`** — just the markdown, for dropping into a file or another prompt.

That split is the point: the same session is a readable panel for you and a clean document for whatever comes next in the pipe.

## Why it is more than a pretty-printer

A Claude transcript is not a list of messages — it is a tree. Rewinding and re-prompting forks it; `/compact` cuts it into a forest of context-window eras; a background `/fork` spins its own file off to the side. Read the JSONL naively and you get abandoned dead-ends interleaved with real history, the same response counted five times, and agents floating with no anchor.

`ch` resolves the main thread per era, hides abandoned branches unless you ask for them with `-b`, deduplicates responses by message id, and splices subagents back onto the timeline where they belong. That untangling is most of what `ch` is; the rendering is the easy part. [ARCHITECTURE.md](ARCHITECTURE.md) has the full map.

## Development

```bash
./tests/run_all.sh
```

Python unit tests, plus shell tests that exercise the CLI seam end to end.
