# Implementation Handoff

Use only when a user-requested pause, an explicit user/runtime limit, or blockers affecting all remaining work interrupt implementation. A task-sizing estimate, verified chunk, or completed task does not by itself justify ending the implementation run. For supported context compaction, preserve this state and resume execution instead of treating the summary as a final response. Keep it brief and omit empty fields. Return it in the conversation unless saving is requested or part of the authorized workflow; use the project's established artifact location when available.

## Goal and Source

- Request and authoritative plan/specification path or URL. For a plan directory, link its `README.md`, current task ID/file, and exact required shared references in reading order.
- Acceptance criteria being implemented.
- Full authorized scope, remaining plan/subplan work, and the concrete stopping condition; name the actual limit when one forced the interruption.

## Current State

- Branch/revision if available; relevant staged, unstaged, and untracked changes.
- Reconcile the canonical checklist and native harness view under the [progress contract](../SKILL.md#progress-tracking-contract) before handing off. Link the saved checklist and evidence instead of duplicating task status here; note any failed/unavailable update and the exact unsaved correction.
- In-progress slice and incomplete edits that the next session must understand.
- Existing user work that overlaps this task.
- If delegation was considered or used: current session choice and scope, active assignment/agent IDs, owners, budgets and complete/blocked/budget-limited returns, accepted work, and any pending ownership transfer. Preserve the choice across compaction within this session; a new session must establish its own authorization under [subagents](../../subagents/SKILL.md).

## Decisions and Deviations

Link the current task/design decisions and relevant stable history entries from the checklist. Record consequential mistakes, pitfalls, and revisions in the plan's history before handing off when editing is allowed; avoid creating a second history in this handoff. If saving is unavailable, include the proposed entry and affected checklist links, clearly marked unsaved.

## Verification

| Requirement/check | Result | Evidence and scope |
| --- | --- | --- |
| Outcome or command | PASS / FAIL / UNVERIFIED | Command, working directory, result, and the revision/worktree state it covered |

Separate baseline failures from new failures. Note when subsequent edits invalidated earlier evidence. Redact credentials and sensitive payloads.

## Resume Here

- Next unblocked task and exact files/symbols to inspect, consistent with the overview's dependencies and authorized scope. Read overview, task, and required references rather than the entire directory.
- Blocking decisions, failed approaches worth avoiding, and missing environment prerequisites.
- Applicable skills, normally `implement` plus `python-engineering` for Python work.

The next session must revalidate this state against the current worktree before continuing.
