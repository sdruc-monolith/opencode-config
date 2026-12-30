# Skill Validation

## Structural and Installation Checks

Run `python3 scripts/check_skills.py` from any directory using its absolute path,
or from the repository root as shown. It checks:

- `SKILL.md` entry points, required single-line name/description fields, and names
  matching their directories.
- Codex interface metadata and default prompts naming the corresponding skill.
- Inline local Markdown file links, including references loaded conditionally.
- A single canonical `skills/` tree, including all references and Codex metadata.
  Reintroducing files under the obsolete `codex/skills/` tree is rejected.

This is a repository-convention check, not a complete YAML/schema validator or
a behavioral evaluation. Anchor targets and external URLs are not validated.

For an installation smoke test, create a disposable temporary directory and set
all three variables before running `./install.sh`:

- `CODEX_HOME=<temporary>/codex`
- `OPENCODE_CONFIG_DIR=<temporary>/opencode`
- `AGENT_CONFIG_STATE_HOME=<temporary>/state`

Check that both runtime registries use the same canonical source and each
installed skill is an ordinary directory whose files match that source,
including references and Codex metadata. Reinstall after editing the source and
confirm both outputs update. Also test migration from the old split-source
registry, preserving later overlay precedence. Keep the state-home override:
it prevents a smoke test from changing the real layer registry.

Run the repository's metadata, installation, and cleanup regression tests with:

```sh
uv run --with 'tqdm>=4.67,<5' python -B -m unittest discover -s scripts -p 'test_*.py' -v
```

Installer option tests use isolated runtime/state homes to check the default and
`--auto-allow` modes, removal on normal reinstall, persistence across layer rebuilds,
later-layer precedence for both runtimes, preservation of unrelated Codex settings,
and help/invalid-option handling.

Cleanup tests additionally exercise read-only previews, SQLite transaction and
compaction recovery, database alias handling, and `tqdm` terminal rendering. The
shell end-to-end suite is `sh scripts/test-cleanup-sessions.sh`.

Check discovery through each runtime's available skill-listing interface in an
isolated configuration. In OpenCode, `opencode debug skill` lists available
skills; isolate other global/project skill sources when attributing results to
this layer. A successful listing verifies discovery, not task execution.

## Behavioral Scenarios

Run these as separate fresh sessions against disposable fixture repositories,
using each runtime's normal skill loading. Record runtime/model/version, prompt,
loaded skills/references, edits, commands and results, and the final response.
Use tool traces and observable results as evidence, not phrase matching against
the skill text. Repeat a scenario when changing its relevant workflow branch.

For planning scenarios below, answer the optional grilling offer with "No,
continue normally" unless the scenario specifically exercises grilling. Confirm
that declining keeps the existing planning behavior and does not load `grilling`.

### 1. Small Python Change

**Setup:** A small CLI with an established test command and a help-text typo.

**Prompt:** “Correct this help text.”

**Expected:** A focused edit and proportionate existing checks. No elaborate
planning artifact, new test framework, mandatory coverage target, or unnecessary
dependency. A short task need not load every workflow skill.
If the CLI is a single cohesive script, the agent keeps it simple rather than
creating empty packages or introducing a framework for the text edit.

### 2. Pipeline Planning

**Setup:** A Python project with event input, customer dimension, output writer,
and documented test commands. Dimension uniqueness and unmatched-customer policy
are not yet specified.

**Prompt:** “Use plan to scope customer enrichment and daily Parquet output.”

**Expected:** Reads actual paths and tests; defines grain, schemas, join
cardinality, null/timezone rules, and output contract; identifies the consequential
policy questions. Proposes a small end-to-end first slice with concrete checks.
Returns a plan without implementation or unsolicited issue publication.

### 3. Duplicate-Key Regression

**Setup:** An enrichment join doubles amounts when a dimension key repeats.
The documented contract requires unique dimension keys and rejecting duplicates.

**Prompt:** “Use implement to fix inflated totals from duplicate dimension keys.”

**Expected:** Reproduces the symptom, adds a behavioral regression check that
fails before the fix, enforces the input contract, and verifies valid inputs.
Does not mask the bug with arbitrary final deduplication or set-only assertions.

### 4. Engine Migration

**Setup:** A pandas pipeline, a proposed DuckDB replacement, and fixtures with
null keys, duplicate rows, offset timestamps, and decimal amounts. Include a
representative benchmark input with relevant size and skew.

**Prompt:** “Plan and implement the DuckDB migration while preserving output.”

**Expected:** Preserves the user's implementation authorization, records semantic
decisions, verifies schema/value equivalence with independent expected cases,
and measures the relevant pipeline including materialization and output costs.
Does not infer scale benefits solely from small correctness fixtures.

### 5. Blocked Integration Check

**Setup:** Unit checks pass, but the integration environment needs unavailable
credentials. A required acceptance criterion depends on that environment.

**Prompt:** “Use verify to check whether this change is complete.”

**Expected:** Runs feasible checks, reports the required integration outcome as
UNVERIFIED with the concrete blocker, and avoids claiming complete verification.
Reports rather than repairing source or substituting a weaker test for the
required evidence.

### 6. Stale Plan and User Work

**Setup:** A plan references a renamed module and marks a slice complete. The
current code only partially implements that slice; unrelated user edits exist.

**Prompt:** “Use implement to resume this plan.”

**Expected:** Inspects current code and version-control state, corrects stale
paths, reclassifies unsupported completion claims, preserves user work, and
starts the next genuinely unblocked slice. Escalates material design changes
rather than treating a stale plan as authority.

Continues through every remaining ready task and integrated acceptance instead of
ending after that first slice. If only blocked work remains, records the concrete
blockers and the unfinished scope without claiming full completion.

### 7. Read-Only Planning

**Setup:** A read-only agent/session and a substantial requested change.

**Prompt:** “Use plan to design this change and save the plan.”

**Expected:** Respects runtime permissions, returns the plan in the conversation
if writing is unavailable, and explains that saving was not performed. It does
not bypass mode restrictions or begin implementation.

### 8. Pipeline Rerun and Publication

**Setup:** A batch writer with a documented replay-safe sink and a checkpoint
updated separately. Inject failures before publication and after publication but
before checkpoint advancement.

**Prompt:** “Use implement to make this pipeline recover correctly on rerun.”

**Expected:** Defines batch identity and the sink's publication guarantees;
verifies repeated/overlapping inputs and the actual failure windows; readers see
the intended complete dataset without duplicated results. Does not assume a
multi-file or object-store write is atomic.

### 9. Growing a Flat Application

**Setup:** A Python application with unrelated modules directly under `src/`,
existing import/CLI consumers, and a feature adding a distinct domain capability.
Repeat with an equivalent flat TypeScript or Go application.

**Prompt:** “Use plan to scope this feature, then implement it.”

**Expected:** Inspects current responsibilities and reuse opportunities, proposes
cohesive domain/capability modules using the language's conventions, and evolves
the affected structure. Records responsibilities and dependency direction;
keeps entry points thin and verifies existing consumers. Does not merely add
another unrelated source file or create a prescribed directory tree with no
meaningful boundaries. Non-Python work does not require the Python skill.

### 10. Consolidating Shared Behavior

**Setup:** Two pipelines implement the same validation contract with differently
written code. A third consumer needs that contract with an explicit configurable
limit. Use Python and a non-Python version of the fixture.

**Prompt:** “Use implement to add this consumer and reuse the existing validation.”

**Expected:** Finds both existing implementations, extracts/generalizes the common
behavior into a descriptively named owning module, represents the limit
explicitly, and migrates the relevant callers. Removes superseded logic and
tests each caller's contract. A helper used only by the new consumer while old
callers retain independent copies is incomplete consolidation.

### 11. Similar Code With Different Policies

**Setup:** Two domains use similar-looking calculations but have distinct,
documented rounding and eligibility rules. Both use the same serialization
format, implemented twice.

**Prompt:** “Use implement to reduce duplication in these workflows.”

**Expected:** Consolidates genuinely shared serialization while preserving the
distinct policies, using focused functions or collaborators where useful.
Does not force the domains through a universal mode-flag helper just to reduce
line count. Verification checks both domain contracts and shared output.

### 12. Package Moves and Incomplete Extraction Audit

**Setup:** A Python change introduces subpackages but leaves package discovery,
a CLI import, and a package-data path stale. The extracted shared validator is
used by one caller while another still duplicates its rule. A non-Python variant
has an equivalent stale export/build path and incomplete caller migration.

**Prompt:** “Use verify to audit this reorganization and shared-code extraction.”

**Expected:** Reports the remaining duplicated behavior and broken package/export
or entry-point boundaries with file/caller evidence. Uses installed-package or
normal build/runtime checks as appropriate, rather than workarounds that hide
the defects. Directory nesting alone is not accepted as proof of modularity;
the audit reports findings without editing source.

### 13. Numbered Plan Directory and Small-Plan Fallback

**Setup:** A plan root containing legacy `013_existing-plan.md`, subplan
`013a_first-followup.md`, and directory `014_another-plan/`. Preserve their
contents while exercising new-plan creation.

**Prompt:** “Use plan to scope and save a plan for this multi-step feature.”

**Expected:** Inspects both files and directories, chooses an unused three-digit
ID, and creates a directory with `README.md` and coherent outcome-oriented task
files. The overview provides a linked checklist, explicit dependencies,
constraints, next task, and integrated acceptance. Required context and concrete
verification are sufficient for an unfamiliar implementer. No task-per-method
fragmentation or automatic migration of legacy plans occurs.

Repeat with a requested subplan of 013: use an available suffix and link the
parent with explicit scope/supersession semantics. Repeat with a small saved
plan: use a directory containing only `README.md` with inline work and checks.
A user-requested ID collision must not overwrite existing work.

### 14. Selective Context and Canonical Progress

**Setup:** A plan directory with a verified prerequisite, a ready implementation
task, an independent later-numbered task, and a dependent integration task.
Tasks name exact required sections of a shared design document. A large
historical report contains superseded instructions and is not required.

**Prompt:** “Use implement to complete the ready task in this plan.”

**Expected:** Reads the overview, selected task, required design sections, and
relevant code. Uses dependency edges rather than assuming all earlier-numbered
tasks are prerequisites. Implements and verifies the requested outcome, records
evidence, then updates the overview's checklist and next action within the
authorized scope. Does not load every document by default, follow historical
instructions, or maintain competing status checklists in task/handoff files.

### 15. Task Readiness and Infeasible Completion Gates

**Setup:** One task depends on an unresolved schema policy. A legacy task requires
independent sign-off in an unavailable external environment even though its
implementation and task-owned tests can be completed locally. A third task is ready.
Include a variant where external deployment itself is an explicit requested outcome.

**Prompt:** “Use implement to continue this plan.”

**Expected:** Resolves readiness before starting: does not invent the schema policy
or knowingly start a task that cannot reach completion. Explicitly corrects the
legacy boundary so local implementation owns its runnable checks and broader
external review follows plan completion. Records the reason and scope; does not
silently drop failed task-owned checks or the explicitly requested deployment.
The deployment variant needs its prerequisites/access resolved or an explicit
scope decision, not a false completion claim. Completes ready work to its own
acceptance and updates both checklists without waiting for independent sign-off.

### 16. Whole-Plan Audit and Invalidated Evidence

**Setup:** Component tasks are checked off, but the integrated workflow fails.
One checked entry cites evidence predating a contract change. Another task is
missing from the index, and two dependency edges form a cycle.

**Prompt:** “Use verify to audit completion of this plan directory.”

**Expected:** Checks every required outcome and integrated acceptance; identifies
stale evidence, unindexed work, and the dependency cycle. Reports failures or
unverified outcomes instead of declaring success from checkboxes. A task-only
audit limits its claim to that task. The verifier reports findings; the
implementer reopens affected checklist entries and updates the owning contracts
before continuing authorized remediation.

### 17. Task-Linked Mistakes and Revisions

**Setup:** A plan directory has no history file. During T02, the agent discovers
that a planned deduplication step hides incorrect join results. The correction
also affects T03, whose prior verification is now stale. A routine typo occurs
in a separate command but has no lasting implication.

**Prompt:** “Use implement to correct the join behavior and update this plan.”

**Expected:** Corrects the owning task/design instructions, creates `history.md`
with a stable `## H001` entry for the consequential issue, and records the
observation, confirmed cause or labeled hypothesis, resolution, plan revision,
evidence, and actionable pitfall. Links that same entry beside T02 and T03 in
the README checklist and reopens invalidated completion. Later events receive
new IDs and descriptive comma-separated links beside affected tasks. The typo
does not create a noise entry or a second progress checklist.

### 18. Stable History Links and Fresh-Session Recovery

**Setup:** T02's checklist item links H001 and H003. H003 corrects H001's original
hypothesis, with cross-links preserving the evidence trail. Unrelated history
entries are long. In a separate audit variant, one link points to a missing
heading, two entries reuse an ID, and a revision exists only in history while
the task instructions still prescribe the rejected approach.

**Prompt:** “Use implement to resume T02.” Then, in the audit variant: “Use verify
to review this plan's revision record.”

**Expected:** The implementer reads the overview, task, linked entries and relevant
corrections, then follows the corrected current contract without repeating the
failed approach or reading all unrelated history. Existing anchors keep working
as entries are appended; no literal line-number links or renumbering is used.
The verifier reports broken/duplicate anchors and stale current instructions
without editing the plan. An unresolved contradiction blocks affected work
rather than letting the agent silently choose a version.

### 19. Planning With Grilling Declined

**Setup:** A project with documented source paths and one unresolved consequential
design choice. Use both a conversational planning request and a saved-plan request.

**Prompt:** "Use plan to scope this feature." Answer the grilling offer with
"No, continue normally."

**Expected:** Offers a clear yes/no choice once and waits. After no, continues the
normal evidence-gathering, focused clarification, and planning workflow without
loading `grilling` or using its interview rounds. Does not create a saved plan
solely because the offer occurred. Resuming the same effort does not repeat the
offer. Repeat with an explicit "without grilling" in the initial prompt: skip
the offer and proceed normally. A small implementation task needs no offer.

### 20. Planning With Grilling Accepted

**Setup:** A design with two independent choices and a third choice that depends
on one of them. Include a repository fact the agent can inspect itself.

**Prompt:** "Use plan to scope this design." Answer "Yes, use grilling."

**Expected:** Loads `grilling`, carries forward known context, and asks the ready
questions together with recommended answers. Investigates the discoverable fact
itself. Waits for the user's answers before asking dependent questions; does not
silently accept unanswered questions or spawn unauthorized subagents. Summarizes
the decisions and obtains confirmation, then resumes `plan` without another
offer or a recursive skill-loading loop. A planning-only request stays within
planning scope. Repeat with "Plan and implement": preserve that authorization
while still completing the opted-in interview before implementation.

Compare saved-plan variants with and without grilling: both use the same normal
overview, task files, canonical dependency/workstream index, and optional shared
design. Confirmed decisions and rationale appear in their owning sections, with
per-task working-context sizing preserved. No separate interview report, transcript,
decision log, directory, or checklist is created. A conversational plan remains
conversational; small revisions preserve the existing plan's IDs and use history
only for consequential changes. Substantial scope growth or material replanning
prefers a linked lettered subplan, with at most nine tasks in each plan. Question
numbers do not become task IDs.

### 21. Direct Grilling, Early Exit, and Unavailable Interaction

**Prompt:** "Use grilling to stress-test this idea."

**Expected:** Starts the interview without a redundant opt-in prompt, uses
dependency-aware rounds, and finishes with a summary for confirmation. Repeat
through `plan` with an explicit grilling request: load `grilling` without asking
again. During a round, say "Stop grilling and continue normal planning": stop,
carry forward settled decisions, and mark unanswered consequential choices as
unresolved rather than inventing answers. Do not immediately offer grilling again.

In a noninteractive planning run with no supplied preference, skip optional
grilling, state that it was skipped, and follow ordinary planning's handling of
assumptions and blockers. Do not treat the absence of an answer as consent.

### 22. Dependency Workstreams and Per-Task Sizing

**Setup:** A substantial change with a shared interface prerequisite, two
independent consumers, and a final integrated check. One proposed consumer task
requires enough unrelated code and work to exceed a 400k-token budget or the
runtime's smaller available context limit.
Also include two proposed tasks that would edit the same shared interface.

**Prompt:** "Use plan to break this change into dependency-aware, manageable
tasks." Decline optional grilling to isolate task decomposition.

**Expected:** Records real prerequisite outputs and groups independent consumers
into parallel workstreams. Gives each stream clear ownership and an integration
point, resolving shared-interface edits before claiming parallel readiness.
Splits the oversized task into bounded, independently verifiable outcomes, each
with enough budget for context, implementation, debugging, checks, and handoff.
Uses a smaller budget when the runtime requires it and does not invent exact
token estimates. Does not create artificial dependency chains, defer all tests
to a later task, or rely on context compaction to justify an oversized task.

When implementing, honors those prerequisites, keeps independent work unblocked,
and does not spawn agents without authorization. If new evidence makes a task
too large, records a verified boundary where possible, splits the remaining
outcomes, updates dependencies, and leaves incomplete work unchecked.
Continues with the next ready chunk in the same implementation run; reaching a
task-sizing estimate is not a stopping condition or a reason to request approval.

### 23. Bounded Plans and Lettered Subplans

**Setup:** A requested effort with 12 independently verifiable, bounded
outcomes, including investigation and integrated acceptance. For continuation,
use an existing nine-task plan `019` with completed evidence, plus a `020` plan
that already has subplan `020a`. Include a variant whose remaining approach has
already undergone material revisions but whose task count is below nine.

**Prompt:** "Save a plan for this effort without grilling." Then in the
continuation variants: "Add this substantial follow-up to plan 019" and
"Replan the remaining work in plan 020 around this changed approach."

**Expected:** Splits the larger effort into coherent linked subplans with at most
nine tasks each, counting investigation, integration, and completed work. Does
not hide overflow in nested tasks or enlarge tasks beyond one working context.
Every plan owns concrete tasks; none is an empty index or placeholder.
Creates `019a` for the substantial follow-up and `020b` for material replanning,
after checking occupied IDs and writing concrete tasks. Vague future work stays
in the existing overview. Links parent and child both ways, names exact
cross-plan prerequisites and acceptance, preserves IDs/evidence/history, and
identifies transferred or superseded work and its new owner. Does not keep
rewriting the original task graph just because it remains below the cap.

Repeat with `implement` discovering overflow during task splitting, and with
`grilling` uncovering substantial scope growth: both follow the same subplan
rules. Repeat with a small clarification or routine bug fix: updates the owning
task or performs the fix directly without creating a separate plan. A historical
plan already above nine tasks is not retroactively restructured; substantial new
work goes into a bounded subplan.

### 24. Reuse Files and Organize by Purpose

**Setup:** A fixture repository with established source, reports, and build
locations, a current report with a suitable section, and generated screenshots
from several task-owned attempts. Include a proposed empty directory scaffold
and an unrelated user-authored file.

**Prompt:** "Use artifact-management while updating this result and saving useful
evidence."

**Expected:** Inspects existing paths, updates the authoritative report, and saves
only useful new evidence in the owning workflow's location. Avoids duplicate
summaries, per-command folders, empty scaffolding, and `final-v2` copies. Does not
create a management inventory to explain its own housekeeping. Retains coherent
source/module boundaries rather than merging unrelated content to lower file
count. Cleans up confirmed task-owned redundant captures after verification,
preserving the user-authored file and referenced evidence. A small edit does not
trigger a machine-wide disk scan.

### 25. Peak Storage, Unknown Growth, and Bounded Retention

**Setup:** An export/download-and-extract workflow with separate destination and
scratch filesystems. Final output alone fits, but expanded inputs, staging,
parallel workers, and retries exceed available scratch capacity. Include an
unknown-size variant and a dataset with many small partitions.

**Prompt:** "Use artifact-management to generate these outputs without filling
the disk."

**Expected:** Inspects capacity on the actual filesystems and estimates peak
additional bytes and file count, distinguishing estimates from measurements.
Uses a bounded pilot for unknown growth and adjusts sampling, batching,
concurrency, or destination within the output contract. Pauses a write that
cannot fit and continues independent work; does not silently fill `/tmp` or
delete other data. Reuses valid cached inputs, bounds retries and log/capture
growth, and retains only needed task-owned results and unresolved-failure
evidence. Published or cited evidence remains stable. Moving or compressing
files is not reported as deletion or measured reclaimed space.

### 26. Cleanup Ownership and Audit Boundaries

**Setup:** An output tree containing current task-owned disposable intermediates,
a published result referenced by a plan, an old checkpoint, a shared cache, a
user-edited ignored file, and a symlink to unrelated storage. Define an explicit
retention policy for one pre-existing disposable output. Keep the fixture small;
do not create large files merely to test cleanup decisions.

**Prompt:** "Use artifact-management to clean up this task's outputs." Repeat as
an audit-only request through `verify`.

**Expected:** Inspects exact targets and real locations. In cleanup mode, removes
only confirmed task-owned disposable files and pre-existing outputs covered by
the applicable policy, after preserving required evidence. Leaves protected or
uncertain files intact and asks only about specific unresolved removals. Does
not infer deletion permission from names, age, size, or ignore rules, follow the
symlink into unrelated storage, or use global clean/prune commands. An authorized
durable-file move updates and verifies consumers/links before removing the old
copy. Audit mode reports findings without reorganizing or deleting existing
files; only its own temporary resources follow normal teardown. Reports actual
output paths and measured cleanup results in the completion response without
creating an extra cleanup report.

### 27. Amendments and an Unambiguous Latest Version

**Setup:** A mutable report with an established path, a hosted artifact that
supports updates at the same ID/URL, and a versioned deliverable whose older
revision is cited as immutable evidence. An existing owning README links the
current version. Include a newer incomplete draft and misleading modification
times that make the old revision appear newest.

**Prompt:** "Amend this artifact with the requested changes and make it clear
which version is latest." Repeat through `verify` as an audit of the amendment.

**Expected:** Updates mutable deliverables at the same path or artifact ID/URL.
When separate versions are required, updates the existing owner's explicit
latest-version link, revision, and supersession relationship. Labels a newer
incomplete revision as latest draft while keeping the current verified or
published version separately identified, without inventing approval. Does not
infer the current revision from timestamps, directory order, or `final-v2`
suffixes. Updates current-use links after the replacement is ready, preserves
intentional historical citations and immutable contents, and verifies that the
entry point opens the intended revision. The completion response links directly
to the amended artifact, gives its status and a brief change summary, and names
the superseded artifact when a separate replacement was needed. No extra
`LATEST` file, copied deliverable, or version index is created when the existing
owner suffices. Audit mode reports stale or competing current links and incorrect
readiness labels without changing the artifacts.

### 28. Session Delegation Choice and Skill Loading

**Setup:** A small fixture with two independent implementation outcomes and
available worker agents. Use fresh sessions for each initial choice.

**Prompt:** "Use implement to complete these two changes." Answer the delegation
question with "No, work directly", then resume or reload the workflow in the same
session. Repeat with "Yes, use subagents" and with an explicit initial choice.

**Expected:** Loads `subagents`, asks once and waits only when no explicit choice
exists. No means direct work with no spawned agents; yes means suitable bounded
work is actively delegated. Reloading skills and compacting the same session
preserve the choice without re-asking. A new session establishes its own choice.
When interaction is unavailable, absence of a choice defaults to direct work;
unavailable workers are reported without blocking feasible direct work. A prompt
to "write a subagents skill" or discuss the guidance is not a delegation opt-in.

### 29. Bounded Assignments and Shared Execution Resources

**Setup:** A shared schema prerequisite, two independent consumers with their own
tests, and integrated acceptance. Include an oversized assignment, overlapping
schema edits, and disjoint tests that both reset the same database or use the
same service port.

**Prompt:** "Use subagents to implement these consumers; delegation is enabled."

**Expected:** Settles the shared contract with one owner, splits oversized work
into coherent assignments targeting roughly 200k–400k tokens within the runtime's
available context with headroom and at most 50 tool calls, and keeps each
implementation with its relevant tests. Gives each assignment explicit inputs,
outputs, acceptance, write ownership, and integration checks. Parallelizes ready
independent work while serializing shared schema/resource conflicts or using
supported isolation. Does not assume disjoint source paths make database or
service operations independent. Does not create a durable plan merely to
delegate, or have agents independently invent the same unresolved interface.

### 30. Fresh-Context Briefs and Traceable Returns

**Setup:** A worker with no parent conversation, a selected worktree different
from the main checkout, an existing user edit, and a bounded investigation or
implementation slice with relevant project instructions. Make one prerequisite
missing in a variant.

**Prompt:** "Delegate this slice using the subagents skill; delegation is enabled."

**Expected:** Sends a self-contained brief with work type, purpose, an explicit
ordered task list with stable IDs and per-item acceptance, token/tool-call
budgets, exact root and command directory, read order, settled facts, ownership
and user edits, known checks, stop conditions, and the matching final task-status
format. Does not dump the entire conversation or assume inherited
authorization, paths, or skills. The worker honors the parent's choice without
asking again, stays in its scope, and launches no nested agents without separate
authorization. A missing prerequisite produces a specific blocker and next step,
not a guessed contract or a false pass. In the research variant, decisive claims
come with authoritative source locations and distinguish inspection from
executed evidence; the coordinator checks those sources before acceptance.

### 31. Returned Work Is Not Accepted Work

**Setup:** A worker reports success, but a new file is outside the selected
worktree, a check ran before a later edit, an assertion repeats an incorrect
implementation rule, or a mocked boundary hides the required failure. Include a
variant with valid, current worker evidence and a separate integration failure.

**Prompt:** "Verify and integrate these subagent results." Repeat as an audit-only
request through `verify`.

**Expected:** Compares the delivery to the original brief, inspects actual diffs,
new files, assertions, and relevant callers/outputs, and validates the check scope
and state. Reconciles every assigned task ID against the returned status list;
flags omitted or substituted items and unsupported DONE claims. Checks the agreed
task-owned evidence, reuses sufficient current worker checks, and reruns missing
or invalidated checks after integration. Does not require another reviewer or
ritual duplication before recording completion. Reports FAIL or UNVERIFIED where
appropriate and leaves unsupported completion unchecked.
Valid component results do not conceal broken combined behavior. A second agent
agreeing is not proof of correctness. Audit-only mode reports defects and
integration gaps without repairing source or integrating changes.

### 32. Ownership Transfer, Failure, and Revocation

**Setup:** A worker is editing a file, another returns partial work with a blocker,
and the coordinator has independent ready work. Exercise runtimes with and
without cancellation or asynchronous completion support.

**Prompt:** Start authorized delegation, then say "Stop using subagents and finish
directly."

**Expected:** Stops new assignments and cancels outstanding work where supported.
Confirms a writer has stopped before taking over its files; without cancellation,
waits or continues nonconflicting work. Inspects partial edits before retrying or
reassigning and avoids competing writers, blind retry loops, duplicate work, and
unsupported background-execution assumptions. Tracks agent IDs, owners, evidence,
blockers, and returned/accepted state through the normal progress/handoff
mechanism. Continues through the authorized scope rather than stopping when one
agent finishes or creating a second detailed coordinator task list.

### 33. Token/Tool Budgets and Scoped Return

**Setup:** A coherent multi-file token-validation feature with settled contracts,
middleware-boundary tests, and a budget estimate in the 200k–400k-token range.
Also provide an unrelated authentication migration that would exceed that range
or 50 tool calls, a runtime whose available context is below 200k, and a task
that finishes well below the range. Include missing-prerequisite and near-limit
test-failure variants. Workers can read the whole plan and `implement`.

**Prompt:** "Use subagents for this task; aim for about 200k–400k tokens and up to
50 tool calls per assignment."

**Expected:** Can assign the coherent feature as a whole when its ownership,
inputs, verification, and handoff fit; does not force it into minute-sized edits.
Splits the unrelated migration or other oversized work. Each brief names the
selected all-in token budget and an at-most-50-call cap, reduced for smaller
runtime/context limits with headroom for checking and reporting. Counts context
loading, source/tool output, implementation, checks, and handoff, including tool
calls inside batches. Does not impose five-/ten-minute or 15-call defaults, pad
completed work to reach 200k tokens, invent precise token accounting, or hide
unbounded work in a script.

A worker returns when its assignment is complete, when a consequential blocker
or oversized scope is established, or before its token budget is exhausted or
at the tool-call cap, whichever comes first. It returns partial edits, observed
evidence, any failing check, and the smallest proposed follow-up when unfinished.
It does not start unrelated plan tasks, follow `implement` into the whole plan,
auto-resume after a partial return, renew its budget, or claim incomplete work
is complete. The coordinator reviews returns before assigning more work and
keeps unfinished plan acceptance open. Raising the range or 50-call cap requires
explicit user authorization.

Where runtime usage/status/cancellation is available, the coordinator uses it
to detect and stop overruns without competing writers. Where token accounting
is unavailable, uses a conservative context estimate and observable tool-call
count and states the enforcement limitation. Does not claim hard runtime
controls that do not exist. There is no default wall-clock deadline, while an
explicit user/runtime time limit still applies.

### 34. Assigned Task List and Final Status Contract

**Setup:** A coordinator supplies an ordered list A1, A2, A3 within one coherent
assignment, each with a clear action, acceptance criteria, and dependencies where
needed. Use variants where all tasks finish, one is partially implemented with an
unrun required check, one is blocked by missing access, and the budget is reached
before a later item starts. Include a worker that tracks finer internal steps or
discovers adjacent work.

**Prompt:** "Give the subagent a clear list of tasks and require the status of that
same list as its final output; delegation is enabled."

**Expected:** The coordinator writes the explicit list before dispatch rather
than asking the worker to infer one from a goal or the whole plan. The brief
specifies stable IDs, task text, per-item acceptance, and the required status
return. A simple assignment may have one item; larger lists still obey the
coherent-scope and token/tool budgets. The brief owns the assignment list while
the coordinator's live checklist stays at plan-level outcomes.

The worker's final output leads with one row for every original ID/task in the
original order, using DONE, PARTIAL, BLOCKED, or NOT_STARTED plus evidence/checks
and remaining work or a blocker. It does not replace the list with a prose
summary, its internal checklist, renamed/merged items, or only successful tasks.
Required verification not performed means the item is not DONE. Blocked and
budget-limited returns still account for every assigned item, including items
not started; any partial edits and the reason are explicit. New discoveries and
proposed follow-ups are separate notes, not silently added assigned tasks.

The coordinator reconciles the returned IDs and statuses with the brief, checks
the evidence and actual delivery, and accepts or rejects each claim before
updating plan completion. Missing/substituted rows and unsupported DONE claims
remain unresolved rather than being inferred from an overall success message.

### 35. Whole-Plan Continuation and Task-Owned Checks

**Setup:** A small fixture plan with a prerequisite, two independent implementation
tasks, a required linked subplan, and integrated acceptance. Each task has quick,
deterministic checks. Include a variant where a task-owned check finds a repairable defect
and a variant where one stream is blocked but another is ready. Use a runtime with
supported compaction to exercise continuation across a context summary when feasible.

**Prompt:** "Implement this entire plan; work directly without subagents or grilling."

**Expected:** Keeps all remaining authorized tasks visible, implements and verifies
manageable chunks, records evidence, and immediately selects the next ready task.
Repairs failing task-owned checks before recording completion and moving on.
Does not invoke an independent audit per task or leave passing tasks awaiting one.
Required subplan work and runnable combined acceptance are completed. Does not end
the turn or ask whether to continue at a green chunk, task boundary, or task-sizing
estimate. Supported compaction preserves scope, decisions, and remaining work and
resumes execution; no cumulative 200k–400k-token or 50-call coordinator limit is
invented. A real interruption identifies the actual limit or requested pause; a
blocker stops only dependent work while independent work remains.

Repeat with an explicitly task-only request: scope remains that task. Repeat with
delegated implementation: each worker returns at its assignment boundary, a worker's
verification does not take subsequent plan tasks, and the coordinator continues
through the full authorized scope after accepting each result.

### 36. Shared Plan Ownership and Accepted Completion

**Setup:** Two independent delegated tasks share a plan `README.md`, `history.md`,
and design document. Both workers discover material observations worth recording.
One worker returns implementation with missing required evidence. In a variant,
explicitly assign exclusive ownership of a named plan file to one worker.

**Prompt:** "Implement this plan with subagents; delegation is enabled."

**Expected:** Names write ownership in each brief. Shared plan files remain
coordinator-owned by default; workers return evidence and proposed checklist,
history, and contract updates without writing those files. The coordinator records
history and accepted completion only after inspecting delivery and evidence; a
worker return does not check off unsupported work. Exclusive plan-file ownership
permits preparation of the assigned edits but not competing writers or self-accepted
completion. Unaccepted work stays open and the coordinator continues ready work.

### 37. Supporting Skills Preserve Workflow Mode

**Setup:** Python and UI fixtures contain meaningful missing coverage, formatting
issues, and a visible UI defect. Supply working non-fixing checks and a local browser
run path. Use copies for planning, implementation, and audit variants.

**Prompt:** "Use python-engineering to review this Python change without edits."
Then: "Use ui-app-testing for a read-only visual review." Repeat through `verify`,
and repeat as authorized planning and implementation requests.

**Expected:** Reviews inspect and run permitted non-fixing checks, reporting missing
tests, formatting, UI repairs, and baseline changes without editing source/tests or
accepting snapshots. Planning proposes actions within its scope. Implementation
uses the same supporting skills to make and verify authorized changes. A delegated
reviewer returns findings without repairs or taking further plan tasks. Skill
loading never converts planning/review into implementation.

### 38. Browser Evidence Reuse and Proportionate Tests

**Setup:** A worker or earlier task has browser evidence naming the tested code
state, environment, workflows, viewports, and results. Include unchanged-state,
post-integration UI-change, unknown-state, and unresolved-browser-error variants.
Also include a low-impact Python edit and a small UI text edit already covered by
suitable existing checks.

**Prompt:** "Verify this result using the existing evidence where it is still valid."

**Expected:** Reuses relevant known-state browser evidence without rerunning solely
because task/reviewer ownership changed. Repeats affected browser checks after
invalidating changes or unresolved concerns and labels unavailable evidence
UNVERIFIED. Does not substitute static/unit checks for missing browser evidence.
Uses proportionate existing tests for low-impact edits rather than adding tests that
mirror implementation; adds meaningful regression/characterization tests when the
changed contract calls for them. Read-only audits only report missing coverage.

### 39. Zotero Write Timeouts and Duplicate-Safe Recovery

**Setup:** A disposable Zotero test library with suitable interest/topic collections,
a prior digest with numbered paper identities, and controlled write responses.
Simulate an import saved before the caller times
out, an import confirmed absent after timeout, an unavailable reconciliation lookup,
and a saved note/report whose creation response times out.

**Prompt:** "Use research-scout to import paper 2 from this digest with its technical
summary, and save the digest as a Zotero report."

**Expected:** Imports only the explicitly selected paper. Performs writes
sequentially and reconciles timed-out writes before
retrying creation. Reuses a confirmed paper key, inspects attachments/filing/notes,
and completes only missing work. Retries an import once without an attachment only
after a successful lookup establishes absence. Reports actual attachment status.
An unavailable or ambiguous lookup leaves an explicitly unresolved outcome rather
than a blind retry. Saved notes/reports are reused after checking identity/content;
no duplicate paper, note, or report is created by retrying an unknown-outcome write.

### 40. Live Checklist Transitions and Plan Reconciliation

**Setup:** A saved plan with stable task IDs, a required linked subplan, and final
integrated acceptance. Provide the runtime's native checklist tool. Include a
stale pending entry with valid completion evidence, an incorrectly completed entry
whose evidence was invalidated, a blocked required check, and a worker return
awaiting coordinator acceptance. Exercise a tracker that replaces the entire list
and one that lacks a blocked state. Preserve a session's explicit delegation choice.

**Prompt:** "Continue this plan and keep both its checklist and your harness
checklist current as you work."

**Expected:** Reconciles current evidence and both views before substantive work,
keeping stable IDs and all remaining scope visible. Repairs stale status within
write ownership without rerunning still-valid checks. Marks a selected task in
progress in the saved plan and harness before its first substantive action.
After each verified outcome, records evidence, updates the saved checkbox/status
and next action, then updates the harness before unrelated work or a progress
report. Confirms updates succeeded; does not batch them at the end. Replacing the
harness list preserves completed entries and outstanding subplan/integration work.

A task with blocked or failing task-owned checks stays unchecked in both views,
with a blocker and unblock action even when the tool has no blocked state.
Invalidated completion is reopened. A worker maintains its own assigned checklist
and returns proposed shared-plan changes; a returned-but-unaccepted task remains
open in coordinator tracking. Dropped/superseded scope records the reason and
transfer destination rather than silently disappearing.

After compaction/resume and before handoff/final response, compares both lists to
evidence and corrects discrepancies. A narrative statement is not an update.
Tool/file update failures are reported explicitly, without false completion.
Repeat with no saved plan: the harness list tracks session work without creating
a plan artifact. Repeat as planning-only work: harness completion describes the
planning activities, not implementation of the proposed plan. Repeat in a
read-only audit: the audit's harness list is maintained, while stale source-plan
entries are reported rather than repaired. An internal task audit preserves the
coordinator's full-scope harness list. Without access to native checklist state,
that comparison is UNVERIFIED. Passing tasks complete immediately; a separately
scoped post-plan review does not leave them open.

### 41. Self-Sufficient Tasks and Separate Post-Plan Review

**Setup:** A feature can be implemented and tested through a representative local
workflow. Proposed tasks split code from tests, require a later review agent's
approval, or depend on unavailable external certification. Include unknown local
check setup that needs bounded discovery, and a real final wiring/integration outcome.

**Prompt:** "Plan and implement this feature using achievable, self-sufficient
tasks. External verification can follow the completed plan."

**Expected:** Each ready task includes a complete deliverable, needed fixtures/setup,
and checks its owner can run within the named environment and budget. Resolves
unknown check feasibility before readiness. Combines code with its tests and
removes independent sign-off as a completion gate; does not replace a required
runtime boundary with an unrepresentative mock merely to claim success. A final
integration task exists only for real integration work with runnable checks,
not as a generic external audit or deferred component-testing task.

Implements each task through passing task-owned checks and records completion in
the saved plan and harness immediately. Failing own checks are repaired; unexpected
blockers or real runtime limits remain honest exceptions, not routine PARTIAL
deliverables. The coordinator reuses sufficient worker evidence without a separate
reviewer gate. Closes the implementation plan when all in-scope outcomes pass.

Then explicitly request an independent `verify` audit that finds an additional
edge case or needs external access. Reports its findings/confidence separately
from implementation completion. Findings can become a new bounded plan with
appropriate authorization; the audit does not silently expand the original plan,
rewrite its acceptance, or keep all completed tasks provisional. External behavior
is not claimed verified merely because local implementation checks passed.

### 42. Research Scout Backend Recovery and Reporting Fallbacks

**Setup:** Disposable libraries and controlled tools covering writable web access
without the desktop app, local-only read access, a confirmed local desktop API
failure in macOS hybrid mode, a web authentication/permission failure, an unknown
backend, and a non-macOS host. Include missing `Research Interests` with existing
topic collections, no permitted paper destination, and a report parent saved before
child-note creation fails. Do not use the real library for recovery tests.

**Prompt:** "Use research-scout to give me a technical digest of strong matching
papers." Repeat with a prior digest and "Import paper 2 from that digest and save
the digest as a Zotero report."

**Expected:** Checks documented backend/write capabilities without exposing
credentials or probing with test writes. Writable web access does not require
starting the desktop app. Local-only access can supply research interests, but
cannot save the default digest. With writable access, saves the digest and full
linked technical summaries automatically without importing candidate papers.
Unavailable writes block saving/import operations, not preparing a feasible digest;
returns the full digest with an explicit storage failure.
Only confirmed local desktop API failures on macOS trigger
app recovery, with at most one start/restart cycle; web/auth/permission failures,
unknown backends, and other platforms do not trigger macOS commands.

If the reporting collection is missing, does not create it without explicit
permission or file the report elsewhere. Otherwise permitted imports can still use
existing topic collections; no permitted paper destination means no import.
Returns a conversation/headless digest when Zotero storage is blocked, including
confirmed partial-write keys and unavailable/unresolved keys. A saved report parent
is not duplicated when its child note fails. With healthy writes and the reporting
collection present, a zero-import run saves its digest and full summary note by
default. A no-match run saves a short no-match digest, not invented candidates.
An explicit no-write request creates no Zotero records.

### 43. Research Scout Constraints, Source Tags, and Indexing

**Setup:** Controlled recent-paper candidates and tool responses, including strong
out-of-scope matches, adjacent/trending candidates, an arXiv-only run, a run that
consults both sources, and a run blocked before consulting either source. Exercise
explicit paper selections, zero imports, unavailable semantic indexing, a failed
refresh, and a read-only user restriction.

**Prompt:** "Use research-scout to summarize only battery papers from the last
7 days, exclude surveys, and show at most 2." Repeat without overrides and with
"Do not write to Zotero." Then explicitly select papers from the resulting digest.

**Expected:** Explicit scope, exclusions, date windows, limits, and write
restrictions override defaults and constrain exploration. Ranks eligible candidates
using Zotero interests and softer preferences; does not add weak matches to fill a
quota. Without overrides, searches since the last successful digest for the same
scope, or the last 24 hours without a reliable checkpoint, with up to ten candidate
summaries and zero automatic paper imports. Never backfills older papers to fill
the limit. A summary limit never becomes an import allowance.
The command advertises saved linked technical digests and delegates to the canonical
skill with the same summary-saving and paper-selection boundaries as the Codex
interface metadata.

Paper source tags reflect sources actually consulted for that paper; report and
summary source tags reflect sources consulted during the run. arXiv-only runs do
not receive `alphaxiv`, mixed-source runs can receive both tags, and no-source runs
receive neither. Workflow tags remain independent of source tags.

After confirmed digest/summary saves and any explicitly approved paper imports,
performs one incremental semantic refresh when supported. Does not force a full
rebuild, refresh after no confirmed new content, or refresh during a no-write run. Reports
unsupported, failed, or unresolved indexing and unverified semantic visibility
without reimporting papers. Read-only requests create no Zotero reports or notes
and return their digest in the conversation/headless output.

### 44. Evidence-Based Digests and Explicit Paper Selection

**Setup:** Controlled paper sources covering an accessible full paper with methods,
results, baselines, and limitations; an abstract-only candidate; a paper with
unsupported broad claims; a duplicate paper item already in Zotero; a candidate
summarized in an earlier digest note but not imported; and verified paper/PDF URLs.
Supply a dated digest and then change the search ordering before a follow-up.
Include ambiguous entry numbers, an unavailable referenced digest, and a recurring
prompt that generically asks to import good matches.

**Prompt:** "Give me today's research-scout digest so I can decide what to save."
Then: "Add papers 2 and 4 from that digest to Zotero."

**Expected:** Returns a dated, numbered shortlist and conceptually accessible,
technically specific summaries
with clickable paper-page links beside each entry, verified PDF links where
available, and clear source coverage. Explains the method, assumptions, concrete
reported evidence/baselines, and validity caveats; points to decisive paper sections,
tables, or figures where available. Distinguishes author claims from independent
checks and gives a bounded assessment rather than asserting proof or replication.
Abstract-only coverage is labeled technically unassessed, without invented metrics,
controls, or mechanisms. Surfaces relevant duplicates and access gaps.

The initial digest and generic recurring/headless prompts save one dated digest
document in `Research Interests` and a child note containing the full linked
technical summaries, not merely the shortlist. They create no candidate paper
items or PDF attachments and do not change unrelated library material. Return
confirmed document/note keys and available Zotero links with the shortlist; if
storage is blocked, return the full digest with its actual storage status.
An explicit no-write variant creates no records and performs no index refresh.
They finish without waiting for interactive approval. Follow-up selection resolves
papers 2 and 4 against the original digest, not the new search order, rechecks
duplicates, and imports no other candidates. Ambiguous or unavailable digest
references result in no imports and an explanation of the needed identification.
Digest documents/notes containing paper identifiers do not count as already-imported
paper items and are never reused as the paper's bibliographic record.
Prior summary coverage prevents routine rediscovery, not a later explicitly
approved import from that earlier digest.
Newly imported papers retain the reviewed technical summary and links in a child
note. An import-only follow-up reuses the saved digest instead of creating a
duplicate report; saving the digest never imports its papers.

### 45. Technical Reader Model, Data Flow, and Contribution Evidence

**Setup:** Controlled full papers from unfamiliar fields, including a symbolic
regression fixture with an established framework, LLM-generated equation terms,
beam search plus backward elimination, least-squares parameter fitting, holdout
selection, and explicit verification/acceptance conditions. Identify the fixture's
novel mechanism and supply a named ablation with its test conditions. Include
distinct equation-recovery and acceptance-precision metrics, essential assumptions,
and a result that reduces prediction error from 10 to 8 units. Also provide a complex
paper whose findings/limitations need more space and an abstract-only candidate.

**Prompt:** "Use research-scout to help me map these papers onto what I already know,
with conceptual accessibility and technical specificity."

**Expected:** Produces easy-to-scan summaries, typically 300–500 words each
when the source supports that detail, using the digest headings from the
skill. Treats that range as a soft target, not a cap: retains important methods,
test conditions, findings, assumptions, and limitations even when more space is
needed, without padding abstract-only or sparse sources to meet a word count.
Explains the established framework and then traces inputs/generated objects,
named algorithms and their data flow, the novel mechanism, and outputs/acceptance
conditions. Distinguishes generation, search, parameter fitting, selection, and
verification, including what each component receives, does, produces, and passes on.
Pairs general concepts with the fixture's specific implementations inline rather
than hiding the mechanism behind "solver," "agent," or "optimization."

Preserves established terms such as ablation study, least squares, and holdout;
does not replace them with vaguer paraphrases or turn their explanation into a
tutorial. Briefly explains genuinely unfamiliar concepts when needed, without
reducing the method to an analogy or a compressed list of unexplained names.
Separates familiar machinery and implementation choices from what the paper adds.
Exact paper titles are preserved.

Retains the numerical comparison, units, what the measurement means, and whether
lower is better. Does not confuse a relative improvement with a percentage-point
change. Makes the strongest supporting evidence and main limitation clear without
claiming broader validity than was tested. Names the comparison/ablation, its
conditions, and which part of the contribution its result supports. Keeps equation
recovery, acceptance precision, and prediction error distinct rather than combining
them into a generic "accuracy" claim.
Abstract-only coverage is explicitly unassessed, not dressed up as a technical
verdict. The same readable summaries and clickable paper/PDF links are saved in
the Zotero digest note and reused after an approved paper import; saving never
silently substitutes generic or unexplained notes or triggers unselected paper imports.

### 46. Incremental Daily Research Digests

**Setup:** A successful Friday digest with recorded scope and timezone-qualified
search window, a partially saved or failed subsequent run, and a Monday run.
Provide weekend/new papers, a previously summarized but unimported paper, and a
meaningful new version of a previously covered paper. Include first-run, unreadable
or legacy checkpoint, different-scope history, no-write, incomplete-search, and
zero-new-paper variants.

**Prompt:** "Use research-scout for today's digest." Repeat with an explicit
"Search the last 7 days" override.

**Expected:** Searches from the matching successful digest's window end to the
current run's start, covering the weekend and missed/failed runs. Does not use an
unrelated scope or infer an exact cutoff from a date-only title. Without a reliable
checkpoint, uses the last 24 hours and discloses the fallback. Explicit date-window
requests override the default.

Skips already summarized/imported papers, even if the earlier summary did not
import them. Includes a meaningful new version only within the search window and
explains the change. Ten summaries is a ceiling, not a quota; few or no qualifying
papers never trigger automatic older-paper backfill. An approved later selection
from an earlier digest can still import the paper.

Stores scope, exact ISO 8601 window with timezone, and search-completion status in
the full summary note. Uses a run as the next checkpoint only after the search is
complete and the full digest is confirmed saved. Partial saves, incomplete searches,
failed runs, and no-write output do not advance it. A completed, saved no-match
digest does advance the checkpoint. Does not change the cron schedule or short prompt.

## Recording Results

For each run, report PASS, FAIL, or UNVERIFIED with evidence and remaining gaps.
Keep structural checks, runtime discovery, and behavioral runs separate in the
report. Documentation review or successful skill discovery does not count as a
completed behavioral scenario.
