<h1 align="center">ch</h1>

<p align="center"><strong>Read your agent sessions back.</strong></p>

<p align="center">Claude Code · Codex · PI · Antigravity — one reader for all four.</p>

<p align="center"><img src="demo.png" alt="ch rendering a session" width="760"></p>

---

Every coding-agent session you run is already on disk: a JSONL transcript of what you asked, what the model thought, which tools it ran, and what it changed. Four tools, four formats, four directories — and all of it written for machines, not for you.

`ch` is the reader. It resolves a session from any of the four tools, renders it for a human or for a pipe, searches across all of them at once, and reshapes them — fork, rename, catalog, delete. One command, `ch`; one mental model.

## What ch does

- **Unifies four providers.** Claude Code, Codex, PI, and Antigravity sessions share one address space. A negative index like `-1` means "the newest session I touched," whichever tool wrote it.
- **Renders for humans and machines.** In a terminal, every turn is a panel with markdown, syntax highlighting, and diffs. Piped, it is plain XML, structured JSON, or bare markdown — built to hand to the next tool or to another model.
- **Finds anything.** Regex with `and`/`or` operators over rendered content, summaries, and titles, streamed newest-first so the first hit appears in well under a second.
- **Reshapes sessions.** `fork` thins a session into a resumable copy; `info` totals its tokens and cost; `rename` and `catalog` make it findable later; `rm` removes it and every sidecar cleanly.

## Quick start

```bash
# Install (Python 3.13+, via uv) from the repository root
uv tool install -e . --force

# Read the session you were just in
ch -1

# ...or any session, by id, title, summary, or a pipe
ch b177e4f8                       # id / filename
ch "patch endpoint"               # title substring
cat session.jsonl | ch            # stdin

# Reveal the layers hidden by default
ch -1 -T                          # thinking
ch -1 -t                          # tool calls and results
ch -1 -A                          # everything

# Search every session at once
ch search 'docker and timeout'

# Hand a session to another model as clean markdown
ch -1 -f raw | pbcopy
```

## Commands

| Command | Purpose |
|---------|---------|
| `ch <session> [slice…]` | Render a session — the default. Slices select messages: `ch -1 "-5:"`. |
| `ch search <pattern>` | Regex search across all sessions, with `and`/`or` and date, directory, and provider filters. |
| `ch fork <session>` | Duplicate a session into a thinner, resumable copy. |
| `ch info <session>` | Durations, per-model token usage, message counts, computed cost. `-f json` for `jq`. |
| `ch rename <session> <name>` | Set a display name (`--auto` to generate one), written in the provider's native format. |
| `ch rm <session>` | Delete a session and its sidecar files, after a preview and a prompt. |
| `ch catalog <session>` | Summarize a session into a `sessions.yaml` catalog. |

## How a session is addressed

`ch` leans on recency because that is how you think about your own work — "the thing I was just doing," not a UUID. Negative indices walk every supported session newest-first and stop at the Nth, and you can scope that walk:

```bash
ch -p codex -1            # newest Codex session
ch -d ~/dev/proj -1       # newest session from this project
ch -ca 1w -1              # newest created in the last week
```

A single token that is not an index is matched as an exact id first, then as a title substring, then as a summary prefix — so the more you remember about a session, the less you have to type.

## Search syntax

A pattern is a regex by default. Add lowercase `and`/`or` and parentheses and it becomes a boolean query, evaluated per session — each term may match in a different message, summary, or the title.

| Pattern | Matches |
|---------|---------|
| `rate limit` | the regex `rate limit`, anywhere |
| `implement.*retry` | a regex |
| `docker and timeout` | sessions containing both terms |
| `deploy and (staging or prod)` | grouped boolean |
| `'"hello world" and foo'` | quote multi-word terms once an operator is present |

The visibility flags carry over: with `-T` off, a match that appears only inside thinking does not count. `-l` lists files, `-f` shows the whole conversation, `-r` prints plain markdown.

## The shape of the problem

This would be a small program if these transcripts were lists of messages. They are not — at least Claude's are not. A Claude session is a tree:

- **Rewinding** to an earlier turn and re-prompting *forks* it. The abandoned attempt stays in the file, interleaved with real history as if it were linear.
- **`/compact`** does not fork, it *cuts* — ending one tree and starting a fresh root, so a compacted file is a forest of context-window eras laid end to end.
- **A background `/fork`** spins its own transcript into a separate file that links back to the parent while nothing links forward.

Read naively, you get dead-ends mixed into live history, one response counted five times, and agent transcripts with no home. `ch` resolves the main thread per era, hides abandoned branches unless you pass `-b`, deduplicates by message id, and splices subagents back onto the timeline. This untangling — not the rendering — is the substance of the tool. [ARCHITECTURE.md](ARCHITECTURE.md) maps it in full.

## Output

| Format | For |
|--------|-----|
| panels | reading in a terminal — the default when stdout is attached |
| `xml` | handing to an LLM — tagged and predictable |
| `json` | programs — typed content blocks; `ch … -f json \| jq` |
| `raw` | dropping into a file or another prompt — just the markdown |

`ch` chooses panels when stdout is a terminal and plain text when it is not, so one command both reads well and pipes well.

## Scope

`ch` discovers sessions from:

- `~/.claude/projects/*/` — Claude Code
- `~/.codex/sessions/**` — Codex
- `~/.pi/agent/sessions/**` — PI
- `~/.gemini/antigravity-cli/brain/*/…` — Antigravity

`info` is currently Claude- and PI-only; the other commands span all four. See [CHANGELOG.md](CHANGELOG.md) for what has landed and [ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit.

## Development

```bash
./tests/run_all.sh        # Python unit tests, plus CLI shell tests
```
