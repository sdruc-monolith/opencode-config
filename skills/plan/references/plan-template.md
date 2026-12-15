# Plan Overview Template

Write this as `README.md` inside `<NNN><optional-letter>_<name>/`. Use the plan ID and descriptive title as the generated document's heading. Keep the overview compact; put substantial task details in files based on [the task template](task-template.md).

Follow the skill's [plain-language guidance](../SKILL.md#write-clear-technically-precise-plans): explain the outcome and approach in simple language, define unfamiliar terms, and preserve exact constraints in the overview or clearly linked details.

## TL;DR

The user-visible or caller-visible outcome, chosen approach, and why it matters, in a few sentences.

## Current State

- What is implemented and verified, what remains, and the immediate blocker if any.
- Source repository/worktree and baseline revision when known. Explicitly define the selected implementation worktree root for source paths and commands; document links are relative to this plan directory. An external plan or artifacts location is not a destination for implementation code.
- Parent and related plans, linked by title with dependencies and any superseded scope. Each plan owns its checklist.

This is a brief orientation, not a second progress list. The checklist below is authoritative for individual task status and dependencies.

## Global Constraints and Decisions

- The few invariants, public contracts, compatibility requirements, and scope boundaries every implementer must know.
- A concise architecture/organization summary: owning modules, dependency direction, and shared functionality to reuse or consolidate.
- Important settled decisions and their rationale. Link detailed shared contracts in `design.md` only when multiple tasks need them; otherwise keep detail in its owning task.
- For pipelines, summarize critical schema, row-grain, null/cardinality, and rerun/publication guarantees. Put extensive schema tables and examples in the relevant task or shared design section.

## Reading Order

1. Read this overview to understand scope, constraints, status, and dependencies.
2. Select the user-requested task if unblocked, otherwise the next ready task within the authorized scope.
3. Read that task file, the history entries linked beside its checklist item, and its explicit required references/source files. Follow linked corrections where relevant; do not load the entire plan directory or history by default.

Index shared design sections and supporting reports here with a short description of when each is needed. Required knowledge must be in the current plan or explicitly named references, not assumed from earlier conversation.

## Checklist and Task Index

Include 1–9 concrete tasks under the [bounded-plan rules](../SKILL.md#keep-plans-bounded-and-prefer-subplans), each sized using [Slice the Work](../SKILL.md#3-slice-the-work). No empty/index-only plans or duplicated child checklists.

Replace each title with a relative Markdown link to its task file; for a README-only plan, link to the inline work section. T01 corresponds to `01_<task-name>.md`. These are illustrative incomplete entries to replace with the actual task graph:

- [ ] **T01: Shared contract and fixtures** — ready; workstream: foundation; depends on none.
- [ ] **T02: Transformation** — pending; workstream: transformation; depends on T01 for the input/output contract and fixtures.
- [ ] **T03: Output writer** — pending; workstream: storage; depends on T01 for the output contract and fixtures.
- [ ] **T04: Connect transformation to output** — pending; workstream: integration; depends on T02 and T03 for the checked transformation and writer; owns the runnable end-to-end flow and its checks.

Keep IDs stable and dependencies explicit; numbering is not execution order. Use pending, ready (prerequisites and decisions settled), blocked with a reason, or in progress.

Here T02 and T03 are parallel-ready after T01. Describe each workstream's ownership, inputs, outputs, and integration point. Resolve shared-edit/interface conflicts first; do not invent parallelism for sequential work. This checklist owns persistent task status and dependency edges.

Maintain this checklist and its task-ID-mapped harness view at each work transition under the [progress tracking contract](../../implement/SKILL.md#progress-tracking-contract), not just at handoff.

Check an entry when its implementation and task-owned checks pass, attaching evidence. Missing required checks keep it open; awaiting post-plan review does not. Do not plan partial deliverables or a generic final sign-off task. Task documents contain acceptance/results, not a competing progress checklist.

Add checklist-linked history for consequential events using [the history template](history-template.md); keep corrected instructions in their owning task/design.

## Whole-Plan Acceptance

- A1: An observable outcome with concrete inputs and expected behavior.
- A2: A relevant compatibility, failure-path, or integration requirement.
- Map each criterion to its owner and runnable checks, including combined behavior where relevant. Every task must be completable by its implementer with available inputs/tools/environment.

## Post-Plan Review (If Needed)

Name independent audits or broader external validation separately from implementation acceptance. They follow plan completion and do not keep tasks partial. State what the plan does and does not establish; findings may form a new bounded plan. Omit this section when no such review is needed.

## Open Questions and Assumptions

Separate unresolved decisions from reversible assumptions, identify affected task IDs, and state the smallest action needed to resolve each blocker. Ready implementation tasks must not depend on unanswered consequential questions.

## Resume Here

Name the next task, why it is unblocked, and the exact starting file or command. If work is interrupted, state the next unfinished action and point to its evidence/handoff. If everything is blocked, identify the next decision or investigation instead.

When the implementation plan is complete, say so; keep optional post-plan review separate rather than inventing a pending implementation task.

## Small-Plan Adaptation

For a small plan, keep one inline work section with the outcome, relevant source, short implementation steps, and concrete verification. Point the checklist to that section and omit task files and `design.md`. Retain the TL;DR, applicable constraints, acceptance, and next action.
