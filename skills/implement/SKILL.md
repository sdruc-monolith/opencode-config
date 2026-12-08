---
name: implement
description: Implement an entire authorized plan, specification, or substantial agreed change in manageable verified chunks. Use when asked to build from a plan, execute engineering work, or resume an implementation across sessions.
---

# Implement

Complete the entire authorized plan in manageable, verified chunks. Treat the plan as a guide grounded in current code, not as evidence that work is already complete.

## Whole-Plan Execution Contract

- When asked to implement or continue a plan, the authorized scope is all remaining work in that plan, including required linked subplans and integrated acceptance, unless the user explicitly narrows it. Selecting a task controls what to work on next; it does not narrow the requested outcome.
- Implement, verify, record evidence, and select the next ready task until the authorized scope is complete. A verified chunk, completed task, worker return, or progress report is a checkpoint within this loop. Send progress updates without ending the turn or asking whether to continue.
- [Task sizing](../plan/SKILL.md#3-slice-the-work) and [worker budgets](../subagents/SKILL.md#2-split-work-by-verifiable-outcome) bound tasks and assignments, not the implementation session. There is no skill-imposed coordinator token, tool-call, or elapsed-time budget.
- Preserve the goal, remaining task graph, decisions, and evidence across supported context compaction, then continue execution. Compact context is how the coordinator continues across tasks; it does not excuse oversized individual tasks or reset worker budgets.
- Stop only when the authorized scope is complete, every remaining task is genuinely blocked, the user requests a pause, or an explicit user/runtime limit prevents further execution. For a forced interruption, identify the actual limit and record a precise handoff; do not infer a limit merely from effort spent, task size, or reaching a clean checkpoint.
- Before a final response, reconcile the full authorized scope against the canonical checklist and whole-plan acceptance. If ready work remains and no valid stopping condition applies, continue working instead of returning a completion summary or next-step proposal.

## Session Delegation Choice

- Before multi-subtask implementation, load [subagents](../subagents/SKILL.md) and follow its session choice, budgets, ownership, and acceptance rules. Reuse an explicit choice; otherwise ask once and wait. Work directly when delegation is declined.
- A worker follows this workflow only within its assigned task list, budget, and write ownership. Honor the supplied choice without re-asking, and return at completion, blockage, or the assignment limit using the [required final return](../subagents/references/delegation-brief.md#required-final-return).
- The coordinator owns integration, continued execution, shared plan updates, and accepted completion. Workers propose updates to shared overview/history/design files unless granted exclusive write ownership; even then, only the coordinator accepts completion. This boundary applies to every recording instruction below and in linked templates.

## 1. Reconcile the Starting Point

- Read the request and relevant project instructions. For a plan directory, start with its `README.md`; if given a task file, read its owning overview as well. Use the canonical checklist and dependency edges to select the requested unblocked task or the next ready task within the authorized scope.
- Load the selected task, the history entries linked beside its checklist item (including relevant corrections), its explicitly required references, and relevant current code/tests. Read other task details or historical reports only when needed. A README-only plan contains its work inline; continue a legacy single-file plan without converting it unless requested.
- Inspect version-control state and account for existing user work before editing. Validate the task's concrete preconditions and settled contracts; report missing required context or unresolved consequential decisions instead of guessing.
- Confirm the selected implementation worktree with `git rev-parse --show-toplevel` run from that worktree. Resolve source paths and command working directories against this root, even when the plan lives elsewhere. Do not switch to the main checkout, a sibling worktree, or the plan directory for code changes unless the user explicitly selects that target. Resolve conflicting worktree instructions before writing.
- Map acceptance criteria to completed, pending, and blocked work. Verify prior completion claims against current code and evidence.
- An empty task list is incomplete planning: fill it from the authorized scope or report the missing context; never treat it as completion.
- Follow real prerequisite edges and select ready workstreams independently of task numbering. When parallel execution is authorized, use streams with settled interfaces and nonconflicting ownership; sequence shared edits explicitly. A blocked stream must not unnecessarily block another independent stream. Without delegation authorization, work through ready tasks directly while preserving their independence in the plan.
- Check the task against [task sizing](../plan/SKILL.md#3-slice-the-work) and any worker budget. Split oversized work before starting under the [bounded-plan rules](../plan/SKILL.md#keep-plans-bounded-and-prefer-subplans): 1–9 concrete tasks per plan, with linked lettered subplans for overflow, substantial follow-up, or material replanning. Preserve IDs/evidence and update ownership/dependencies.
- Recheck paths, interfaces, dependencies, and commands from older plans. Correct stale mechanical details; surface material changes to scope or public behavior.
- Before adding functionality, inspect existing modules, callers, and dependencies for a suitable implementation to reuse or generalize. Identify the owning domain/capability and any duplicated rules the change should consolidate.
- For a substantial change without an actionable plan, load `plan` to establish one. Retain the user's implementation authorization; planning is not an automatic approval gate. A small, clear task needs only a short checklist.
- Use available progress tools for multi-step work. Keep all remaining plan-level outcomes visible, including required subplans and integrated acceptance, linked to their canonical entries. Expand only the active task; in a flat tracker use labels such as `Task 2` and `Task 2.1`. Update status as work proceeds; finishing active steps must not hide remaining plan work.
- During delegation, keep the coordinator's live checklist at plan level. Worker task lists belong in briefs and worker internal steps stay with the worker; do not duplicate them in the coordinator tracker.
- Load `python-engineering` for Python work and its relevant references for pipeline, testing, or performance decisions. Use `ui-app-testing` when the change affects a UI workflow.
- When creating saved reports, datasets, downloads, captures, or other generated outputs, load `artifact-management` or read [its instructions](../artifact-management/SKILL.md). Reuse authoritative paths, check capacity before storage-heavy operations, bound retained attempts, and clean up task-owned intermediates as part of each slice.

**Done when:** the next slice is unblocked, its outcome is understood, and the relevant verification command or approach is known.

## 2. Establish a Useful Feedback Loop

- For a bug, prefer a regression test that fails on the reported symptom before the fix. Confirm it fails for the behavior under investigation, rather than setup, imports, or an unrelated failure.
- For substantial new behavior, prefer one behavioral test followed by the implementation that satisfies it. Use expected results from the specification or independently worked examples.
- Before restructuring uncertain existing behavior, add focused characterization coverage where valuable. Distinguish behavior to preserve from a defect the request explicitly changes.
- For reversible, low-impact changes, use proportionate existing checks instead of adding tests that merely mirror the edit.
- Choose boundaries that expose the contract: a callable, API, command, persisted dataset, or running workflow. Reuse established test seams without requiring routine user approval.
- When reproduction is unavailable, investigate with the evidence you can access and identify uncertainty. Do not claim a regression was reproduced or fixed without supporting evidence.

**Done when:** there is a meaningful way to detect success or regression, or its concrete blocker is recorded.

## 3. Implement One Slice at a Time

Apply these organization and reuse requirements in every language:

- Place behavior in cohesive modules/submodules by domain or capability. As responsibilities grow, introduce meaningful structure instead of extending a flat collection of unrelated source files; keep entry points thin and dependencies directional.
- Keep implementation files, tests, fixtures, and reusable scripts inside the selected worktree's established source/test/tooling layout. Do not put deliverable code in `artifacts/`, plan/report directories, or external scratch locations, even when an artifacts directory is inside the worktree. Those locations hold plans, evidence, and generated outputs; their location does not define the source root.
- Run implementation checks from the selected worktree using its code and environment. Do not make the change depend on source copied elsewhere, imports from another checkout, or symlinks/path overrides that hide misplaced code.
- Name source files, modules, functions, classes, variables, and tests for their domain role or behavior. Do not embed development-plan titles, plan IDs, task numbers, or planning-phase labels in code names; names must remain meaningful without the plan.
- Keep development-plan references in planning documents, progress tracking, and handoffs. Comments, docstrings, and runtime messages must explain behavior and rationale directly rather than refer to a plan name, number, or task.
- Reuse or generalize an existing implementation before creating a parallel one. Extract repeated rules and operations into focused functions, composed objects, or small interfaces, using the language's idioms.
- Give shared behavior a descriptive owner at the narrowest boundary common to its consumers. Keep caller-specific policy explicit through meaningful parameters, configuration, or collaborators; avoid a universal helper with unrelated mode flags.
- Migrate the relevant existing callers to the shared implementation and remove superseded duplicate logic. An extraction is incomplete while those callers retain independent copies of the same behavior. Preserve genuinely different policies and unrelated user work.
- For module moves, update imports/exports, entry points, build/package configuration, and tests together. Preserve public compatibility where required and verify each affected caller's contract.

1. Mark the slice in progress and make the smallest coherent change that satisfies its outcome, including necessary extraction and reorganization. Measure scope by behavior and responsibility, not by the number of files edited.
2. Preserve relevant APIs, schemas, error behavior, resource ownership, and repository tooling. Keep dependency changes justified and lockfiles consistent.
3. Run focused tests/checks after a meaningful edit. Actively reduce duplication and improve module cohesion in the affected code, keeping the feedback loop green. Check shared behavior through the relevant callers as well as its own boundary.
4. Resolve failures caused by the change. Record unrelated baseline failures or environment blockers separately.
5. Record verification evidence in the task or linked report, then update the canonical checklist and next action in the plan's `README.md`. Check a task as completed only when its required acceptance is supported; implemented-but-unverified work stays unchecked with its blocker stated. Keep task status/dependency edges in the overview, not duplicated in task files. For legacy plans, update their existing progress section; if editing is unavailable, report the proposed update in the conversation.
6. Record material decisions in the owning task/design, update dependencies, and reopen entries with invalidated evidence. Continue to the next ready slice under the whole-plan execution contract.

If a task outgrows its sizing guideline, verify and record the current chunk, split the remainder under the bounded-plan rules, and continue. Keep incomplete work unchecked; exceeding a task estimate alone does not require a session handoff.

Record consequential mistakes, pitfalls, and revisions using [the history template](../plan/references/history-template.md). Correct current instructions first and link the event from affected checklist items. If editing is unavailable, report proposed updates without claiming they were saved.

For data pipelines, exercise real input, transformation, and output together early. Add scale, schema evolution, and recovery behavior as the acceptance criteria require; preserve semantics when changing engines.

Keep execution local to the current authorized workflow. Commit, push, create PRs, or publish tickets only when explicitly authorized. For delegation, honor the current choice and scope under [subagents](../subagents/SKILL.md); loading a skill does not authorize those actions.

## 4. Verify the Complete Change

- Confirm that every new or changed implementation file is in the selected worktree and visible in its diff or untracked-file list. Check ignore rules for any expected new file that is missing; code left in an ignored artifacts directory or another checkout does not count as delivered.
- Check changed code and tests for development-plan references in names, comments, docstrings, and runtime messages; replace them with descriptions of the actual behavior.
- Load `verify` for each completed task with its acceptance criteria, diff scope, and existing checks. Act on findings within scope, update evidence, and resume the execution loop.
- For a whole-plan implementation, complete its integrated acceptance task/checks after component tasks. Checked component entries alone do not establish completion of the combined behavior.
- Address concrete findings within the requested scope, then rerun checks affected by those changes. Reuse still-valid evidence instead of repeatedly running an unchanged suite.
- A blocked check remains unverified even when other checks pass. Continue the strongest feasible verification and identify the smallest action that would unblock it.

**Done when:** each acceptance criterion has a PASS, FAIL, or UNVERIFIED result, and any remaining failure or unfinished work is explicit. Report full completion only when required behavior is implemented and supported by the required evidence.

At a valid stopping condition, summarize behavior changed, verification, deviations, and blockers. For an interruption or requested handoff, use [the handoff template](references/handoff-template.md), linking existing artifacts.
