# Delegation Brief

Use this in the task tool's prompt or normal assignment channel. Always include the assigned task list and matching final-status contract; keep other fields only as needed for a self-contained assignment. Link existing authoritative instructions rather than creating another task document. Replace placeholders with inspected facts or label unknowns explicitly.

## Assignment

- **Outcome and purpose:** What observable result is needed and why.
- **Work type:** Research, implementation, or read-only review.
- **Root and working directory:** Exact selected worktree and where commands run; where the delivered result must land.
- **Authorization:** Relevant user scope and current session delegation choice. Honor that choice without re-asking. No further delegation unless separately authorized and supported; no implicit commit, push, PR, or tracker actions.
- **Budget:** Select an all-in token budget targeting roughly 200k–400k tokens, reduced for smaller runtime/context limits, and a cap of at most 50 tool invocations under the [worker defaults](../SKILL.md#2-split-work-by-verifiable-outcome). Include context loading, checks, and handoff; return at the first limit and earlier when finished. Do not impose a minute-based deadline unless the user/runtime requires one. State any accounting/enforcement limitation.

## Context and Boundaries

- **Read first:** Applicable project instructions, skills, task/acceptance criteria, and exact required reference sections in order. Include necessary facts the worker cannot access through those references.
- **Settled contract:** Inputs/outputs, interfaces, invariants, error cases, decisions, and existing implementations to reuse.
- **Prerequisites:** Ready outputs and where to find them; what to report if one is false or missing.
- **Write ownership:** Exact files/modules this worker owns, existing user edits to preserve, and other active owners. For research/review, state that source edits are prohibited.
- **Plan updates:** Shared overview, history, and design files remain coordinator-owned unless this brief names exclusive worker ownership. Return evidence and proposed updates for files outside that ownership. Do not mark canonical completion; the coordinator does that after accepting the result.
- **Execution constraints:** Shared fixtures, databases, services, ports, build outputs, or integration steps requiring serialization or supported isolation.
- **Size and stop conditions:** One coherent investigation/implementation/review within the token/call budget, with room for checks and return. Name entry points and search/ownership boundaries; a multi-file feature is suitable when explicitly scoped and within budget. Return early if initial inspection shows missing prerequisites, consequential decisions, ownership conflicts, unavailable access, or work that cannot fit. State the exit condition for investigations. Do not widen the search or try unrelated fixes to fill the budget.
- **Return boundary:** Complete only this packet, then return. Do not pick up subsequent plan tasks, follow a whole-plan implementation loop, renew the budget, or resume automatically after a partial result. The coordinator decides the next assignment.

## Assigned Tasks (Required)

The orchestrator supplies an ordered list with stable IDs. Preserve existing plan
IDs when suitable; otherwise use assignment-local IDs such as A1, A2. Each item
has an action/deliverable, acceptance criteria, and dependencies where needed.
One item is enough for a simple assignment. The worker may track internal steps,
but may not replace or expand this assigned list without coordinator agreement.

| ID | Assigned task | Acceptance criteria | Depends on |
| --- | --- | --- | --- |
| A1 | <Clear action and deliverable> | <Observable result and required evidence> | <ID or none> |
| A2 | <Next action in the same coherent assignment, if needed> | <Observable result and required evidence> | <ID or none> |

## Acceptance and Verification

- Observable criteria, relevant examples and edge cases, and the intended behavioral/output boundary.
- Known check commands, working directories, and expected results. State commands/environment still to discover rather than inventing them.
- Evidence to return: changed paths or findings with authoritative source locations, concrete results, failures and blockers. Never report unrun checks as passing or weaken the criterion to fit available tools.

## Required Final Return

The final output must lead with the status of the orchestrator's assigned list,
not a replacement summary or the worker's own rewritten checklist. Return one row
for every original task, using the same IDs, task text, and order, even when work
is blocked or the budget is exhausted. Do not omit, merge, or renumber items.

| ID | Assigned task | Status | Evidence / checks | Remaining work / blocker |
| --- | --- | --- | --- | --- |
| A1 | <Original task text> | <DONE / PARTIAL / BLOCKED / NOT_STARTED> | <Paths, sources, outputs, and check results> | <Concrete remainder, blocker, or none> |
| A2 | <Original task text, if assigned> | <Status> | <Evidence or checks not run and why> | <Concrete remainder, blocker, or none> |

Task statuses mean:

- **DONE:** All of this item's acceptance criteria are supported by current
  evidence, including its required checks. Implementation without required
  verification is not DONE.
- **PARTIAL:** Some work is complete, but implementation, checks, or acceptance
  remain unfinished or failing. State what exists and what remains.
- **BLOCKED:** The item cannot proceed because a prerequisite, access, decision,
  or other dependency is missing. State the blocker, any partial work, and the
  smallest action needed to unblock it.
- **NOT_STARTED:** No work was done on this item. State why, such as reaching the
  assignment budget before starting it or waiting for an earlier item.

Within the evidence column or concise supporting details, record check/criterion
results as PASS, FAIL, or UNVERIFIED; those evidence results are distinct from
task status. Include exact commands, working directories, outcomes/exit status,
and the revision or changed-file state checked. Separate baseline failures, new
failures, and checks not run with their reasons. Research findings cite source
paths/URLs; implementation lists changed paths.

After the table, add only necessary budget usage/accounting limitations,
unresolved decisions, partial-edit details, integration checks, and proposed
follow-ups. Label new discoveries separately rather than adding tasks to the
assigned list or treating them as authorized work. Keep raw output bounded;
include useful failure excerpts or existing evidence paths. The coordinator
verifies these worker-reported statuses before accepting work or updating the
parent plan's completion state.

## Example: A Bounded Investigation

The following paths and commands are illustrative; replace them with the actual repository's inspected paths before dispatch.

> Research only; do not edit source. In the selected `/work/service` worktree,
> identify whether the named payment-retry handler reuses a persisted request
> identity after a lost response. Use an all-in planning budget of roughly 300k
> tokens, capped by the runtime's smaller available context with reporting
> headroom, and at most 50 tool invocations. Return at the first limit or sooner
> when the question is answered; there is no minute-based deadline. Delegation is
> enabled for this investigation; do not launch further agents or ask the user
> again. Read `AGENTS.md`, then the retry contract in `docs/payments.md` and its
> named handler and persistence helper/tests. Limit the investigation to that
> retry path and its immediate persistence boundary. Assigned tasks:
>
> 1. **A1 — Locate the retry request identity.** Acceptance: cite the named handler
>    and persistence helper showing where the identity is read or stored.
> 2. **A2 — Trace retry after a committed write and lost response.** Depends on A1.
>    Acceptance: state whether the identity is reused, with authoritative code
>    references and any relevant test evidence; identify unverified behavior.
>
> Return early if resolving
> it requires a wider architecture investigation or missing dependency; do not
> audit all payment failures or propose a new payment design. Stop once that
> question has traceable evidence. Return file/symbol references, distinguish
> code inspection from executed evidence, name relevant existing tests and any
> check commands you actually ran from `/work/service`, and identify the smallest
> follow-up needed for any unverified case. The coordinator will validate the
> decisive claims before assigning another packet. Return after this assignment;
> do not continue to implementation or renew the budget yourself. Your final
> output must start with the task-status table for A1 and A2, preserving their
> task text and order, with evidence and any remaining work/blockers for each.
