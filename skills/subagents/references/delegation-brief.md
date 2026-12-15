# Delegation Brief

Use this in the task tool's prompt or normal assignment channel. Always include the assigned task list and matching final-status contract; keep other fields only as needed for a self-contained assignment. Link existing authoritative instructions rather than creating another task document. Replace placeholders with inspected facts or label unknowns explicitly.

## Assignment

- **Outcome and purpose:** What observable result is needed and why.
- **Work type:** Research, implementation, or read-only review.
- **Root and working directory:** Exact selected worktree and where commands run; where the delivered result must land.
- **Authorization:** Relevant user scope and current session delegation choice. Honor that choice without re-asking. No further delegation unless separately authorized and supported; no implicit commit, push, PR, or tracker actions.
- **Budget:** Selected all-in token and tool-call limits under [worker defaults](../SKILL.md#2-split-work-by-verifiable-outcome), including checks and return; state accounting limitations and any explicit user/runtime deadline.

## Context and Boundaries

- **Read first:** Applicable project instructions, skills, task/acceptance criteria, and exact required reference sections in order. Include necessary facts the worker cannot access through those references.
- **Settled contract:** Inputs/outputs, interfaces, invariants, error cases, decisions, and existing implementations to reuse.
- **Prerequisites:** Settled outputs and available inputs/tools/environment for both implementation and the worker's checks. Resolve known missing prerequisites before dispatch; state what to report for unexpected mismatches.
- **Write ownership:** Exact files/modules this worker owns, existing user edits to preserve, and other active owners. For research/review, state that source edits are prohibited.
- **Plan updates:** Follow [shared-plan ownership](../SKILL.md#2-split-work-by-verifiable-outcome). Name any exclusive worker ownership; otherwise return proposed updates. The coordinator accepts completion.
- **Live tracking:** Maintain the worker's native harness checklist for the assigned IDs at start and each transition under the [progress contract](../../implement/SKILL.md#progress-tracking-contract). Keep incomplete/blocked items open and reconcile before returning. Worker-local completion does not mark the coordinator's plan accepted.
- **Execution constraints:** Shared fixtures, databases, services, ports, build outputs, or integration steps requiring serialization or supported isolation.
- **Stop conditions:** Entry points and search boundaries; investigation exit condition. Return early for missing prerequisites/decisions, ownership conflicts, unavailable access, or oversized scope. Diagnose failed checks within the remaining budget, then return partial work and the smallest follow-up.
- **Return boundary:** Return when complete, blocked, or at the first budget limit. Do not take subsequent plan tasks, widen scope, renew budgets, or resume automatically; the coordinator assigns follow-up work.

## Assigned Tasks (Required)

Supply an ordered list with existing plan IDs or assignment-local IDs such as A1.
One item is enough. Workers may track internal steps but need coordinator
agreement to change assigned items.

| ID | Assigned task | Acceptance criteria | Depends on |
| --- | --- | --- | --- |
| A1 | <Clear action and deliverable> | <Observable result and required evidence> | <ID or none> |
| A2 | <Next action in the same coherent assignment, if needed> | <Observable result and required evidence> | <ID or none> |

## Acceptance and Verification

- Observable criteria, relevant examples and edge cases, and the intended behavioral/output boundary.
- Runnable worker-owned check commands, setup, working directories, and expected results. Resolve feasibility before dispatch; do not make independent review or unavailable external validation part of the completion gate.
- Evidence to return: changed paths or findings with authoritative source locations, concrete results, failures and blockers. Never report unrun checks as passing or weaken the criterion to fit available tools.

## Required Final Return

Lead with one row per original task, preserving IDs, task text, and order,
including unfinished/unstarted work. Do not substitute a narrative summary,
omit tasks, merge them, or renumber them.

| ID | Assigned task | Status | Evidence / checks | Remaining work / blocker |
| --- | --- | --- | --- | --- |
| A1 | <Original task text> | <DONE / PARTIAL / BLOCKED / NOT_STARTED> | <Paths, sources, outputs, and check results> | <Concrete remainder, blocker, or none> |
| A2 | <Original task text, if assigned> | <Status> | <Evidence or checks not run and why> | <Concrete remainder, blocker, or none> |

Task statuses mean:

- **DONE:** Current evidence establishes that all acceptance criteria and required checks pass.
- **PARTIAL:** Work exists, but implementation/checks/acceptance remain unfinished or failing; state the remainder.
- **BLOCKED:** A missing prerequisite, access, decision, or dependency prevents progress; state partial work and the smallest unblock action.
- **NOT_STARTED:** No work done; state why.

Construct assignments for DONE delivery. PARTIAL/BLOCKED describe unexpected
prerequisites, failed task-owned checks, or genuine limits, not normal milestones.
Passing all task-owned checks is sufficient for DONE; post-plan review is separate.

Record check/criterion results as PASS, FAIL, or UNVERIFIED, distinct from task
status. Include exact commands, working directories, outcomes/exit status, and
the revision or changed-file state checked. Separate baseline/new failures and
unrun checks with reasons. Distinguish inspection, executed evidence, and inference.
Research cites source paths/URLs; implementation lists changed paths.

After the table, include only needed budget usage/accounting limitations,
decisions, partial edits, integration notes, and proposed follow-ups. Label new
discoveries separately; they do not expand authorization. Bound raw output to
useful excerpts or evidence links. Worker statuses remain proposals until
coordinator acceptance.
