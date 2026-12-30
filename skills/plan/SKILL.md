---
name: plan
description: Plan substantial features, architecture changes, migrations, and complex refactors. Use for explicit planning/scoping requests or consequential design and dependency decisions. Routine small edits should proceed directly without creating a plan.
---

# Plan

Use the lightest planning that materially helps the task. When a durable plan is justified, make it executable by another session and save it as a numbered directory with a compact overview and outcome-oriented task files.

## Decide Whether Planning Is Needed

- Implement small, clear requests directly after inspection. Routine documentation/configuration edits, understood bug fixes, straightforward renames, and small test updates need no plan artifacts. Multiple files or tool calls alone do not justify a plan.
- For an explicit planning request, default to a concise conversational plan unless a saved artifact is requested. Use a short explanation or live checklist when sufficient; do not expand work to fill templates.
- Save a plan only when requested, required by project instructions, or needed to preserve consequential decisions and coordination for substantial work, such as a migration or cross-session handoff. Identify that concrete benefit before creating artifacts.
- Continue existing plans in place for routine corrections. Apply the same durability test before creating a linked subplan for substantial follow-up work; follow the bounded-plan rules below.
- Respect planning-only scope and edit permissions. Implementation authorization permits proceeding without a separate planning approval ceremony.

The directory and template rules below apply only when a saved plan is justified.

## Offer Optional Grilling

- At the start of planning, including a conversational plan, ask once whether to use `grilling` to stress-test it. Use the question tool with "Yes, use grilling" and "No, continue normally" choices and wait; otherwise ask in conversation. Honor an existing answer or direct grilling request, including on resume. Skip this offer for small implementation tasks.
- **Yes:** load [grilling](../grilling/SKILL.md), run the interview, and carry confirmed decisions into normal planning. Keep interview notes in the conversation; use the same overview, tasks, shared design, dependencies, and sizing rules. Grilling neither requires a saved plan nor authorizes implementation.
- **No, or grilling stopped:** continue normal planning with settled decisions and unresolved questions. Do not repeat the offer unless requested.
- If interaction is unavailable without a supplied preference, continue normal planning and state that grilling was skipped; silence is not consent.

## Plan Directory Contract

- Use the project's established plan location, defaulting to `artifacts/plans/` when none exists. Name each new plan directory `<NNN><optional-letter>_<name>/`, such as `018_model-import/` or `013b_state-driven-selection/`: three decimal digits, an optional lowercase subplan letter, and a descriptive lowercase hyphenated name.
- Honor a user-supplied plan ID. Otherwise inspect existing plan files and directories before assigning the next unused number; for a subplan, reuse the parent's number and choose the first unused lowercase letter, such as `019a` or `020b`. Preserve existing IDs and names, never overwrite an occupied ID, and resolve ambiguity rather than guessing a parent. Record parent/related-plan links and whether anything is superseded; a letter alone does not imply supersession.
- `README.md` is the entry point: TL;DR, global constraints, current state, canonical checklist/index, dependencies, next task, and whole-plan acceptance. Keep it short enough to read at every restart.
- Use `01_<task-name>.md`, `02_<task-name>.md`, and so on for coherent implementation outcomes. Task IDs and filenames remain stable after work starts; explicit dependencies determine execution order, not numbering alone.
- Create `design.md` only when several tasks need detailed shared contracts, architecture, or decisions. Keep a concise orientation in the overview and link exact required sections from tasks. Keep detailed execution evidence in report locations rather than growing the overview into a transcript.
- Record consequential mistakes, pitfalls, and revisions using [the history template](references/history-template.md). Correct current instructions first, then link the event beside each affected checklist item; create `history.md` only when needed.
- If a small saved plan is explicitly requested or required, keep the short steps and verification inline in `README.md`; this is a format fallback, not a reason to create plans for routine work. Add task files only when there are meaningful separate outcomes. Continue existing single-file plans in place unless migration is requested; do not bulk-convert historical plans.

`README.md` owns persistent task status and dependency edges. Task files own detailed instructions and acceptance; shared designs own cross-task contracts. The harness checklist is a live view mapped to these tasks, not another durable plan; avoid independent status lists in task/history/handoff files. Follow the [progress tracking contract](../implement/SKILL.md#progress-tracking-contract) within the current role and permissions. Brief reminders of critical invariants may point to their authoritative definition.

## Advisor Context (When Available)

- If `advisor_context` is available, register a saved plan after creating or selecting its canonical overview. Supply the actual `plan` path, the selected `implementationRoot`, and the current `task`/`taskID` and exact required `references` when applicable. Update by supplying changed fields: omitted fields stay unchanged, null clears a path, and changing plans clears stale task/reference pointers unless replacements are supplied.
- Registration provides review context only. It does not authorize implementation, change the user's goal, or transfer ownership of plan/checklist updates to the advisor.
- Keep plans optional: without a saved plan, the advisor uses the conversation, its saved goal, and available live checklist records. Never create plan files merely to satisfy the advisor.
- Registration does not activate supervision. Only the user's `/supervise <task>` command or configured optional message router does that. If setup is requested, reply with actual context through `advisor_context`, using `plan: null` for no saved plan and factual `checks`, `progress`, and `blockers` when known. These reports are not user authority.
- If the tool is unavailable, including in Codex or with the advisor disabled, skip registration and continue normally. Do not claim a registration succeeded. Do not call the advisor's internal `update_goal` tool; the advisor owns its interpretation of user intent.

## Keep Plans Bounded and Prefer Subplans

- Every plan, including each lettered subplan, must contain 1–9 concrete tasks with acceptance criteria and verification. Count investigation, integration, and completed tasks. Do not hide extra outcomes in nested checklists or combine oversized work to meet the cap; each task must fit one bounded working context.
- Do not create empty or index-only plans. Keep vague follow-ups in the existing overview until concrete tasks can be written.
- Split larger efforts into coherent lettered subplans with explicit outcomes, dependencies, and handoffs. Each plan owns its task checklist; link related plans without duplicating their tasks.
- Prefer a new subplan when new work would add a tenth task, introduce a substantial follow-up milestone, or require another material rewrite of the approach or remaining task graph. Keep ordinary clarifications, corrections, progress, and evidence updates in the owning plan. A subplan may refine the same overall objective; it need not be an unrelated project.
- Link parent and child in both directions and state what the child adds, replaces, or depends on. Preserve existing task IDs, completed evidence, and useful history; mark transferred or superseded work explicitly and point to its new owner rather than leaving two active copies. Do not retroactively split historical plans merely to satisfy the cap; put substantial new work in a bounded subplan.

## Write Clear, Technically Precise Plans

Apply these rules to all plan Markdown, including overviews, tasks, shared designs, and history:

- Write for a capable reader who is new to the project. Start with what will change and why, then give the technical details needed to implement and verify it.
- Prefer everyday words, active voice, short sentences, and descriptive headings. Name the component, action, and expected result; avoid vague instructions such as "handle edge cases" or "make it robust."
- Use technical terms when they carry necessary meaning. Explain unfamiliar terms and expand acronyms on first use; use the same term consistently afterward. Simplify the explanation, not the contract.
- Preserve exact file paths, symbols, commands, API/configuration names, types, units, limits, and conditions. State required behavior, compatibility constraints, and failure cases explicitly. Keep requirements distinct from suggestions, and facts distinct from assumptions or open questions.
- Break dense prose into focused bullets or numbered steps. Use a small concrete example when a rule is subtle, but retain the general rule and its exceptions; an example alone is not a specification.
- Keep the overview easy to scan. Put necessary detail in the owning task or design section and link it precisely rather than removing it for brevity.

For example, explain "idempotent publication" as "Publishing the same `run_id` again must not create a second output." Retain the technical term if useful, and specify any retry, conflict, or failure behavior the actual contract requires.

## Organization and Reuse Across Languages

Organize source code into cohesive modules by domain or capability, with clear responsibilities and dependency direction. Actively reuse and generalize common behavior so each shared rule or operation has one authoritative implementation. Evolve the structure as responsibilities grow, using the language's idiomatic modules, packages, and visibility mechanisms.

- Plan meaningful submodules as distinct responsibilities emerge rather than accumulating unrelated files in a flat source directory. Group code that changes together and keep entry points thin.
- Give shared capabilities descriptive homes at the narrowest boundary shared by their consumers. Prefer explicit ownership over catch-all `utils`, `helpers`, or `common` collections.
- Generalize behavior based on shared meaning, including differently written implementations of the same rule. Keep genuinely different business policies distinct and expose real variation explicitly.
- The smallest coherent change includes necessary extraction and reorganization. Minimize unrelated work, not the number of files changed; include relevant existing callers when consolidation requires it.
- Keep genuinely small programs simple. Each new directory or abstraction should represent a real responsibility or reusable capability rather than an empty architectural scaffold.

## 1. Establish the Request and Current State

- Identify the desired outcome and whether the user requested planning only or also authorized implementation.
- Use the native harness checklist for multi-step planning, updating it at work transitions. It tracks planning activities; completing a plan document does not complete its proposed implementation tasks.
- Inspect applicable project instructions, relevant code and callers, existing tests, documentation, and version-control state. Identify canonical development and verification commands from project automation.
- When the work introduces saved outputs, new artifact locations, or substantial storage use, load `artifact-management` or read [its instructions](../artifact-management/SKILL.md). Reuse established homes, justify retained outputs, and plan peak storage, bounded generation, and cleanup where relevant instead of adding folders for every milestone or attempt.
- Map current module responsibilities and dependencies. Search for existing implementations and reusable dependencies before proposing new functionality; identify both copied code and repeated business rules.
- Record current file paths and symbols as evidence. Clearly label proposed files and interfaces. Revalidate paths when resuming an older plan.
- Identify the selected implementation worktree separately from the plan location. Target code, tests, fixtures, and reusable scripts to that worktree's established source/test/tooling layout, never to `artifacts/`, plan/report directories, or external scratch paths. A plan stored elsewhere must still resolve implementation paths and check commands against the selected worktree.
- Distinguish observed behavior, desired behavior, assumptions, and unresolved decisions. Respect existing public contracts and supported environments.
- For Python architecture, dependencies, or data processing, load `python-engineering` using the runtime's skill mechanism, or read its `SKILL.md` when skills are file-based. Read its data-pipeline reference when schemas, joins, storage, or incremental processing are involved.

**Done when:** the objective, affected boundaries, current behavior, and relevant constraints are grounded in inspected evidence.

## 2. Resolve Decisions That Affect the Approach

- Investigate discoverable facts yourself. Ask the user about consequential choices the repository and request do not settle, supplying a recommendation and trade-off.
- State reasonable, reversible assumptions and continue independent planning. Mark a blocking question against only the work that depends on it.
- Compare alternatives when the choice materially affects correctness, compatibility, operational cost, or maintainability. Prefer the smallest design that meets the real requirements.
- When uncertainty needs an experiment, define its question, bounded scope, evidence, and exit condition. A planning-only or read-only session specifies the experiment rather than executing code changes.
- Record the reason for a decision in the owning task or shared design document. Keep current instructions current and label superseded material as history. Use the project's ADR convention only for significant, durable trade-offs.

**Done when:** each implementation-blocking decision is resolved or explicitly attached to a blocked step; assumptions are visible.

## 3. Slice the Work

- Write observable acceptance criteria, then break the change into achievable, self-sufficient outcomes. Each task owns its implementation, tests, runnable checks, and necessary documentation; it can touch multiple modules. Split by meaningful outcomes, not individual edits, implementation versus testing, or implementation versus sign-off.
- A ready task must be completable by its implementer with the named inputs, settled prerequisite outputs, available tools/environment, and budget. Confirm a runnable check path before readiness; include needed fixtures or test setup in the task or a concrete prerequisite. Another person's sign-off, a future audit, unavailable production access, or an unavailable service must not be its completion gate. Do not plan routine PARTIAL returns or tasks that end with "implementation done, verification elsewhere."
- Separate task-owned checks from post-plan review. The former prove the task's stated outcome and belong inside it. Independent audits, broader external validation, and deployment certification happen after the implementation plan is complete; record their scope separately and let findings inform a new bounded plan. State that boundary up front, without pretending local evidence proves external behavior or silently dropping an explicitly requested external deliverable.
- Build an explicit dependency graph. A task depends on another only when it needs that task's decision, interface, verified output, or resolution of a shared-edit conflict. State what each prerequisite supplies; numbering and preferred presentation order are not dependencies.
- Group independent tasks into parallel workstreams instead of making one artificial serial chain. Identify each stream's owned modules/files, inputs, outputs, and integration point. Settle shared contracts in prerequisite tasks; resolve overlapping edits through clear ownership or explicit sequencing before declaring streams parallel-ready. Workstream planning does not itself authorize delegation or concurrent edits.
- For proposed delegation, consult [subagents](../subagents/SKILL.md) for worker budgets, ownership, briefs, and acceptance. Planning an assignment does not authorize launching workers or implementing it.
- For substantial changes, include the proposed module/package layout, responsibility of each affected boundary, public interfaces, and dependency direction. Name implementations to reuse or consolidate and the callers to migrate; explain when superficially similar behavior should remain separate.
- Prefer a narrow end-to-end path that can be exercised independently. For a pipeline, start with representative input flowing through the actual transformation to its output boundary.
- Scope prerequisite refactoring to the change, including behavior-preserving extractions and module moves needed for coherent organization and reuse. For wide migrations, use expand, migrate, contract when that lets intermediate states remain compatible; otherwise identify the required atomic integration boundary.
- For large efforts, separate investigation tasks from implementation tasks. Give investigations a question, bounded method, and decision/evidence output. Mark implementation that depends on unresolved design as blocked, rather than leaving a less capable implementer to invent the answer.
- Size every task, including investigation and integration, to one bounded working context: roughly 200k–400k tokens of all-in work or the runtime's smaller limit, with headroom. Include instructions, conversation, references, source/tool output, implementation, debugging, verification, and recording results. This is neither a minimum to consume nor a precise estimate to claim. It sizes tasks, not the implementation session; follow [whole-plan execution](../implement/SKILL.md#whole-plan-execution-contract) when implementing and [worker limits](../subagents/SKILL.md#2-split-work-by-verifiable-outcome) when delegating.
- Split oversized tasks before marking them ready. Each needs a complete outcome, bounded context, implementer-run checks, and an output contract. Keep tightly coupled edits together; if too large, introduce a compatible intermediate boundary or prerequisite investigation/refactor. Compaction does not make an oversized task acceptable, and task boundaries are not approval or handoff gates.
- Settle consequential design choices before a task becomes ready. Define domain terms, important interfaces, invariants, error behavior, existing abstractions to reuse, and callers to migrate. Give a short worked example when semantics are subtle, and explain what to report if a prerequisite is false.
- Choose test boundaries from observable contracts and existing tests. Use unit, integration, file-output, or runtime checks where they provide useful evidence. Testing effort should match behavior and risk.
- Name check commands and required setup. Unknown verification feasibility requires bounded discovery before implementation readiness; do not assume a package manager, checker, coverage target, or external access.
- Cover combined behavior through task-owned runnable integration checks. Add a final integration task only for a real integration outcome with its own achievable checks, not as a generic audit/sign-off gate or a place to defer component testing.

Use [the overview template](references/plan-template.md) for `README.md` and [the task template](references/task-template.md) for each implementation or investigation file. Omit irrelevant sections, but retain the context and verification needed for an unfamiliar implementer.

**Done when:** each ready task fits one working context and can be implemented and checked to completion by its owner without reconstructing the conversation, inventing decisions, or waiting for external verification. Dependencies, ownership, and any separate post-plan review are explicit. If all work is blocked, name the decision or investigation needed to unblock it.

## 4. Deliver the Plan

- When a saved plan passes the planning-necessity check above and editing is permitted, create the plan directory and return its `README.md` path with a concise summary. For a conversational planning request, return only the detail the task needs; no directory proposal or full template is required. Do not claim an unsaved plan is on disk.
- Review the Markdown for clarity and technical fidelity: can an unfamiliar reader explain the outcome, follow each action, and recognize success? Replace unnecessary jargon and dense phrasing, then check that no requirement, condition, exception, or uncertainty was lost or changed.
- Check that each new or expanded plan has 1–9 concrete tasks, every task is indexed, links resolve, dependency IDs exist, the dependency graph is acyclic across linked plans, and each task's required context is explicit. For history links, verify unique entry IDs and matching heading anchors, not just file existence. Document source-path roots and command working directories, especially when the plan and code live in different worktrees.
- Keep the checklist authoritative: use unchecked entries labeled pending, ready, in progress, or blocked; check completion when task-owned acceptance and checks pass. Awaiting post-plan review does not leave a task open. Record evidence first, then update the overview and next task; reopen active-plan entries when their task-owned evidence is invalidated.
- Specify the reading sequence: overview, selected task, its checklist-linked history entries, then required references and source. Read linked corrections as needed, without loading unrelated task details or the entire history by default. Whole-plan verification must still cover every required outcome and integrated acceptance.
- Keep one authoritative owner for each task and contract across the parent and linked subplans, and link supporting evidence. Publishing issues or changing tracker state requires user authorization.
- End with the next executable step and any blocking decision. A plan with blockers is usable for its unblocked work, not a claim that every decision is settled.
- Planning-only requests stop here. If implementation was also requested and permissions allow it, load `implement` and continue with the plan.

Skill loading does not change agent mode or permissions. This workflow requires no subagents; use delegation only when explicitly authorized by the user or applicable instructions.
