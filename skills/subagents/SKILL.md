---
name: subagents
description: Coordinate subagents with scoped assignments, explicit token and tool-call budgets, self-contained instructions, and evidence-based acceptance. Use when considering or carrying out delegation, preparing subagent briefs, coordinating parallel agents, or reviewing their results.
---

# Subagents

Delegate coherent work units with explicit scope, budgets, and return conditions. The coordinator owns the overall result, shared decisions, integration, and final verification. A plan task can be a suitable assignment when its context, work, checks, and handoff fit the worker's budget.

## 1. Establish the Session Delegation Choice

- Before multi-subtask implementation or otherwise launching subagents, establish whether the user wants delegation in this session. Honor an explicit choice already supplied; otherwise ask once with clear yes/no options using the available question tool and wait for the answer. If no question tool exists, ask in the conversation. A request to write or discuss subagent guidance is not authorization to launch agents.
- Treat the answer as binding for the session unless the user changes it. With yes, actively delegate suitable bounded work within the authorized scope. With no, execute directly. Do not ask again at each task boundary or skill reload. Preserve the choice and its scope in progress and compaction summaries; do not make it a permanent preference or assume it carries into a new session.
- Revocation takes effect immediately: stop new assignments and stop outstanding delegated work where supported. Before taking over files, confirm that the old worker has stopped; if cancellation is unavailable, wait or use nonconflicting work rather than introducing competing writers.
- If interaction is unavailable and no choice was supplied, proceed directly and state that delegation was not enabled. If agents are unavailable, state the limitation and continue directly. Silence and loading this skill do not authorize delegation or change runtime permissions.

## 2. Split Work by Verifiable Outcome

- Delegate when a bounded investigation, implementation slice, or review can progress with limited coordination. Keep trivial edits, tightly coupled changes, and unsettled cross-cutting design with the coordinator when delegation would cost more than it helps. Do not invent parallel work merely to use more agents.
- Give each assignment one self-sufficient outcome with observable acceptance and ownership. Include implementation, tests, runnable check setup, evidence, and documentation within the worker's tools/environment and budget. Do not assign "implement now, have someone else verify later," plan routine partial returns, or bundle unrelated outcomes. Independent review is separate post-plan work.
- **Default worker budget:** aim for roughly 200k–400k tokens of all-in work and allow up to 50 tool invocations. Use the runtime's smaller available context limit when needed and leave headroom for verification and the final return. Include instructions/context loading, source and tool output, investigation, reasoning, edits, checks, and handoff. This is a sizing range, not a minimum to consume: finish and return as soon as the outcome is complete.
- Put the selected token budget and a cap of at most 50 tool calls in every brief. Count individual tool calls inside batches; do not conceal unbounded work in one script or long-running command. Return before exhausting the token budget or at the tool-call cap, whichever comes first. There is no default minute-based deadline; honor any explicit user/runtime time limit. Workers may not renew their budget, launch continuation agents, or use compaction to reset accounting. Increasing the token range or 50-call cap requires explicit user authorization. If token accounting is unavailable, state that limitation, use a conservative context estimate and the observable call count, and do not claim runtime enforcement that does not exist.
- Split plan tasks into assignments only when budget, ownership, or prerequisites require it, not elapsed minutes. Worker limits are not a coordinator/session budget. Keep dispatch details in briefs and evidence; follow [bounded-plan rules](../plan/SKILL.md#keep-plans-bounded-and-prefer-subplans) without creating a plan for each dispatch or hiding extra outcomes.
- Before dispatch, ask whether the worker can read the named context, produce the result, run its focused checks, and return within the brief's budget. If not, narrow the question or change. Separate an unresolved investigation from implementation that needs its decision; give the investigation a bounded method, evidence output, and exit condition. Supply a likely entry point and search boundary instead of sending a worker to rediscover the whole architecture.
- Identify real prerequisites, their output contracts, and each consumer. Settle shared interfaces, invariants, error behavior, and ownership before parallel implementation. Assign the shared contract to one owner or sequence its edits explicitly.
- Give every writable file or module one active owner. Also consider shared test fixtures, generated files, dependency manifests/lockfiles, databases, services, ports, and build outputs. Disjoint source files do not establish that execution is independent. Serialize conflicting operations or use supported isolation.
- Keep shared plan files (`README.md`, `history.md`, and shared design/contracts) coordinator-owned by default. Explicitly name any exclusive worker ownership in the brief and serialize other writers, including the coordinator. Workers return evidence and proposed checklist/history/contract updates; loading `implement` or a task template does not grant permission to edit those files. Only the coordinator marks canonical completion after acceptance, including when a worker exclusively prepared plan changes.
- For example, settle an input schema, delegate two consumers with disjoint ownership and behavioral checks, then verify the integrated path. Consumers that must redesign the schema are not parallel-ready.

**Ready when:** the worker can name what it will return, stay within the explicit token/call budget, act without inventing consequential decisions, and verify the outcome. Its ownership and prerequisites are clear, and the coordinator knows how to judge the result.

## 3. Write a Self-Contained Delegation Brief

Use the [delegation brief and return format](references/delegation-brief.md) in the assignment channel. It defines the required fields and final-status table; a short brief needs no separate document.

- Choose an available agent whose capabilities and permissions fit research, implementation, or read-only review.
- Supply an explicit ordered task list, even for one item: stable IDs, deliverables, acceptance, and dependencies. Reuse plan IDs or use assignment-local IDs without renumbering the plan. The list must fit one coherent assignment; workers may track internal steps but propose scope changes rather than altering assigned items.
- Give enough context to act independently: exact worktree/command directory, applicable instructions/skills, settled contracts, prerequisites, ownership/user changes, and authoritative references in reading order. Supply inaccessible facts directly; do not assume inherited conversation or dump the entire plan/history.
- Specify the selected budget, behavioral checks, and stop conditions using the template. Unknown commands remain discovery steps. Missing prerequisites/contracts, ownership conflicts, unavailable access, or an oversized assignment require an early return; diagnose failed checks only within the remaining budget.
- Workers finish only their assignment and return every original task under the [required final return](references/delegation-brief.md#required-final-return), including unfinished and unstarted items. Linked plans and skills do not authorize adjacent work, budget renewal, or further delegation.

## 4. Dispatch and Coordinate

- Track assignments, plan/task and agent IDs, owners, prerequisites, and acceptance under the [progress tracking contract](../implement/SKILL.md#progress-tracking-contract). Mark dispatch in progress before launching. On return, promptly check delivery against the brief and record supported completion in both lists; do not park it awaiting independent review. Update genuine blockers/rejections explicitly. Keep worker detail in briefs and worker-local tracking.
- Dispatch independent, ready assignments concurrently when supported. Bound concurrency by actual runtime limits, integration/review capacity, and shared resource constraints; do not assume unlimited workers or that a tool call runs in the background.
- Once work is delegated, do not duplicate that scope yourself. Continue with distinct ready work, integration preparation, or another nonconflicting task. Keep dependent assignments blocked until their actual prerequisite output is available.
- Use the runtime's normal completion notifications or task continuation mechanism. Preserve task IDs for focused follow-ups; avoid repeated polling or restarting the same assignment without accounting for its existing work.
- Where the runtime exposes token/call usage, status, or cancellation, use it to enforce the assigned bound. If a worker overruns, request a bounded status/return or stop it where supported, then inspect its partial result before deciding on a scoped follow-up. Do not silently extend the budget, auto-resume the same broad task, or assume unsupported controls will stop a synchronous task tool.
- Route contract changes through their owner, update affected briefs, and notify or pause dependent workers. On failure, inspect partial edits and evidence before retrying, narrowing, reassigning, or taking over. Confirm ownership transfer before another writer begins and avoid blind retry loops.
- Separate worktrees isolate edits only when supported and useful; they still need compatible contracts and integration. Do not create or switch worktrees automatically against the selected implementation target. If isolation is used, record how the result reaches that target and which checks must run after integration. Commit, push, PR, and tracker actions still require their own authorization.

## 5. Verify and Accept Returned Work

This is coordinator receipt and integration of a self-checked delivery, not a separate external verification gate. Use the agreed task-owned acceptance; independent [verify](../verify/SKILL.md) audits can follow plan completion.

1. Reconcile every original ID/task, in order, against the required return table. Flag omissions, substitutions, unsupported DONE claims, and scope additions. Account for all acceptance criteria and limitations; confirm the reported checks cover the delivered worktree/state.
2. Inspect the actual diff, new/untracked files, callers, and outputs for ownership, preserved user work, compatibility, shared contracts, and scope. A summary is not the delivery.
3. Check that assertions exercise the required boundary with independent expectations and relevant failure cases. Implementation-mirroring tests, mocked-away boundaries, and weaker substitutes do not establish acceptance.
4. Reuse sufficient worker evidence with known commands, environment, scope, and results. Run missing or invalidated task-owned checks, including integration checks affected by coordinator edits. Do not demand another reviewer or independently repeat passing checks as a ritual.
5. Return defects with the failing criterion, evidence, and a bounded correction, or take over after confirming ownership transfer. Keep failed/blocked criteria open. Optional reviewers need scoped instructions and delegation authorization; agreement alone is not evidence.
6. Integrate into the selected target and check cross-task contracts and combined behavior. Record PASS, FAIL, or UNVERIFIED at the audited scope; accept completion only with required evidence.

During an audit-only workflow, report findings and integration gaps without repairing source or integrating changes. Return those actions to the authorized implementation workflow.

Once the agreed outcome and its checks pass, record completion without waiting for broader audits or external validation. Those post-plan findings can inform a new bounded plan; they are not grounds for routine PARTIAL delivery.

## 6. Close or Hand Off

- Summarize the accepted behavior, integration checks, remaining failures or blockers, and next action. Distinguish returned work, accepted work, and integrated/verified work rather than reporting that all agents finished as proof of completion.
- At worker completion, blockage, or budget limit, inspect its return and partial edits. Issue a scoped follow-up or take over after ownership transfer when authorized work remains; a budget-limited return is not task completion.
- If work continues, retain the session delegation choice and scope, assignment/agent IDs, current owners, prerequisite changes, evidence, partial edits, and exact next actions in the existing progress/handoff location. Use the [implementation handoff](../implement/references/handoff-template.md) when applicable; do not create a competing status log.
- Continue ready work under the [whole-plan execution contract](../implement/SKILL.md#whole-plan-execution-contract); a worker return is a checkpoint.
