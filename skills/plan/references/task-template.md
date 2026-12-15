# Task File Template

Write one `NN_<task-name>.md` per complete, self-sufficient outcome under [Slice the Work](../SKILL.md#3-slice-the-work). Use a heading such as `T02: Implement the bounded selector`. The plan's `README.md` owns status and dependencies; this file owns instructions and acceptance.

Follow the skill's [plain-language guidance](../SKILL.md#write-clear-technically-precise-plans): use direct, concrete instructions and explain unfamiliar terms while keeping identifiers, contracts, conditions, and expected results precise.

## Outcome

What observable capability exists when complete, and which whole-plan criteria it supports. Include implementation, tests, check setup, and evidence in the same task; do not end at a handoff for someone else to verify.

## Required Context

- Read the plan's `README.md` first, including global constraints and this task's prerequisites in the canonical checklist.
- Read the history entries linked beside this task's checklist item and any relevant corrections. Current task/design instructions define the contract; reconcile any unresolved contradiction instead of implementing superseded advice.
- Link exact shared design sections or prior task outputs required here and explain why each is needed. Briefly restate critical invariants, pointing to their authoritative definition.
- Name repository-relative source files, symbols, relevant callers, and existing tests to inspect. Distinguish existing locations from proposed additions or moves; use the source root declared in the overview.
- Define unfamiliar domain terms. Required facts and decisions must be available in this working set, not hidden in historical logs or prior conversation.

## Task Size and Workstream

- Explain how the scope and required context fit [task sizing](../SKILL.md#3-slice-the-work), including tests and evidence. Split oversized tasks before readiness; do not invent precise token estimates. Delegated assignments also follow [worker budgets](../../subagents/SKILL.md#2-split-work-by-verifiable-outcome).
- Identify the workstream and owned files/modules, the concrete outputs consumed by other tasks, and any shared-edit or interface constraints. Use the overview's canonical dependencies and workstream map; do not add a competing status list here.

## Preconditions

Describe prerequisite outputs, settled decisions, and the available environment/tools needed for both implementation and checks. Establish this completion path before readiness; use bounded discovery for unknown feasibility. If a prerequisite is missing, report the mismatch rather than starting knowingly partial work. The overview owns dependency IDs/status.

## Design and Contracts

- Chosen approach and rationale, including important interfaces, invariants, and failure behavior. Reference shared definitions instead of creating competing copies.
- Owning modules, dependency direction, existing functionality to reuse/generalize, and relevant callers to migrate. Preserve genuinely distinct policies.
- Compatibility, input/output schemas, and recovery/idempotency requirements that matter to this task.
- A small independently worked example when semantics are subtle. Specify consequential choices while leaving incidental implementation details flexible.

## Implementation Steps

A short ordered sequence of coherent actions. Include relevant module moves/extractions, implementation, caller migration, tests, and documentation together. Each step explains what to change and why; avoid one task per method or edit.

## Task-Owned Checks and Acceptance

- Observable assertions, fixtures/inputs, and expected results for this outcome, including relevant failure paths and compatibility behavior.
- Exact implementer-run commands, working directories, fixtures, and environment setup. Unknown check feasibility blocks readiness until discovery resolves it.
- How to distinguish success from setup failure or an unrelated baseline failure. For bug fixes, describe the check that should fail before the fix and pass after it.
- For a real integration outcome, include its runnable combined-workflow checks. Do not defer this task's checks to a later audit or require independent sign-off. Link any separately scoped post-plan review from the overview.

## Completion Evidence

Record the checks actually performed, their outcomes, and the revision/worktree scope covered. Link detailed reports or logs where they belong. Summarize meaningful decisions or deviations and update their authoritative definitions when necessary.

Record consequential events using [the history template](history-template.md), correcting current instructions first and linking affected checklist items.

Before starting, mark this task in progress in the overview and harness. Once task-owned acceptance passes, record completion and the next action in both before moving on; do not wait for post-plan review. Genuine blockers or invalidated task evidence follow the [progress contract](../../implement/SKILL.md#progress-tracking-contract). Keep persistent status in the overview, not here.

For delegated work, honor the brief's write ownership and [shared-plan rules](../../subagents/SKILL.md#2-split-work-by-verifiable-outcome); the coordinator accepts completion.

Continue under the [whole-plan execution contract](../../implement/SKILL.md#whole-plan-execution-contract); workers return at their assignment boundary.

## Blockers and Handoff

State the smallest action needed to resolve a blocker, any unfinished edits, and the concrete output the next task consumes. An interrupted task records its next action so another session can resume from the overview and this file.

## Investigation Adaptation

For an investigation, replace implementation steps with the question, bounded method, and decision/evidence to produce. State the exit condition and where the resulting contract must be recorded. Keep dependent implementation blocked until consequential questions are settled. Prototype edits or external actions still require authorization; a research plan is not permission to execute them.
