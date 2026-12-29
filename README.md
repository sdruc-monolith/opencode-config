# Agent configuration

Public, generic configuration shared by Codex and OpenCode.

Clone this source repository as `~/repos/opencode-config`. Runtime files are
installed separately under `~/.config/opencode` and `~/.codex`.

- `opencode.base.jsonc` is the generic OpenCode source configuration.
- `codex/` contains the generic Codex config and agents.
- `skills/` is the single source for every skill in both runtimes, including
  reference files and Codex interface metadata.
- Work-specific MCPs, project trust settings, and skills live in a separate
  private overlay.

Run `install.sh` from any directory to deep-merge this independent generic
layer into the standard OpenCode and Codex configuration paths. The installer
registers the layer, then rebuilds managed configuration from an empty base so
removed settings and assets disappear exactly. Other repositories can apply
their own layers afterward; later registered layers win on conflicting values
while non-conflicting nested dictionary entries remain.

Configuration files are generated, while commands, agents, and skills are
copied into their runtime directories. The installer does not create symlinks.
Both runtimes receive their skills from the same `skills/` tree. Installed
copies are deployment outputs; edit the source once and rerun `./install.sh`.

### Optional auto-allow for OpenCode and Codex

Install with auto-allow enabled for both runtimes:

```sh
./install.sh --auto-allow
```

This sets OpenCode `permissions` to
`[{"action": "*", "resource": "*", "effect": "allow"}]` and Codex
`approval_policy` to `"never"`. A normal `./install.sh` uses the source
configuration's normal settings: ask before accessing external directories,
otherwise retain OpenCode's built-in permissions, and use Codex
`approval_policy = "on-request"`.
Reinstalling without the flag removes this layer's previous auto-allow choices.
The choices are stored with the generic layer registration and preserved when
other layers are applied; later layers and runtime agent/project rules retain
their precedence.

OpenCode reloads configuration on save; use `/reload` to force a full reload.
Start a new Codex session to load its updated configuration.

### OpenCode 2.x configuration

`opencode.base.jsonc` uses the native V2 format:

- `agents` and `providers` replace the singular V1 maps. Agent variants are
  part of the model reference, for example `openai/gpt-6-luna-fast#max`.
- `agents.title.model` replaces `small_model`, and `snapshots` replaces
  `snapshot`.
- MCP definitions live under `mcp.servers`. Zotero retains its 120-second
  catalog and execution timeouts and its environment-variable references.
- `permissions` uses ordered action/resource/effect rules. The generic layer
  explicitly asks before external-directory access to preserve V1 behavior;
  `--auto-allow` replaces this layer's rules with an allow-all rule.
- The unsupported V1 `experimental.openTelemetry` flag is removed.
- `plugins` includes the V2 `opencode-todolist` package for session checklists
  and the local advisor checkout described below.

Commands and skills already use supported layouts and need no conversion.
Terminal-only settings belong in global `~/.config/opencode/cli.json`, not in
this server configuration.

Before running `./install.sh`, migrate any private overlays that override the
same settings to native V2 syntax too. The installer merges dictionaries and
replaces scalar and array values with later-layer values; it does not translate
V1 syntax. Mixing legacy and native names in the generated file can cause native
values to take precedence over later legacy overrides. A later `permissions`
array replaces the earlier layer's entire array, so include every rule that
layer should retain.

The ignored repository-local `opencode.jsonc` is separate, machine-specific
configuration and is not changed by the installer. It can override installed
settings when working in this repository. Installed configuration and private
overlays are not migrated just by editing this source.

Run the isolated installer regression tests without changing live runtime homes:

```sh
python3 -B -m unittest discover -s scripts -p 'test_install.py' -v
```

See the [V2 migration guide](https://opencode.ai/docs/migrate-v1/) for
corresponding changes in other layers. Native V2 output is not intended for V1.

### Local advisor plugin

[opencode-advisor](https://github.com/Kayphoon/opencode-advisor) is an independent
local Git checkout at `external/opencode-advisor`, not a GitHub-hosted fork or a
submodule. The parent repository ignores that checkout; any local source changes
and commits belong to its own Git repository.

The plugin entry in `opencode.base.jsonc` points to the absolute directory
`/Users/sdruc/repos/opencode-config/external/opencode-advisor`. If the configuration
repository moves to another machine or directory, update that path.

To recreate and build the checkout from this repository's root:

```sh
git clone https://github.com/Kayphoon/opencode-advisor.git external/opencode-advisor
npm --prefix external/opencode-advisor ci --ignore-scripts --no-audit --no-fund
npm --prefix external/opencode-advisor run build
npm --prefix external/opencode-advisor test
./install.sh
```

The package loads `dist/index.js`; rerun the build after local source changes.
The installer preserves the absolute path but does not clone or build the plugin.

Advisor's upstream defaults use `deepseek/deepseek-flash` at
`http://127.0.0.1:8084/v1`. They are not replaced with this repository's OpenCode
models. Its credential auto-discovery reads legacy `provider.<id>.options`, not
native V2 `providers.<id>.settings` or OpenCode's stored OAuth credentials.
Configure the intended models and an OpenAI-compatible backend separately through
plugin options or `~/.config/opencode/advisor.json` before relying on advice.
Do not commit API keys.

## Session cleanup

The cleanup implementation uses Python 3.11+, `argparse`, SQLite, and `tqdm`.
Run `scripts/cleanup-sessions` directly. Its executable Python entry point uses
`uv` and the adjacent lockfile to supply `tqdm` automatically; no shell wrapper or
long launcher command is needed. Install `uv` first if it is not already available.

Preview keeping the newest 5% of messages in each session, or the newest 10
messages, whichever is greater, in both OpenCode databases:

```sh
./scripts/cleanup-sessions --keep-percent 5 --list
```

Use `--keep-percent 10` to retain 10% instead. Percentages are whole numbers from
1 to 100, rounded up independently per session in each database. At 5%, a session
with 401 messages keeps 21; one with 120 keeps 10; one with 7 keeps all 7. The newest
messages are determined by creation time, with message ID breaking timestamp ties.
The keep count is fixed before batching, so it does not shrink during execution.
Each new invocation uses the messages then present; rerunning can trim further.

After checking the preview, close OpenCode and apply the same retention rule:

```sh
./scripts/cleanup-sessions --keep-percent 5 --execute
```

Interactive execution displays `tqdm` progress bars with deleted/total counts,
percentage complete, throughput, and ETA, per database and (for percentage
retention) per session. Redirected output uses readable batch progress lines.
After deletion, named phases show foreign-key checks, WAL checkpointing,
compaction, copy validation, replacement, and temporary-file cleanup. These
unknown-duration phases refresh elapsed time every five seconds (or emit
"still running" lines when redirected) without inventing a completion percentage.
The command reports "Cleanup finished" only after validation and compaction end;
a deletion bar reaching 100% does not mean the whole command has finished.
`--batch-size N` controls records per transaction: the defaults are 1,000 messages
for trimming and 10 sessions for whole-session deletion. Cleanup uses
one SQLite connection per database, snapshots candidate IDs and sync-event
references once, and checkpoints the write-ahead log after the batches rather
than after every batch. Progress is tracked from committed deletion counts.

Both message-trimming modes preserve all session records and remove the deleted
messages' parts and matching sync events. Repeat `--keep-session ID` to protect
specific sessions and their messages.

Age-based cleanup is also available:

```sh
# Trim messages created more than seven days ago, keeping session records
./scripts/cleanup-sessions --trim-days 7 --list

# Delete whole sessions not updated in the last 30 days
./scripts/cleanup-sessions --days 30 --list
```

`--days`, `--trim-days`, and `--keep-percent` are mutually exclusive. Without a
retention option, the default is whole-session deletion after 30 days. Every mode
defaults to a dry run; add `--execute` after closing OpenCode to apply changes and
compact the databases. `--trim-days` uses creation time even for recently updated
messages.

Use repeatable `--session ID` filters to target only named sessions in any mode:

```sh
./scripts/cleanup-sessions --keep-percent 5 \
  --session ses_FIRST --session ses_SECOND --list
./scripts/cleanup-sessions --days 30 --session ses_FIRST --list
```

Both `--session ID` and `--session=ID` are supported. The selected retention rule
still applies; percentage retention does not impose an age cutoff. Matching is exact,
child sessions are not automatically selected, and `--keep-session` wins if an ID
is both selected and protected. Omit `--session` to retain the all-sessions behavior.
Whole-session deletion refuses a selected parent if a child would be retained
because of its age, inclusion filter, or protection.
After checking the preview, close OpenCode and add `--execute` to apply it.

Run the cleanup command's end-to-end fixture tests with
`sh scripts/test-cleanup-sessions.sh`. Python regression tests also
cover terminal progress, interruption rollback, and compaction recovery:

```sh
uv run --with 'tqdm>=4.67,<5' python -B -m unittest discover -s scripts -p 'test_*.py' -v
```

## Engineering skills

Use **plan → implement** for substantial changes, with **verify** as a separate
post-plan audit when needed. Each implementation task owns a complete outcome and
the checks its implementer can run; small tasks use proportionate checks.

| Skill | When to use it | Result |
| --- | --- | --- |
| [plan](skills/plan/SKILL.md) | Scope a feature, migration, or complex refactor | Repository-grounded decisions, acceptance criteria, and verifiable slices |
| [grilling](skills/grilling/SKILL.md) | Opt into a thorough interview about a plan, decision, or idea | Dependency-aware question rounds, recommended answers, and confirmed decisions |
| [implement](skills/implement/SKILL.md) | Build an agreed change or resume a plan | Entire authorized plan completed in manageable verified chunks, including integrated acceptance |
| [subagents](skills/subagents/SKILL.md) | Split and coordinate delegated work or review agent results | Session-scoped delegation choice, token/call-budgeted assignments, self-contained briefs, and verified acceptance |
| [verify](skills/verify/SKILL.md) | Post-plan audit or explicit verification request | Evidence-based findings that can inform a follow-up plan |
| [artifact-management](skills/artifact-management/SKILL.md) | Create or organize saved outputs, manage disk growth, or clean up task files | Logical file placement, output reuse, bounded storage and retention, and scoped cleanup |
| [python-engineering](skills/python-engineering/SKILL.md) | Plan, build, or review Python systems and data pipelines | Python architecture, data contracts, testing, and performance guidance |
| [ui-app-testing](skills/ui-app-testing/SKILL.md) | Change or diagnose UI behavior and layout | Local runtime, browser, and visual validation |

These engineering skills are available in OpenCode and Codex after installation. In OpenCode,
ask, for example, “Use the plan skill to scope this pipeline change.” In Codex,
use `$plan`, `$implement`, `$verify`, or `$python-engineering` in your prompt.
The runtime's current agent mode and permissions still apply.

Use [subagents](skills/subagents/SKILL.md), or `$subagents` in Codex, when
considering or coordinating delegation. Before multi-subtask implementation,
`implement` establishes a yes/no delegation choice once for the session through
that skill. An existing choice is reused and can be revoked; creating or discussing
subagent guidance does not authorize launching agents. Enabled delegation uses
coherent assignments with explicit token/tool-call budgets, prerequisites, write
ownership, and the [delegation brief](skills/subagents/references/delegation-brief.md).
The skill targets roughly 200k–400k tokens of all-in work, bounded by the worker's
smaller available context with headroom, and up to 50 tool calls per assignment.
There is no default minute-based deadline, and completed work returns earlier.
The orchestrator supplies an ordered task list with stable IDs and acceptance
criteria. The worker's final output starts with that same list's statuses—DONE,
PARTIAL, BLOCKED, or NOT_STARTED—with evidence and remaining work for every item.
Workers return early on blockers and do not renew their own budgets or continue
through the parent plan. The coordinator inspects delivery and evidence before
assigning more work, checks integration, and records supported completion. Sufficient
worker checks are reused; receipt does not introduce an independent review gate.

The coordinator owns shared plan progress/history files by default. Workers return
evidence and proposed updates unless assigned exclusive ownership of named plan
files; only the coordinator records accepted completion after checking delivery.
Workers finish their self-sufficient assignments; read-only reviewers return findings
without repairs. Independent audits normally follow implementation-plan completion.

At the start of planning, `plan` asks whether you want optional grilling. Choose
yes to load `grilling` and work through questions before continuing the plan;
choose no to keep the normal planning workflow. An explicit choice is reused
for that planning effort. You can also request `grilling` directly, or use
`$grilling` in Codex. Small implementation tasks that bypass planning do not
receive this prompt. Grilling feeds decisions into the same plan overview,
bounded tasks, workstreams, and optional shared design. Interview notes
stay in the conversation; no separate grilling artifacts are generated.

The same shared tree also includes [research-scout](skills/research-scout/SKILL.md)
and [science-agent-benchmarks](skills/science-agent-benchmarks/SKILL.md).
Their OpenCode commands are thin entry points that load the canonical skills.

Planning-only requests produce a plan. A request to plan and implement can
continue into implementation when permissions allow it. Verification audits
and reports; findings can form a new bounded plan. Testing is pragmatic:
prefer regression repros and test-first behavioral slices where valuable, and
use the repository's own quality gates.

Asking to implement or continue a plan authorizes all its remaining work, required
linked subplans, and integrated acceptance unless the request narrows the scope.
Task completion and task-owned check results are progress checkpoints: the coordinator
continues without asking whether to proceed. Task-size estimates and worker budgets
are not cumulative implementation-session limits. Preserve plan state across
supported context compaction and continue; stop only for full completion, blockers
affecting all remaining work, a requested pause, or an actual user/runtime limit.

The saved plan owns persistent progress; the native harness checklist is its live
task-ID-mapped view. Agents update both before starting a task and after verification,
blockers, or scope changes, then reconcile them on resume and before handoff or a
final response. Failed or missing task-owned checks keep work open; waiting for
independent post-plan review does not. See the
[progress tracking contract](skills/implement/SKILL.md#progress-tracking-contract).

Plan tasks must be achievable with settled prerequisite outputs, available tools
and environments, and their own runnable checks. Do not plan partial delivery
followed by someone else's verification. Broader external validation is separately
scoped after plan completion, without claiming local checks prove external behavior.
Required integration remains an implementation outcome with its own available checks.

Python engineering and UI guidance inherit the active workflow. They support
planning, implementation, and read-only review; review mode reports needed edits
and uses non-fixing checks. Add tests where they provide meaningful behavioral
evidence, using proportionate existing checks for low-impact changes. Browser
evidence may be reused when its code/environment state and tested workflows remain
valid; rerun affected checks when changes or unresolved concerns invalidate it.

Organization and reuse are language-independent expectations in all three
workflow skills: group source into cohesive domain/capability modules, keep
dependencies directional, and consolidate repeated behavior into shared
implementations used by the relevant callers. The smallest coherent change can
include extraction and reorganization; it is not measured by files changed.
`python-engineering` adds Python package, import, public-export, and packaging
conventions, including an illustrative subpackage layout.

Python references are loaded for the relevant task:

- [Data pipelines](skills/python-engineering/references/data-pipelines.md): schemas,
  row grain, join cardinality, incremental processing, and replay-safe publication.
- [Testing](skills/python-engineering/references/testing.md): behavioral assertions,
  pytest techniques, real output checks, and property/differential testing.
- [Performance](skills/python-engineering/references/performance.md): representative
  measurements, execution plans, memory, and engine migrations.

### Plan directories

New saved plans use `<NNN><optional-letter>_<name>/` in the project's established
plan location, defaulting to `artifacts/plans/`. For example:

```text
013b_state-driven-selection/
    README.md
    design.md
    history.md
    01_contracts-and-controls.md
    02_bounded-selector.md
    03_scheduled-migration.md
    04_integration-verification.md
```

- `README.md` contains the TL;DR, global constraints, current state, canonical
  checklist/index, dependencies, next task, and whole-plan acceptance.
- Keep each plan below 10 tasks (at most nine, including investigation,
  integration, and completed tasks). Prefer linked lettered subplans such as
  `019a` or `020b` for larger efforts, substantial follow-ups, or material
  replanning rather than repeatedly rewriting an existing plan. Link parent and
  child both ways, preserve IDs and evidence, and keep task status with its
  owning plan. Small corrections stay in place; historical plans need no rewrite.
- Every plan owns 1–9 concrete tasks with acceptance criteria and verification.
  No empty or index-only plans; keep vague follow-ups in the existing overview.
- Each task file describes one coherent, independently verifiable outcome:
  required context, settled design/contracts, implementation steps, verification,
  evidence, and blockers. Keep implementation, tests, and their runnable setup
  together so the implementer can complete the task without external sign-off.
- `design.md` is optional, for detailed contracts shared by multiple tasks.
  Small plans can contain just `README.md`; historical single-file plans remain
  usable without conversion.
- `history.md` is created at the first consequential mistake, pitfall, or plan
  revision. Stable headings such as `H001` give links like `history.md#h001`.
  Add descriptive, comma-separated history links beside each affected checklist
  item. Correct current task/design instructions first; history records what
  changed, why, evidence, and the lesson for the next implementer.
- Implementers read the overview, selected task, and explicitly required
  references, including that task's checklist-linked history entries. The
  overview owns progress; completion requires evidence, and
  whole-plan verification includes the integrated result.
- Order tasks by real prerequisites and group independent tasks into parallel
  workstreams with clear ownership and integration points. Each task must fit
  one bounded working context, aiming for roughly 200k–400k tokens of all-in work
  or the runtime's smaller available limit, with headroom for context, implementation,
  debugging, verification, and recording results. The range sizes each task; it
  is neither a minimum to consume nor a budget for the implementation session.
  Delegated assignments also have a cap of at most 50 tool calls per assignment.
  Split oversized tasks into manageable chunks and continue through the plan.

Use the [overview template](skills/plan/references/plan-template.md),
[task template](skills/plan/references/task-template.md),
[linked history template](skills/plan/references/history-template.md), and
[implementation handoff](skills/implement/references/handoff-template.md).

### Artifact and file management

Use [artifact-management](skills/artifact-management/SKILL.md) when saving outputs
or managing file and disk growth. For example: “Use artifact-management to review
these generated outputs and clean up confirmed disposable files,” or
`$artifact-management` in Codex.

The skill prefers existing authoritative files and meaningful directory
boundaries over new summaries, timestamped copies, and archive folders. It checks
peak disk requirements before storage-heavy operations, bounds runs and captures,
preserves cited evidence, and cleans up task-owned intermediates. Existing data
and unfamiliar files need an established ownership and retention policy before
removal. Small edits need no storage audit or extra management documents.

Iterations and amendments update the same canonical file or hosted artifact when
possible. When versions must coexist, the existing owner explicitly links the
latest revision and identifies superseded versions. A newer draft is clearly
distinguished from the current verified or published result, and each amendment
response links directly to the updated artifact.

The plan, implement, verify, UI-testing, and data-pipeline workflows reference
this guidance when their work produces or reviews artifacts. Audits report
cleanup findings; implementation performs authorized cleanup.

### Maintaining and validating skills

Maintain each skill only under `skills/<name>/`. Its `SKILL.md`, references, and
Codex `agents/openai.yaml` metadata travel together to both runtimes. There is no
second skill source tree under `codex/`.

```sh
python3 scripts/check_skills.py
```

This dependency-free check validates the repository's single-line metadata
conventions, inline local file links, and the single-source layout. Runtime
loading and model behavior are separate checks; see the
[skill validation scenarios](docs/skill-validation.md).

After adding skills, run `./install.sh` to rebuild installed assets. Quit and
restart OpenCode, and start a new Codex session, to load the updated skills.
