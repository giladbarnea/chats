---
last_updated: 2026-11-01T13-55
---

# Changelog

All notable changes to the `conversations` skill.

---
## [2026-11-01] Apply Pi context edits

### Changed

- Pi parse and search apply `context_edit` entries by default. A `null` replacement hides its target, and any other replacement shows its content in place. The latest edit on the target's own branch wins, so `-b` shows each abandoned branch as its model saw it.

---
## [2026-11-01] Follow the active Pi path

### Changed

- Pi parse and search follow the active path, like Claude. Messages on an abandoned `/tree` branch are hidden by default and shown with `-b, --branches`, tagged `branch="N"`. The active path is the `parentId` chain of the last entry in the file. When that chain breaks on a parent the file lacks, only branches off the walked part are hidden.

---
## [2026-11-01] Mark Codex compactions

### Added

- A Codex `compacted` record renders as a `<compaction>` block at the cut, in parse, JSON, colored output and search, like Claude and Pi compactions. Current Codex stores no readable summary, so the block then reads "Context compacted. Codex stored no readable summary." Search finds that text even though the file does not contain it.

---
## [2026-10-30] Drop message model ids

### Removed

- Parse and search no longer read or show a message's model id: no `model=` XML attribute, no `model` JSON field, and no model in colored badges. `ch parse` rejects `model` as unknown message metadata. `ch info` still reports usage by model.

---
## [2026-10-28] Show Pi delegation as each session saw it

### Changed

- Pi `--agents` recursively merges proved teammate and user-side-chat descendants in parse and search. Merged blocks omit inherited copies and retain child/sender identity. Opening a child directly still shows its whole file. Metadata gains `parent_session`, `forked_from`, and `forked_at` when supported by evidence.
- Creation checks exclude inherited dispatch/spawn records and resumption-only receipts. A header-only invocation index avoids repeated sibling scans. Retired `subagents:record` parsing is removed; `--all` still shows its generic custom data.
- A Pi teammate's briefing and follow-ups from `main` render by default as user messages. Peer messages stay agent content under `--agents`.
- `send_main_message`, `get_context_window_usage`, and team calls made inside `codemode` are agent content under `--agents`, like `team_*`.

---
## [2026-10-28] Read Claude delegation as it is recorded now

### Fixed

- Claude teammate `idle_notification` envelopes show delivered result text instead of raw JSON. Bare status pings stay hidden.
- Agent task-notification results remain visible under `--agents` even when the child file is missing. Native origin and dispatch evidence distinguish agent reports from shell-task notices and pasted examples.
- Inside a teammate transcript, the lead's briefing and follow-ups read as user turns, other teammates read as named agents, and the `<teammate-message>` tags are gone from text and search.
- A fork's subagent task is its directive, without Claude Code's `<fork-boilerplate>`. Search no longer matches that boilerplate in every fork.

### Changed

- Claude `Agent`, `SendMessage`, and `ListAgents` calls and results are agent content under `--agents`, like Pi `team_*` tools.
- Parent search now includes recursively merged Claude delegation, including native user background forks and CLI forks with verified Herdr launch receipts. Child sessions remain separately searchable, including orphan sidechains. Opening a fork directly retains its whole history.
- Claude subagent headers carry the `.meta.json` name: `Agent '<name>'`, `Fork '<name>'`. Subagent transcripts report `parent_session`.
- A forked Claude session (`--fork-session`, `/branch`, `/bg`) names its context source as `forked_from`, with `forked_at` when a copied record supplies a timestamp.

---
## [2026-10-28] Show current Codex delegation

### Changed

- All Codex `collaboration` calls and results require `--agents`, including spawn failures. Encrypted arguments show as `[encrypted]`. Delivered agent replies retain their sender independently of saved child transcripts.
- Shared parse/search traversal merges delegated descendants recursively, deduplicates identities, and stops cyclic edges. Codex includes native agent-created forks and CLI forks proved by successful Herdr launch receipts and matching child headers.
- A Codex child shows leader instructions by default. Opening a fork directly keeps its whole history. Only merged child blocks omit copied parent history.
- Codex lineage metadata includes `parent_session`, `forked_from`, and recorded `forked_at`. Unknown CLI-launch provenance is not classified as user-created.
- `<recommended_plugins>` injections no longer appear as user messages. Later instructions in merged blocks use `<subagent-task>`. Obsolete special cases for `close_agent` and `<subagent_notification>` were removed.

---
## [2026-10-26] Budget structure-aware message previews

### Changed

- `--short` and tool-local `:s` now share a strict payload budget per resolved policy within each message. Short values survive, longer values share the remaining room, and middle list items or dictionary fields are omitted when necessary. Numbers, booleans, null, and markers count toward the budget. Tool identity, keys, syntax, and escaping do not.
- Inline omissions use `[…]`, falling back to `…` in tight budgets. Whole-line omissions use a standalone `…` between complete source lines. Single-line values never gain line breaks, and values that fit remain unchanged.
- Global shortening also covers subagent tasks and the first user message. Parse, search, and every output format use the same preview. See [SHORT_SPEC.md](SHORT_SPEC.md).

---
## [2026-10-22] Attribute tool activity to the assistant

### Fixed

- Claude and Pi tool inputs and outputs now belong to Assistant across parse and search output. Mixed Claude records keep human text in a separate User message. Linked skill payloads, hook context, Pi inline skills, and team tool results follow the same rule. Codex already used assistant ownership.
- Tool filters, visibility, and subagent task extraction retain their behavior. Subagent tools keep their Agent wrapper, including assistant ownership through XML/JSON conversion.
- Removed the Bash-only colored-label workaround from 2026-07-12. All tool messages now use the same assistant attribution.

---
## [2026-10-08] Show squashed Pi user-agent results as user messages

### Changed

- A squashed `pi-user-agents` result (`custom_message` with `details.mainContextState: "squashed"`) now renders by default as a plain user message. Its body is the record's `content` as it is: the exchange text the main agent read. Successes and failures render the same way, whatever the record's `display` value. Search finds this text by default.
- `ch` no longer recognizes old-format `pi-user-agents` records: `custom` entries, `joined` custom messages, and the `<user_invocation>`/`<response>` envelope. They stay hidden, and `--all` shows old `custom` entries as generic data.
- Native search no longer exempts Pi files that mention `pi-user-agents` from its raw-byte candidate gate. A squashed result shows its raw `content`, so the gate decides it like any other text.

---
## [2026-10-08] Classify Pi pi-simple-team delegation as agents

### Fixed

- `--agents` showed nothing for sessions that delegate through the pi-simple-team extension. Teammate replies (`custom_message` with `customType: "pi-simple-team"`) now render as agents named after their sender, and `team_*` tool calls and results now show under `--agents` regardless of tool filters. `--tools` alone no longer shows `team_*` tools. Both the Python parse path and the native search path apply the same rule.

---
## [2026-10-05] Gate title and summary resolution with the native byte scan

### Changed

- After an exact-id miss, title and summary resolution now runs the existing parallel Rust JSON-string gate first. Files that cannot contain a plain ASCII query are skipped before the per-file facet scan.
- Matching semantics stay the same. Files with JSON escapes, casefold-risk characters, or invalid UTF-8 still reach the full scan, and non-ASCII or quote/backslash queries skip the gate.
- On the live 5.4k-file, 10.7 GB pool, resolving a session by its title dropped from about 17s to about 4s.

---
## [2026-09-22] Classify Claude peer-session messages as agents

### Fixed

- A message another Claude Code session sent to this one (`Another Claude session sent a message:` wrapping `<teammate-message>` or `<cross-session-message>` blocks) rendered as a regular user message. Each relayed block is now an `<agent>` named after its sender, hidden unless `--agents`, in both the Python parse path and the native search path. The relay prefix, tags, and permission trailer no longer render.

---
## [2026-08-20] Preserve case-sensitive native candidate parity

### Fixed

- Case-sensitive ASCII literal searches now defer to semantic confirmation for JSON Unicode escapes, generated content, and default joined Pi agents. These cases previously caused silent false negatives when the visible rendered text was absent from raw file bytes.
- Raw escape and normalization evidence no longer depends on the selected case mode. The generated-content eligibility gate now follows the same conservative rule in both modes.

---
## [2026-08-20] Sharpen native case-insensitive candidate scanning

### Changed

- Default, unshortened case-insensitive ASCII searches now continue through valid Unicode that cannot create an ASCII match under Python 3.14. The native scan defers on the 20 casefold or regex risk scalars, invalid UTF-8, JSON Unicode escapes, and default joined-Pi agent evidence.
- Non-default generated-content modes still bypass native rejection. The redundant decoded-content candidate gate is gone, leaving `SessionScan` and rendered regex matching as the sole semantic confirmation.

---
## [2026-08-20] Move raw ASCII search candidate scanning to Rust

### Changed

- Plain ASCII literal searches now scan candidate file bytes through the existing PyO3 extension before full decoding and semantic confirmation.
- Case-sensitive scans continue across valid non-ASCII UTF-8 instead of forcing a full decoded read. Invalid UTF-8 and case-insensitive Unicode still defer to Python, which keeps query, matching, and rendering semantics.

---
## [2026-08-20] Move resolution-facet file scanning to Rust

### Changed

- Title and summary fallback resolution now reads session files through the existing PyO3 extension. Rust owns bounded forward file I/O, universal newline framing, UTF-8 validation, and raw facet-marker filtering.
- Python keeps its existing JSON and provider-title semantics, title-before-summary precedence, ambiguity handling, and `extract_resolution_facets_from_jsonl()` interface. The production Python forward file loop is gone.

---
## [2026-08-20] Move native session inventory to Rust

### Changed

- Unified Claude, Codex, and Pi session discovery now runs once in the existing PyO3 extension. Rust supplies byte-preserving paths, canonical provider labels, and mtimes while the public Python `Path` and `SessionPool` interfaces stay unchanged.
- The discovery path preserves the existing provider order, Python path-component sorting, sidechain modes, symlink rules, external Python first-entry provider detection, stable mtime ties, and stat fallback.
- On the live 4.8k-session pool, the `SessionPool.discover(False)` last-five median improved by 53.5%. Repeated exact-launcher warm measurements improved date-filtered search by 17.6%, with no material control regression. Cold filesystem I/O remains variable.

---
## [2026-08-19] Move backward last-timestamp scanning to Rust

### Changed

- Pool-wide last-timestamp probes now use a linear backward file scanner in the existing ABI3 PyO3 extension. Python keeps its JSON, datetime, and filesystem-fallback behavior, so recent selectors, date filters, metadata, CLI arguments, and output stay unchanged.
- The scanner no longer repeatedly copies multi-megabyte final JSONL lines. Repeated real-launcher measurements improved date-filtered search by about 31% and recent date-filtered lookup by about 49% to 51%.

---
## [2026-08-19] Move native provider-path classification to Rust

### Changed

- Native Codex, Pi, and Claude storage paths now classify through one PyO3 extension. The Python adapter registry keeps external first-entry detection but no longer contains native path matchers.
- Source, editable, wheel, and source-distribution builds now use Maturin for the mixed Python and Rust package. PyO3 targets the Python 3.14 stable ABI, matching the package’s Python 3.14-only runtime. The `ch` command and provider behavior stay unchanged.

---
## [2026-08-18] Normalize current Pi and Codex tool envelopes

### Fixed

- Current Pi `read.arguments.path` now normalizes to canonical `Read.file_path`, so plain XML and Rich output both show the target path.
- Current Codex `custom_tool_call` JavaScript envelopes now expose inner `exec_command` and `apply_patch` calls through the canonical Bash and Patch schemas. One outer call can contain one or several same-kind inner calls; unknown inner tools keep generic rendering.
- Codex `input_text` and `output_text` result blocks now normalize to canonical `text`, restoring paired tool output bodies without changing older direct-call records.

---
## [2026-08-16] Split Pi inline-skill expansions into Skill tool messages

### Added

- A Pi user message whose text starts with expanded `<skill ...>...</skill>` blocks now splits: each leading block becomes its own synthetic message carrying a `Skill` tool pair (`tool_use` with `skill`/`location` input plus `tool_result` with the skill body, sharing one deterministic id), and the typed remainder stays the visible user message. Stacked sibling blocks split into separate Skill messages in order; a skill-only message leaves no user message behind. Skill messages are hidden by default and obey the shared tool policy (`-t`, `-t Skill`, `-t Skill:i`/`:o`, `-t !Skill`).
- The splitter peels blocks from the front with a per-block depth counter and stops at the first non-skill text. A `<skill` tag that is not the first non-whitespace text, an unclosed leading tag, and pasted transcripts with unbalanced literal `<skill` tags after the typed text all stay verbatim user text — the tail is never scanned for tags.

### Changed

- `Skill` tool inputs now render through a shared tool schema (`skill`, `location`, `args` as tag attributes) instead of the fenced-JSON unknown-tool fallback. This also applies to Claude `Skill` calls; the static round-trip fixtures were regenerated for the new rendering.

---
## [2026-08-16] Match tool filters by user-facing names

### Fixed

- Tool result filters now prefer explicit parsed names and use the tool ID map only when a result lacks a name.
- Known provider-native and canonical names now match symmetrically, including current Codex command names.
- PI derives result names from `toolName`.

---
## [2026-08-09] Show joined Pi user-agent messages by default

### Changed

- Pi `pi-user-agents` `custom_message` records now appear without `--agents` or `--tools` when `details.mainContextState` is exactly `joined`. Other `custom_message` records remain hidden.

---
## [2026-08-09] Restore uppercase-only search operators

### Changed

- `ch search` now recognizes only exact uppercase `AND`, `OR`, and `NOT` tokens as boolean operators. Lowercase and mixed-case words remain part of one regex pattern.

---
## [2026-08-05] Detect external Codex and PI sessions by header

### Changed

- JSONL provider selection now checks native paths first, then exact first-object signatures for Codex (`type: "session_meta"`) and PI (`type: "session"` with an integer `version`).
- Unknown external JSONL now exits with an error instead of falling through to the Claude adapter. Claude remains path-recognized because its first object is not stable.

---
## [2026-08-04] Align progressive short limits with equals syntax

### Changed

- Progressive final limits now use `p=N` or `progressive=N`, matching the existing `--short=N` and tool-local `s=N` assignment style.
- The former `N:P` and `P:N` colon forms are now invalid.

---
## [2026-08-03] Add progressive shortening

### Added

- Global `--short` and tool-local `:s` / `:short` values now share one short-spec grammar: fixed `N`, progressive `p` / `progressive`, or either `N:P` order, with `N >= 8`.
- Progressive policies share one visible-message union sequence. Each policy ramps from 8 to its own final limit, while every string leaf keeps an independent limit across XML, JSON, raw, Rich, and search rendering.

### Changed

- Parse assigns progressive positions after message slicing. Search assigns them before match filtering, so matches-only and full output preserve the same session positions.
- Bare shortening remains fixed at 500. Bare local short modifiers inherit the complete global policy, and detached `-s 7` / `-s 32:64` parse forms retain their legacy selector behavior.

---
## [2026-08-02] Add Pi custom-message support

### Added

- Pi `type: "custom"` records stay hidden by default and render under `--all` without assuming a `data` schema. `subagent-notification` and `display: false` duplicates stay hidden.
- `--agents` now renders Pi `pi-user-agents` and `subagents:record` records through the shared agent view across plain, JSON, raw, colored, and search output.
- User-agent metadata comes from `details`; success text comes from the native `<response>` element, while failures require `details.ok is False`, use `details.task` and `details.error`, and retain Bash error presentation without `--tools`.

---
## [2026-07-22] Add explicit search case modes

### Added

- `ch search` now accepts mutually exclusive `-s, --case-sensitive` and `-i, --case-insensitive` flags. Search remains case-insensitive by default; the selected mode applies consistently to plain literals, regexes, boolean-query terms, summaries, current titles, rendered messages, candidate prefilters, and match highlighting.

### Changed

- Search-mode `-s` now means case-sensitive matching. Search output shortening remains available through `--short`; default parse mode keeps its existing `-s, --short` spelling.

---
## [2026-07-17] Add structured JSON and Markdown round trips

### Added

- `ch parse <json-file>` consumes the JSON array from `ch <session> [visibility args] -f json` and writes the byte-exact plain XML-tagged Markdown body produced by the same source command without `-f json`. Tool visibility and shortening, plus merged agents, are already baked into the JSON; the inverse path performs no provider discovery or session lookup and emits no session frontmatter.
- `ch parse -f json <xml-file>` performs the opposite conversion. Both directions also accept stdin, and both `JSON → XML → JSON` and `XML → JSON → XML` stabilize byte-for-byte after the XML representation's inherent losses are canonicalized.
- XML-to-JSON preserves every field the XML transport represents without pretending to recover omitted native detail: minute-precision dates become local ISO timestamps, tool IDs remain shortened, attributes remain strings, omitted tool fields stay omitted, and rendered tool outputs become strings.
- Structured message JSON now carries the raw timestamp and optional agent name needed to preserve `date=` and agent identity metadata. Ambiguous tool-input dictionaries use an explicit `input` wrapper so serialization remains reversible.
- Multiple adjacent text values in structured JSON collapse with the formatter's paragraph separator; text split around a typed block fails clearly because the bucketed `Message` model cannot preserve that order.
- Malformed JSON roots, message objects, typed content blocks, tool structures, and noncanonical XML fail with clear contextual errors rather than producing partial output.
- Static round-trip fixtures cover Claude, PI, and Codex across bare, tools, shortened tools, agents, and tools-plus-agents configurations—a 3×5 matrix using 15 distinct real session IDs in both conversion directions.

---
## [2026-07-15] Add `NOT` search operator

### Added

- `ch search` patterns now support case-insensitive `NOT` for excluding sessions matching a term: `'docker NOT timeout'`, `'"hello world" NOT goodbye NOT earth'`. The first term is a positive match requirement; each `NOT term` excludes sessions where that term appears in any visible facet (messages, summaries, current title). Multiple `NOT` terms are ANDed.
- `NOT` cannot be mixed with `AND`/`OR` in the same query (exits with code 2 and a clear error). Parentheses are not supported with `NOT` queries.
- Candidate prefilters treat `NOT` conservatively: negated terms never cause early file rejection, preserving the existing prefilter soundness guarantee.

---
## [2026-07-12] Make boolean search operators case-insensitive

### Changed

- `ch search` now recognizes `and` and `or` without regard to letter case, so `AND`, `OR`, and mixed-case variants use the same boolean query semantics as lowercase operators.

---
## [2026-07-12] Keep piped parse output content-only

### Changed

- Plain XML parse output now sends optional session metadata frontmatter to stderr, leaving stdout as conversation content only. Automatic no-color output while piping renders that metadata dimly on an interactive stderr; explicit `--color=never` stays ANSI-free. `--only-metadata` remains a metadata-only stdout mode.

---
## [2026-07-12] Label Bash result panels as Bash

### Changed

- Colored parse and search views now label user-role messages containing only Bash tool results as `Bash` instead of `User`, with an inner `⎿ output` marker instead of the redundant `⎿ Bash`. Mixed messages containing genuine user text, results from other tools, and the provider-native XML/JSON roles remain unchanged.

---
## [2026-07-09] Represent hook additional-context as a tool

### Added

- Claude hook additional-context (top-level `type: "attachment"` entries with `attachment.type == "hook_additional_context"`, injected by `UserPromptSubmit`, `SessionStart`, `Pre`/`PostToolUse`, ... hooks) now classifies as a synthetic `AdditionalContext` tool: hidden by default, shown with `-t`, and name-filterable (`-t AdditionalContext`, `-t !AdditionalContext`). The `hookName` renders as a `<tool-input name="AdditionalContext" hook_name="...">` attribute and the injected text as the body. It obeys the shared tool policy across parse, JSON, and search; `-t`/`-t:s` keeps and shortens it.

---
## [2026-07-04] Classify Claude skill payloads as tool outputs

### Fixed

- Claude `isMeta=true` text payloads linked to a source tool via `sourceToolUseID` now classify as tool outputs for that source tool instead of regular user text. Skill payloads therefore obey tool direction/name filters: `-t:i` hides the loaded skill body, while `-t:o` or `-t Skill:o` shows it as `<tool-output name="Skill" ...>`.

---
## [2026-07-04] Add explicit short limits to tool specs

### Added

- Tool short modifiers now accept attached numeric limits, such as `-t Bash:s=10`, `-t s=80`, and `-t Read:o:short=120`. Bare `:s` uses the current global short default, while explicit tool-local values override it by specificity: for example, `--short=20 -t:s=10 -t:Bash:s=30` shortens regular text to 20, non-Bash tools to 10, and Bash tools to 30.

---
## [2026-07-02] Rename the `rename` command to `name`

### Changed

- The `rename` command is now `name`: invoke it as `ch name <session> "New Title"` or `ch name <session> --auto`. The command function `cmd_rename` is now `cmd_name`, its module `commands/rename.py` is now `commands/name.py`, and the provider write-path builders (`build_rename_entries` and the per-provider `_build_*_rename_entries`) are now `build_name_entries` / `_build_*_name_entries`. The rendered `<session-rename>` block and the Claude-native `/rename` history record are intentionally unchanged: the former names the rename event in parsed output, and the latter mirrors Claude Code's own `/rename` slash command so Claude still recognizes the retitle.

---
## [2026-06-29] Add search role-only filters

### Added

- `ch search --only-user` and `ch search --only-assistant` now expose the existing role-selection pipeline on the CLI. They narrow regular message matches and rendered matching messages, while session summaries and the latest current title remain searchable facets. Like parse mode, these `--only-*` flags override contradictory extras (`--thinking`, `--tools`, `--agents`, `--plans`, `--all`) with a warning.

---
## [2026-06-28] Rename the shortening limit from "width" to "max_chars"

### Changed

- The `--short` limit is a maximum character count, not a display column width and not a total-object budget, so the misleading `width` name is gone. The shortening primitives now share one parameter name `max_chars` (`shorten_data` and `truncate_middle`), `ConversationFlags.shorten_width` is now `shorten_max_chars`, and the CLI helpers (`_resolve_short_max_chars`, `_is_valid_short_max_chars_token`) follow suit. The `--short` help text now reads "optional: max characters". Genuine display widths (`elide_to_width`, console/panel widths) are untouched. `shorten_data`'s docstring now states the limit is applied per string leaf and does not bound the object's total size.

---
## [2026-06-28] Shorten tools at the source, like every other payload

### Changed

- `--short`/`:s` now shortens a tool by truncating its raw dict once (via `shorten_data` in the new `Message._iter_visible_tools`), before `tool_to_parts`/`tool_to_json` build any view from it. Previously the parts path shortened three already-built representations separately — the fenced `content` string plus the raw `output_text` and `input_data` that the colored renderer reads — which is the duplication that let a recent regression leak full Read/Edit payloads in `--color=always` (only `content` was being truncated). With one shortening point at the source, no representation can drift out of sync, and the two tool paths (`_append_tool_parts`, `_visible_tool_json_content`) now share one visibility-and-shorten loop.
- Observable shift, by design: a shortened tool body now budgets the *payload* to the width and lets the code-fence scaffolding sit outside it, so a 500-width Bash body is `` ``` `` + 500 chars + `` ``` `` rather than 500 chars total. This drops the old "fence counts toward the budget" behavior, which was an artifact of truncating the already-wrapped string. Tools now match how `text`, `thinking`, and `plan` were already shortened — the payload to width, wrappers outside it — so there is a single shortening rule across the whole renderer. `test_short_modifier.py` and `test_tool_filter.py` were updated to assert the payload length inside the fence; the unshortened golden XML reference is unchanged.

---
## [2026-06-28] Message role colors get a coherent palette

### Changed

- The per-message role hues are now drawn from one named palette in `theme.py` (borrowed from the One Atom Dark theme) instead of eight ad-hoc hexes that crowded the blue–purple range. Each role group gets a well-separated hue: user blue, assistant magenta, agent cyan, recap green, compaction amber, session-rename red. The three `user-*` tags still share blue, since they are one actor.
- Role badge chips switched from white to dark ink text so they stay legible on the lighter pastel backgrounds.
- The message-body styles (`tool.call`, `tool.error`, `diff.add`, `diff.remove`) now reference the same palette, folding two near-identical reds (`#e06c75` and `#e27881`) into one.

---
## [2026-06-27] Negative recent indices use transcript recency

### Changed

- Recent negative selectors (`ch -1`, `ch -2`, and filtered variants such as `ch -d DIR -1`) now order candidates by the last timestamp inside each JSONL transcript instead of filesystem mtime. Files without a readable in-band timestamp keep the existing filesystem-mtime fallback, and provider/dir/date filters still use the cheap probe path rather than full metadata loading.

---
## [2026-06-24] Worst-case performance fast paths

### Changed

- `ch` now avoids global session resolution for explicit JSONL/raw stdin or pasted content, while preserving one-line piped session-id resolution. `ch <session> -ll` resolves and prints the display id without reading/parsing the session body.
- Canonical UUID misses now stop after exact-id lookup instead of scanning title/summary facets across the pool. Title/summary fallback resolution now JSON-parses only raw lines that can carry summaries or current-title records.
- Plain ASCII literal searches use a chunked byte candidate gate before full text reads; non-ASCII, regex-shaped, and render-dependent searches still fall back. Survivors always pass the existing semantic confirmation path, so raw-byte hits do not bypass visibility rules.
- `ch search . -ll` has a narrow projection fast path for default visibility only. It streams ids without metadata loading or `SessionScan` on eligible files, falls back for branchable/uncertain files, and mirrors hidden protocol/tool/thinking/task-notification behavior. On the local ~2.3k-file pool this reduced `search . -ll` from ~7.5–8s to ~3.5s; literal no-hit search is ~1.35s, UUID miss ~0.63s, and 35MB stdin parse ~0.48s.

---
## [2026-06-22] `ch info --format json`

### Added

- `ch info <session> -f json` (alongside the default `-f text`) prints the same statistics as a flat, snake-cased JSON document for piping into `jq`. Root keys: `name`, `file`, `id`, `total_duration_api`, `total_duration_wall` (humanized strings, or `null` when absent), `model`, `usage_by_model` (per model → a CostStats), `messages` (`user`, `assistant`, `tool_calls`, `tool_results`, `total`), and `tokens` (a CostStats). A CostStats is `{input, output, cache_read, cache_write, total, cost}`, so the session total cost is `tokens.cost` and each model's cost is its own entry's `cost`.
- A `model` field reports the dominant model by total token usage. The text report adds a humanized `Model:` line between the wall duration and the usage breakdown (`claude-opus-4-8` → `Claude Opus 4.8`), dropping any provider prefix and date/`@` stamp.
- The aggregated `SessionInfo` is the single typed source of truth: the text report reads it directly, and `session_info_as_dict` is the lone serialization boundary that projects it to JSON primitives. JSON durations are numeric seconds (the lower-level form the report humanizes), rather than pre-humanized strings.

### Changed

- The text report's cost moved into the `Tokens` block as a single `Cost: <total>` line (under `Total:`), replacing the standalone `Cost` section with its redundant `Total:` sub-line. In JSON the total cost is `tokens.cost`; there is no separate root `cost` key.

---
## [2026-06-21] Add `info` command for per-session statistics (Claude and PI)

### Added

- `ch info <session>` aggregates and prints one session's statistics: name, file, id, wall-clock and API durations, per-model token usage with cost, message counts (user, assistant, tool calls, tool results), aggregate token totals, and total cost. It resolves a session the same way parse does (id, name, recent negative index, or file path) and is currently scoped to Claude and PI; a Codex session is rejected with a clear error rather than producing a half-filled report. Logic lives in `chats.commands.info`.
- Wall-clock duration is the span between the first and last in-band timestamps. API duration is shown only when real generation-time data exists — for Claude that is the sum of `system`/`turn_duration` `durationMs` entries (emitted only by recent CLI versions); PI records none, so the line is omitted rather than inferred from timestamp gaps.
- Token usage is grouped by the per-message model, so a session that switched models mid-stream reports each model separately. Claude writes one API response across several JSONL lines that repeat the same `message.id` and `usage`, so usage and the assistant-message count are deduplicated by `message.id`; `<synthetic>` placeholder and API-error lines are excluded. Tool calls are counted by distinct `tool_use` block id and tool results by distinct `tool_result` `tool_use_id`, so the split-line layout never double-counts.
- Where the file states a value, `info` reads it rather than recomputing: PI's per-message `totalTokens` is summed for the token total (Claude has no such field, so there it is the sum of the four categories), and cost comes straight from PI's stored `usage.cost.total`. Claude stores no cost, so it is computed from a per-model price table (cache reads at 0.1x input) that tolerates bare and date-stamped model ids. Cache writes are priced per TTL bucket from the `cache_creation` breakdown Claude records — `ephemeral_1h_input_tokens` at 2x input and `ephemeral_5m_input_tokens` at 1.25x — which matches Claude Code's 1-hour-cache billing; absent the breakdown the aggregate write count falls back to the 5-minute rate.
- The aggregate token total and the message total both include every category — cache-write tokens are part of the token total, and tool results count toward the message total while tool calls (which live inside assistant messages) are reported separately.

---
## [2026-06-21] Capture user-initiated `/fork` subagents under `--agents`

### Added

- `-a, --agents` now also splices user-initiated `/fork` transcripts into the timeline, not just agent-initiated `Task` subagents. A `/fork` is a detached sidechain: the main session keeps only the `/fork` command and the returning `<task-notification>`, while the fork's transcript lives in `subagents/agent-{slug}-{taskId}.jsonl` whose leading `fork-context-ref` links back to the parent via `parentSessionId` (no in-thread `Task` anchor). Discovery previously matched a subagent file by its first line's `sessionId`, which a fork's `fork-context-ref` header lacks, so every fork was silently dropped; `chats.commands.resolve.find_agent_files_for_session` now also matches `fork-context-ref.parentSessionId`.
- A fork is labelled `Fork` (its `## Fork` header and colored badge) to set it apart from agent-initiated `Task` subagents, which stay `Agent`. The distinction is also machine-readable: a fork carries `subagent_type="fork"` (read from its `.meta.json` `agentType`), already surfaced as an XML/JSON attribute on the `<agent>` block.

---
## [2026-06-21] Detect and gate off-main-branch (rewound) Claude messages

### Added

- A Claude transcript is a tree, not a line: rewinding to an earlier point and re-prompting forks it, leaving the abandoned attempt interleaved in file order as if it were linear history. `ch` now detects these abandoned branches and omits them by default, so a printed conversation follows only the main thread. The new `-b, --branches` flag includes them, each tagged with a `branch="N"` attribute (`-f json`: a `branch` key) and a `⑂N` chip in colored output. It is its own flag, deliberately independent of `-t, --tools`.
- The branch id groups a detour by its *head* — the first message that left the main line — so all messages from one rewind share an id while separate rewinds from the same fork point stay distinct.
- The main thread is resolved per era. Real eras are the session start and each `/compact` boundary (a boundary is a fresh `parentUuid: null` root, making a compacted file a forest); a rewind to the *first* message — a second null-parent user root — is an abandoned detour, recognized across compaction via the boundary's `logicalParentUuid`. Within an era the active branch is picked by the latest `last-prompt` `leafUuid` and then followed *down* to its tip and up to the root (longest continuation when no leaf is recorded), so the reply below the recorded leaf stays on the main thread; the leaf is preferred over subtree depth because the active branch can be shorter than an abandoned one. Compaction seams are never treated as branches, and resolution is iterative to stay safe on very deep threads. Claude only; the logic lives in `chats.parsing._resolve_branch_map`.

### Fixed

- A transcript snippet whose head is truncated has no `parentUuid: null` root; the resolver now treats a parent absent from the file as an era root, so partial logs are not wholly mislabeled as off-branch.

---
## [2026-06-21] Render Claude compaction summaries as Compaction blocks

### Added

- Claude `type: "user"` entries flagged `isCompactSummary: true` (the summary injected when a conversation is continued past its context limit) now render as a `<compaction>` block with a `## Compaction` header, shown by default like `<recap>` rather than as a regular `<user-message>`. In colored output the block gets its own fuchsia hue (`#a21caf`) and a "Compaction" badge; `-f json` emits `type: "compaction"`.

---
## [2026-06-18] Redesign the colored view as tag-free panels

### Changed

- Colored output (`--color=auto`/`always`) no longer wraps messages in XML tags. Parse renders each message as its own rounded panel titled with a colored role badge (role hue, index, model); `ch search` renders each matching conversation as one panel whose border hue cycles per conversation. The XML tags remain only in plain output (`--color=never`, `-f raw`) — the form meant for piping to tools or LLMs (`-f json` is structured separately and unaffected).
- Inside a message, thinking renders under a `✻ thinking` marker, subagent tasks under `✻ subagent task`, and tools as tag-free `⏺` call / `⎿` result headers over a colored left rail. Edit calls render as a unified diff and a Read result is syntax-highlighted by file extension; other tools fall back to fenced markdown.
- Internal cleanup: removed the dead `render_messages_with_rich` path and unified the duplicate header builders into one badge, dropped the unused `ContentBlockInfo.rich_style` field, deduped the search match-count behind one helper and `SearchHit.match_count`, and stored role hues bare so the panel border no longer re-parses a composite style string.

### Fixed

- Colored output silently dropped message text containing attributed XML-like tags (e.g. `<div class="box">`): Rich's Markdown treated them as unknown HTML and stripped them. Such tags are now escaped before rendering so they survive literally (bare tags like `<thinking>` were already handled, attributed ones were not).

---
## [2026-06-16] Stream search results to the terminal as they are found

### Changed

- `ch search` now displays each matching session the moment it is confirmed instead of scanning the whole pool, sorting, then paging. On a ~1900-file pool, the first result appears in well under a second (e.g. ~0.76s) rather than after the full ~9–13s scan, making a bare `ch search <pattern>` usable again.
- Paged, colored output streams through `less -r` via a new `StreamingPager`: `less` is spawned up front and each hit's Rich-rendered ANSI is written and flushed as it is produced (instead of Rich's `Console.pager()`, which buffers everything until the scan finishes). Quitting `less` early stops the search and tears down cleanly, mirroring `UnicodeSafePager`'s SIGPIPE handling.
- Display order is now scan order — newest first by filesystem mtime — rather than a post-scan re-sort by in-band (semantic) modified time. This matches the precedent already set by recent-index resolution and is what enables streaming; the two orderings are near-identical in practice (they differ only for artifacts like forks whose file mtime and last in-band timestamp diverge).
- The colored `ch search -l` list view streams its rows; its `N sessions · newest first` line now prints as a trailing summary (the count is only known once scanning finishes), and per-row provider labels are decided from whether the searched candidate pool spans multiple providers rather than from the providers among the final hits.
- `ch search -r/--raw` stays buffered: its single-visible-message special case needs every hit up front.

---
## [2026-06-12] Classify Claude background-task notifications as the TaskNotification tool

### Changed

- Claude `type: "user"` entries carrying a `<task-notification>...</task-notification>` payload (emitted when a background `Agent` task finishes) no longer render as regular user messages. They now parse into a synthetic `tool_use` named `TaskNotification`: hidden by default, shown with `-t`, and filterable by name like any tool (`-t TaskNotification`, `-t !TaskNotification`).
- Three fields become `<tool-input>` XML attributes — the shortened `tool_use_id` (which links back to the originating `Agent` dispatch), `status`, and `summary` — and the `result` markdown becomes the tool body. Double quotes embedded in attribute values are downgraded to single quotes rather than escaped. JSON output exposes the same fields on a typed `tool-input` block.

---
## [2026-06-11] Prefix auto-generated rename titles with session date and cwd

### Changed

- `ch rename --auto` titles are now assembled programmatically as `MM-DD <cwd name> <generated phrase>` (date from the first message's in-band timestamp, falling back to file birth time), e.g. `06-11 chats fix flaky tests`. The LLM prompt only generates the phrase and is oblivious to both date and cwd. Explicit renames are unaffected; `--dry-run` prints the full title.

---
## [2026-06-10] Add boolean `and`/`or` search operators

### Added

- `ch search` patterns now support lowercase `and`/`or` operators with parentheses, e.g. `'docker and timeout'`, `'deploy and (staging or prod)'`. `and` binds tighter than `or`.
- Terms are evaluated session-wide: `and` terms may match in different messages, summaries, or the current title. Displayed matches are the union of messages matching any term.
- Multi-word or regex-shaped terms must be quoted once an operator is present (`'"hello world" and foo'`); malformed boolean queries exit with code 2 and a quoting hint.
- Patterns without a bare lowercase `and`/`or` token keep single-regex semantics, so `hello world`, `deploy-(prod|staging)`, and `black AND white` behave as before.
- New `search_query` module owns tokenizing, parsing, and per-term regex/literal compilation; the candidate prefilter now evaluates the same boolean tree over per-term raw-content plausibility with a lazily casefolded haystack.

---
## [2026-05-31] Add `rename -n/--dry-run`

### Added

- `ch rename -n/--dry-run` now prints the resolved or generated title to stdout without mutating the session JSONL or Claude history.
- Dry-run still performs `--auto` title generation, so `ch rename -n <session> --auto` previews the real LLM result rather than a shortcut.

---
## [2026-05-16] Add `search -r/--raw` plain-markdown output

### Added

- `ch search -r/--raw` now mirrors parse raw formatting on the display path.
- Raw search implies `--no-metadata`, `--color never`, and `--no-paging`.
- If raw search would render exactly one visible message, it prints only that message content.
- Otherwise, raw search renders each matching session as plain markdown with a setext `Session <id>` heading, parse-style message bodies, and a single `---` separator between sessions.

---
## [2026-05-12] Fix PI adapter false negative for tool errors with `details.error`

### Fixed

- PI `toolResult` messages whose `.isError` is `false` but `.details.error` is present were not recognized as errors. The adapter now checks both signals.
- Added 4 regression tests covering the 2×2 matrix of `isError`={true,false} × `details.error`={present,absent}.

---
## [2026-05-12] Make `-f json` emit fully structured message data

### Changed

- JSON output now mirrors the structured message model instead of serializing XML-like wrappers into string content.
- Each visible message now emits its wrapper tag as `type`, keeps wrapper metadata like `original_index`, `model`, `agent_id`, and `sourceToolUserId` as fields, and exposes `content` as an ordered array.
- Thinking/tool blocks now become typed JSON objects (`thinking`, `tool-input`, `tool-output`) whose string values are the original content values rather than injected XML tags or fenced pseudo-markup.
- Added cross-provider regression fixtures/tests covering Claude, PI, and Codex JSON output for plain text, thinking, and tool visibility.

---
## [2026-05-10] Collapse recent-index resolution onto stat-mtime + cheap predicates

### Changed

- `_resolve_recent_conversation_file()` now walks candidates newest-first by `stat().st_mtime` and applies `PoolFilter.passes_path_for_index` (cwd) and `passes_path_for_date` (mtime/ctime) per file, short-circuiting at the Nth match.
- Removed the eager `_build_conversation_metadata()` slow path and its `_order_metadata_by_modified_time` helper; full `ConversationMetadata` is now built only for the resolved winner (during display), never for the candidate pool.
- Trade-off: "newest" is always filesystem mtime, not in-band semantic mtime. Extends the May 4 dir-only choice to all index-resolution filter combos.
- Real-world impact on a ~1500-file pool: `ch -1 -ma 4h` drops from ~1.13s to ~0.55s.

---
## [2026-05-10] Skip full read+parse when search dir filter rejects a candidate

### Changed

- `cmd_search` now applies `PoolFilter.passes_path_for_index` as a cheap streaming cwd probe before reading and parsing each candidate, mirroring the existing date pre-skip.
- `ch search ... -d DIR` no longer pays a full `read_text` + `SessionScan` for non-matching directories; the dir check happens once, at the top of `_search_hit_for_file`.
- Real-world impact on a ~1500-file pool: `ch search . -l -d .` drops from ~4.2s to ~1.45s. The remaining ~750ms is dominated by `SessionPool.discover` startup and full-parse of the matching files; further wins would require a `--list`-aware fast path inside `_search_conversation_content`.

---
## [2026-05-10] Probe only the timestamp each date filter actually needs

### Changed

- `--mafter` filtering now probes only the last in-band timestamp for rejected files; `--cafter` filtering probes only the first.
- New `PoolFilter.passes_path_for_date(path)` consolidates the per-path date check into one cheap predicate that streams only the relevant end of the JSONL file.
- `_load_conversation_metadata` now delegates timestamp probing (with stat fallback) to two cohesive helpers, `parsing.get_jsonl_first_timestamp` and `parsing.get_jsonl_last_timestamp`.
- Real-world impact on a ~1500-file pool: `ch search . -ma 4h --list` drops from ~0.8s to ~0.55s.

---
## [2026-05-09] Speed up date-filtered search

### Changed

- `ch search ... -ma DATE` and `ch search ... -ca DATE` now reject candidate sessions outside the date window before reading or parsing their JSONL content.
- Per-file timestamp metadata is probed only when a date filter is active, preserving the no-date-filter fast path that already skipped metadata for unrelated nonmatches.
- Real-world impact on a ~1500-file pool: `ch search . -ma 4h --list` drops from ~4.4s to ~0.8s.

---
## [2026-05-08] Resolve sessions by current name and ignore historical titles

### Changed

- Parse/rename-style session resolution now accepts the session's current latest title as an identifier, using case-insensitive substring matching after exact-id lookup and before summary-prefix fallback.
- Historical renamed-away titles are no longer acknowledged by resolution or search; only the latest provider-native title entry counts.
- Search/session-scan title semantics now treat Claude `custom-title`, PI `session_info.name`, and Codex `thread_name_updated` as one current-title facet instead of a historical title list.

---
## [2026-05-07] Hide user command protocol messages by default

### Changed

- Default parse/search output no longer renders user-side local command protocol payloads.
- Claude `<command-*>...</command-*>` inputs and `<local-command-stdout>...</local-command-stdout>` outputs now stay hidden, and the same hiding rule applies to equivalent PI and Codex user text blocks.
- Claude `isMeta=true` user messages now stay hidden unless `-t, --tools` is enabled.

---
## [2026-05-04] Speed up dir-filtered recent index resolution

### Changed

- `ch -d DIR -1` no longer eagerly loads timestamp metadata for every candidate session when no date filters are present.
- Dir-only recent-index resolution now walks candidates newest-first by filesystem mtime, streams each file only until it can extract `cwd`, and stops as soon as the requested negative index is satisfied.
- Added regression coverage proving the dir-only fast path avoids eager metadata loading and short-circuits after the newest matching session.

---
## [2026-05-04] Tighten Claude subagent layout handling

### Fixed

- Claude sidechain discovery now assumes only the `<session_id>/subagents/agent-*.jsonl` layout exists.
- `find_all_supported_session_files()` now only discovers `agent-*.jsonl` inside Claude `subagents/`, so unrelated JSONL files in that directory no longer leak into parse/search/recent-index flows.

---
## [2026-05-03] Fix Claude agent detection for new subagents/ layout

### Fixed

- `find_agent_files_for_session()` and `find_all_supported_session_files()` now discover agent files in Claude's new `<session_id>/subagents/` directory layout, while maintaining backward compatibility with the old flat layout.

---
## [2026-05-01] Hide plans and session-rename messages by default

### Changed

- Parse and search now treat plan content as opt-in: `--plans` shows `ExitPlanMode` content, and `--all` now includes plans too.
- Default parse output no longer renders provider-native session-title records as `<session-rename>` blocks.
- Search still indexes custom titles as a metadata/search facet, but no longer renders rename records as visible message content.
- Catalog capture now mirrors the new default by omitting plan content unless explicitly opted in upstream.

---
## [2026-04-29] Make `rename` write native PI/Codex session-title records

### Changed

- `ch rename` is now provider-aware on the write path instead of always appending Claude-only `custom-title` / `agent-name` records.
- Claude rename behavior stays the same, including the `~/.claude/history.jsonl` side effect.
- PI renames now append one native `session_info` record with a fresh entry id, a parent chain to the previous entry id, and the requested `name`.
- Codex renames now append one native `event_msg` with `payload.type == "thread_name_updated"` and the canonical thread id.
- Added regression coverage proving PI and Codex renames write native records and do not create Claude history side effects.

---
## [2026-04-29] Flip search to newest-first ordering

### Changed

- `ch search` now scans candidate sessions newest first by filesystem mtime instead of walking the discovery pool in its implicit provider/lexical order.
- Search results now display newest first by semantic conversation modified time, while recent negative selectors keep their existing `-1 == newest` behavior.
- Added regression coverage for both result ordering and candidate scan ordering.

---
## [2026-04-26] Normalize native PI/Codex session names to custom titles

### Changed

- Codex `event_msg` rename events with `payload.type == "thread_name_updated"` now flow through the same custom-title/session-rename abstraction as Claude `custom-title` entries.
- PI `session_info.name` now flows through that same abstraction too, so both providers emit `custom_title:` in metadata frontmatter, render `<session-rename>` blocks in parse output, and participate in search/catalog/session-scan title extraction without provider-specific downstream branching.

---
## [2026-04-26] Pad inline code in Rich output

### Changed

- Inline code spans (`` `like this` ``) now render with 1 space of padding on each side when using `--color=always`. The padding is styled with the same `markdown.code` background, so it reads as a visual margin rather than extra text. Implemented via `PaddedInlineCodeMarkdown`, a minimal `Markdown` subclass that mutates `code_inline` token content after parsing — no Rich internals copied.

---
## [2026-04-25] Add full-conversation search output

### Added

- `ch search -f/--full` now renders every visible message from each matching conversation instead of only the messages that directly matched. Summary-only and custom-title-only hits also render the full visible conversation body in this mode.

### Changed

- Search output modes now distinguish the default matching-message display (`MATCHES`) from full-conversation display (`FULL`), keeping search confirmation separate from result rendering breadth.

---
## [2026-04-25] Share session-pool filters across parse and search

### Added

- Default parse mode now accepts `-d, --dir`, `-ma, --mafter`, and `-ca, --cafter` for recent negative selectors, mirroring `ch search`. So `ch -d ~/dev/proj -1` resolves the most recent session whose cwd exactly matches `~/dev/proj`.
- New `PoolFilter` declarative bundle (provider/dir/mafter/cafter) shared by both subcommands; `add_pool_filter_args` installs the same flag group on either parser.

### Changed

- The pre-existing parse `--provider` ignore-with-warning behavior now generalizes to any pool filter — when parse input is not a recent index, the CLI warns and ignores all four flags together.
- Search no longer defines its own `-d / -ma / -ca / -p` block; it composes the same `add_pool_filter_args` group, eliminating duplication.

---
## [2026-04-23] Add parse-only metadata and id modes

### Added

- Default parse mode now accepts `-l, --only-metadata` to emit just the resolved session metadata frontmatter without the conversation body.
- Default parse mode now accepts `-ll, --only-id` to emit just the resolved session ID, matching `ch search --only-id`.

### Changed

- Parse `--only-id` now forces plain output and disables paging, mirroring the existing search-mode behavior.
- Parse metadata-only output preserves the existing post-slice `messages:` count semantics, so `ch -l <session> "-1"` reports the sliced visible count rather than the full conversation length.

---
## [2026-04-23] Display fork ancestry metadata when available

### Added

- Metadata frontmatter now emits `forked_from:` when the raw session exposes a fork parent id.
- Codex sessions populate this field from `session_meta.payload.forked_from_id`; sessions without fork ancestry omit the field entirely.

---
## [2026-04-23] Add provider-scoped parse recent selectors

### Added

- Default parse mode now accepts `-p, --provider claude|pi|codex` for recent negative selectors, so commands like `ch -p codex -1` resolve the newest Codex session instead of the newest session overall.

### Changed

- Parse provider filtering is intentionally limited to recent-index inputs; when used with a session ID, path, summary, or stdin, the CLI warns and ignores the flag.

---
## [2026-04-21] Render common Codex tool inputs through shared schemas

### Changed

- Codex `exec_command` tool inputs now normalize to canonical `Bash` tool parts, putting command metadata on the `<tool-input>` tag and the shell command in a `sh` fenced body instead of falling back to raw JSON.
- Codex `apply_patch` tool inputs now normalize to canonical `Patch`, render as diff fenced bodies, and JSON-wrapped Codex tool outputs like `{"output": "..."}` render as their contained text.
- Provider-native tool name and input-key aliases now live in the shared registry, so adapters declare canonical tool mapping instead of carrying local lookup tables.

---
## [2026-04-21] Allow multiple parse message selectors

### Added

- Default parse mode now accepts multiple message index/slice positional selectors after the session input, ORs them together, and emits each matching message once in original conversation order.

---
## [2026-04-20] Render Claude away summaries as Recap blocks

### Added

- Claude `type: "system"` entries with `subtype: "away_summary"` now render as `<recap>` blocks with a `# Recap` heading instead of staying hidden.

### Changed

- Recap bodies strip the trailing ` (disable recaps in /config)` suffix before display.

---
## [2026-04-19] Render Claude local command user strings as dedicated command blocks

### Added

- Claude `type: "user"` string content made only of `<command-*>...</command-*>` tags now renders as `<user-command-input>` with a YAML-like code block body derived dynamically from the parsed tags, preserving source line order and relative indentation.
- Claude `type: "user"` string content wrapped in `<local-command-stdout>...</local-command-stdout>` now renders as `<user-command-output>` with the wrapper tags stripped from the visible body.

---
## [2026-04-15] Speed up exact session-id resolution

### Changed

- Exact single-token identifiers are now resolved against the unified supported-session pool by filename/native session id before any summary scan, so PI and Codex ids no longer pay for a Claude-first fallback walk.
- Negative-index metadata scans now run only for real `-N` selectors instead of every identifier lookup.
- `cmd_parse` now resolves the input once and reuses the resolved path for both content loading and metadata emission.

---
## [2026-04-15] Catalog only first session

### Changed

- `ch catalog` now only processes the first session ID it finds in the input (arguments, piped content, or greppable text). This prevents accidentally batch-cataloging many sessions at once.

---
## [2026-04-15] Make search-only-id fully plain

### Changed

- `ch search --only-id` now forces plain output end to end: no Rich color, no pager, and direct stdout printing of session IDs even if `--color always` was passed.
- Tightened the CLI seam and shell coverage so `--only-id --color always` still emits a bare session ID with no ANSI escapes.

---
## [2026-04-15] Add `-p/--provider` filter to search

### Added

- `ch search -p claude|pi|codex` restricts search to sessions from a specific provider. Filtering happens before metadata loading, so unmatched sessions incur no I/O overhead.

---
## [2026-04-15] Add `provider` metadata field

### Added

- `ConversationMetadata` now carries a `provider: Provider` field (`"claude"`, `"pi"`, or `"codex"`), derived from the session's adapter at load time.
- `print_metadata()` emits `provider:` in the YAML frontmatter for both `parse` and `search` output.
- `JsonlSessionAdapter.name` is now typed as `Provider` rather than `str`, giving static protection against unrecognized adapter names.

---
## [2026-04-13] Add search-only-id mode

### Added

- `ch search --only-id` and its `-ll` shorthand now print only matching session IDs, one per line, instead of the full search metadata block.

---
## [2026-04-11] Unify supported-session search space

### Changed

- Negative recent selectors (`-1`, `-2`, ...) now resolve across the same supported-session universe as direct file paths and adapter-backed session IDs, rather than only traversing Claude Code history.
- `ch search` now scans supported Claude Code, Codex, and PI session files through the same shared discovery path used by recency-aware resolution.

---
## [2026-04-05] Add parse-mode role visibility flags

### Added

- Support `--only-user`, `--only-assistant`, `--no-user`, and `--no-assistant` in default parse mode.

### Changed

- Role visibility is now normalized in the CLI before `ConversationFlags` are built, so contradictory `--only-*` combinations warn once, disable impossible extras upstream, and let the parse/render pipeline stay unaware of CLI validity rules.
- `--no-user` hides only regular user text, so explicit tool visibility can still surface user-side tool results.
- `--no-assistant` hides only regular assistant text/plan content, while explicit `--thinking`, `--tools`, and `--agents` can still show assistant-side extras.

---
## [2026-03-08] Add recent negative session selectors

### Added

- Support resolving `-1`, `-2`, ... as globally recent conversation selectors for parse/rename-style conversation resolution.

### Changed

- Extracted a domainless modified-time ordering helper so conversation resolution and `search` share the same oldest→newest ordering behavior.
- Negative recent selectors exclude agent sidechain files.

---
## 2026-01-04 Feat: `-ca,--cafter` and `-ma,--mafter` for Created/Modified After filter

---

## [2026-01-01] Fix: Rich Rendering Bug & Structured Data Refactor

### Fixed

**Thinking/Tools content stripped in colored output**
- **Problem:** `--color=always` output (and default colored output) stripped `<thinking>`, `<tool-input>`, and `<tool-output>` blocks entirely.
- **Root cause:** Rich's Markdown parser treated custom XML tags as unknown HTML and stripped them along with their content.
- **Solution:** Refactored rendering pipeline to separate structure from formatting. `render_messages_with_rich()` now handles tags as explicit `Text` objects and only passes actual message content to `Markdown()`.

### Changed

**Architecture Refactor: Structured Message Parts**
- Replaced `Message.get_visible_content()` (which returned a serialized string) with `Message.iter_visible_parts()` (which yields structured `MessagePart` objects).
- Introduced `MessagePart` and `ToolParts` named tuples for type-safe data flow.
- Tool formatting logic centralized in `tool_to_parts()` (shared by both XML and Rich renderers), preventing implementation drift.

**Resolved Technical Debt**
- Removed "Premature Serialization" debt. JSON output is now clean (no embedded XML tags in content).

---

## [2025-12-29] Support `custom-title` entries

Parse `type: "custom-title"` as `<session-rename>` blocks. Shown by default, searchable.

---

## [2025-12-22] Fix: Conversation Resolution Bugs

### Fixed

**"Not found" misreported as "ambiguous"**
- **Problem:** `_try_resolve_conversation_file()` returned `iter([])` for "not found" case. Since iterators are always truthy in Python, `resolve_conversation_file()` took the "ambiguous" branch even with zero matches.
- **Solution:** Return `[]` (list) instead of `iter([])`. Empty lists are falsy.

**Single-word summary prefix match failing**
- **Problem:** For single-word queries, the function iterated `conversation_files` twice (exact match, then summary prefix). If passed a generator (from `Path.glob()`), the first loop exhausted it.
- **Solution:** Materialize generator with `list(conversation_files)` before iteration.

**Ambiguous input silently treated as raw content**
- **Problem:** `get_input_content()` ignored `ambiguous_matches` return value, falling back to raw content parsing and producing "No messages found" instead of showing ambiguity.
- **Solution:** Check `ambiguous_matches` and exit with error listing matching conversations.

### Changed

**Factored out `extract_summaries_from_content()`**
- `extract_summaries_from_jsonl()` now wraps `extract_summaries_from_content(content: str)`
- `cmd_search()` reuses already-read content instead of re-reading file

### Added

**New test files:**
- `tests/test_resolution.py` - 10 tests for resolution bugs

### User Impact

**Improved error messages** for conversation resolution failures. No changes to CLI syntax or output format.

---

## [2025-12-10] Refactor: Centralized Content Block Handling

**Commits:**
- `d162af9` (2025-12-10 09:27) - Implementation
- `1a55d1b` (2025-12-10 09:36) - Added post-implementation review
- `54fcb6b` (2025-12-11 10:23) - Documentation updates

**Changed files:**
- `skills/chats/scripts/parse.py` (+374 lines, -151 lines)
- `skills/chats/DEVELOPMENT.md` (marked 2 issues resolved)

**New files:**
- `skills/chats/plan.claude.md` (implementation plan)
- `skills/chats/post-plan-implementation-review.md` (critique)

**Unchanged:**
- `skills/chats/SKILL.md` (no user-facing changes)

### Fixed

**Agent messages not displaying with --color flag**
- **Problem:** `render_xml_with_rich()` used regex that only matched `user-message` and `assistant-response` tags. Agent messages were silently skipped in colored output.
- **Root cause:** XML tag knowledge scattered across multiple functions. Renderer out of sync with message formatter.
- **Solution:** New `render_messages_with_rich()` works directly from Message objects, bypassing XML parsing entirely.

### Added

**Content Block Type Registry** (`ContentBlockType` enum, lines 52-63)
- Centralized definition of all 6 XML content block types
- Each type has: xml_tag, header, rich_style
- Single source of truth for message wrappers (user/assistant/agent) and inner blocks (thinking/tool-input/tool-output)

**Tool Schema Registry** (`TOOL_SCHEMAS` dict, lines 75-85)
- Data-driven tool formatting replacing 9 hardcoded `elif` branches
- Each schema defines: attr_keys, content_key, content_lang
- Adding new tool = adding dict entry (was: adding code branch)

**New rendering path** (`render_messages_with_rich()`, lines 955-999)
- Direct Message → Rich console rendering
- Eliminates XML → regex → render anti-pattern
- Recognizes all 6 content block types (old: only 2)

### Changed

**Architectural improvements:**
- Console initialization: `console: Console` → `console: Optional[Console] = None` with lazy init
- Added `get_console()` helper (lines 102-108)
- Added `get_wrapper_type()` method to Message class
- Extracted `_format_edit_content()` helper (lines 168-176)
- Refactored `format_tool_for_xml()` to use TOOL_SCHEMAS registry

**DEVELOPMENT.md updates:**
- [x] Marked `format_tool_for_xml_not_dynamic` resolved
- [x] Marked `render_xml_with_rich_flimsy` resolved
- Added "Random Ideas" section

### User Impact

**None.** This was a structural refactoring with no changes to:
- CLI flags or command syntax
- Output format (XML/JSON structure identical)
- Behavior (except agent message bug fix)
- SKILL.md documentation

### Known Issues

See `post-plan-implementation-review.md` for detailed critique.

**Premature Serialization:**
- `get_visible_content()` returns string with XML tags embedded
- Causes: (1) Rich styling for inner blocks unused, (2) JSON output polluted with XML
- Suggested fix: Return structured blocks instead of serialized string

---

## [2025-12-09] Color Handling Improvements

**Commit:** `2f18e34` (2025-12-09 10:49)

### Fixed
- Conversations color output consistency

---

## [2025-12-08] Console and Style Improvements

**Commits:**
- `c937a55` (2025-12-08 22:03) - Style improvements
- `0d9a169` (2025-12-08 20:55) - Console handling refactor

### Changed
- Centralized color/console handling
- Added `print_error()` utility
- Renamed `parse_raw()` → `parse_raw_cli_transcript()` for clarity
- Changed `List[Path]` → `Iterable[Path]` for better typing
- Batched Rich prints for performance
- Converted to keyword-only args in key functions

---

## [2025-12-07] Code Reuse and Metadata

**Commits:**
- `ed22297` (2025-12-07) - Code reuse improvements
- `843951e` (2025-12-07) - Tool output handling
- `6eceec8` (2025-12-07) - Metadata in YAML frontmatter
- `51ecbdd` (2025-12-07) - Initial commit

### Added
- YAML frontmatter for metadata
- Improved tool output handling (type=text with dict content)

### Changed
- Code reuse refactoring across parsing functions
