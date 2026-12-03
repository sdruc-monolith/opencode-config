---
name: plan
description: Plan substantial features, architecture changes, migrations, and complex refactors. Use for explicit planning/scoping requests or consequential design and dependency decisions. Routine small edits should proceed directly without creating a plan.
---

# Plan

Use the lightest planning that materially helps the task. When a durable plan is justified, make it executable by another session and save it as a numbered directory with a compact overview and outcome-oriented task files.

## Decide Whether Planning Is Needed

- For a small, clear implementation request, inspect the relevant code, make the change, and verify it directly. Routine documentation/configuration edits, narrow bug fixes with an understood cause, straightforward renames, and small test updates normally need no written plan. Do not create plan directories, task documents, or history files for them.
- Requests to fix, add, improve, or investigate something are not automatically requests for a plan. Several tool calls, multiple touched files, or an ordinary inspect/edit/test sequence do not by themselves justify one. Investigate enough to understand the work before deciding that it needs formal planning.
- If the user explicitly asks for a plan but not a saved artifact, default to a concise plan in the conversation. A short answer or temporary task checklist is sufficient when there are no consequential design choices or dependencies to preserve. Do not expand a simple request merely to fill the templates.
- Create a saved plan only when the user requests one, applicable project instructions require one, or substantial authorized work has a concrete need for durable decisions and coordination, such as a complex migration, significant dependent milestones, or an expected cross-session handoff. Be able to state the specific benefit; otherwise proceed without creating an artifact.
- When continuing work covered by an existing plan, update its relevant task for small corrections and implementation details. Prefer a linked lettered subplan for substantial follow-up work, scope growth, or a materially changed approach rather than repeatedly rewriting the existing plan. Apply the same durability test; routine fixes still need no separate plan.
- Keep planning-only requests within planning scope and respect edit permissions. Conversely, an implementation request does not need a planning approval ceremony for routine work; continue with the authorized change.

**Decision rule:** if a short explanation or live checklist is enough to execute and verify the task, use that instead of creating a plan. The directory and template rules below apply only after a saved plan is justified.

## Offer Optional Grilling

- At the start of an actual planning effort, including a conversational plan, ask once: "Would you like to use the grilling skill to stress-test this plan through rounds of questions and recommended answers, or continue with normal planning?" Use the runtime's question tool when available, with explicit "Yes, use grilling" and "No, continue normally" choices, and wait for the answer. Otherwise ask in the conversation.
- Honor an explicit preference already given for this planning effort. A direct request for grilling counts as yes. Do not repeat the offer on a resumed plan or after the user has answered, and do not add this prompt to small implementation tasks that bypass planning above.
- **Yes:** load `grilling` using the runtime's skill mechanism, or read [its instructions](../grilling/SKILL.md) when skills are file-based. Run the interview with the current request and known context. After the user confirms the shared understanding, carry the decisions into the normal planning workflow below. Grilling does not by itself require a saved plan or authorize implementation.
- Use exactly the same plan structure with or without grilling. Keep interview notes in the conversation and incorporate confirmed decisions into the normal overview, owning tasks, and optional shared design. Preserve the same dependency/workstream index and per-task working-context sizing rules; do not create separate grilling artifacts or turn question numbers into task IDs.
- **No:** continue the existing workflow below without loading `grilling` or running its interview rounds. Still ask the focused consequential questions needed for ordinary planning.
- If the user stops grilling, resume ordinary planning with the settled decisions and explicitly unresolved questions. Do not offer grilling again unless they request it.
- If interaction is unavailable and no preference was supplied, continue normal planning and state that optional grilling was skipped. Never infer consent to grilling from silence.

## Plan Directory Contract

- Use the project's established plan location, defaulting to `artifacts/plans/` when none exists. Name each new plan directory `<NNN><optional-letter>_<name>/`, such as `018_model-import/` or `013b_state-driven-selection/`: three decimal digits, an optional lowercase subplan letter, and a descriptive lowercase hyphenated name.
- Honor a user-supplied plan ID. Otherwise inspect existing plan files and directories before assigning the next unused number; for a subplan, reuse the parent's number and choose the first unused lowercase letter, such as `019a` or `020b`. Preserve existing IDs and names, never overwrite an occupied ID, and resolve ambiguity rather than guessing a parent. Record parent/related-plan links and whether anything is superseded; a letter alone does not imply supersession.
- `README.md` is the entry point: TL;DR, global constraints, current state, canonical checklist/index, dependencies, next task, and whole-plan acceptance. Keep it short enough to read at every restart.
- Use `01_<task-name>.md`, `02_<task-name>.md`, and so on for coherent implementation outcomes. Task IDs and filenames remain stable after work starts; explicit dependencies determine execution order, not numbering alone.
- Create `design.md` only when several tasks need detailed shared contracts, architecture, or decisions. Keep a concise orientation in the overview and link exact required sections from tasks. Keep detailed execution evidence in report locations rather than growing the overview into a transcript.
- Create `history.md` in the plan directory when the first consequential mistake, pitfall, or revision occurs, using [the history template](references/history-template.md). Give entries stable headings such as `## H001`, linking to `history.md#h001` rather than line numbers. Add descriptive, comma-separated history links beside each affected checklist item; one entry can serve several tasks.
- If a small saved plan is explicitly requested or required, keep the short steps and verification inline in `README.md`; this is a format fallback, not a reason to create plans for routine work. Add task files only when there are meaningful separate outcomes. Continue existing single-file plans in place unless migration is requested; do not bulk-convert historical plans.

`README.md` owns task status and dependency edges. Task files own detailed implementation instructions and acceptance criteria; shared design documents own cross-task contracts. Maintain one progress checklist, not independent status lists in every file. Brief reminders of critical invariants may appear in tasks with a pointer to their authoritative definition.

History records what went wrong or changed, why, the resolution or remaining uncertainty, and evidence. Correct current task/design instructions first, then record the history and attach its links to the checklist. Preserve entry IDs and keep corrections traceable; history explains current instructions rather than replacing them. Record useful lessons and material revisions, not every typo or routine failed command.

## Keep Plans Bounded and Prefer Subplans

- Keep each plan to fewer than 10 tasks: at most nine total, including investigation, integration, and completed tasks. Apply this to conversational and saved plans, including each subplan. Do not hide extra independently verifiable outcomes in nested checklists or combine oversized work merely to meet the cap; each task must still fit one bounded working context.
- Split a larger effort into coherent lettered subplans with explicit outcomes, acceptance criteria, dependencies, and handoffs. Keep the parent as a concise scope and subplan index where needed; do not duplicate child task checklists there. Each task's status belongs to its owning plan, and cross-plan prerequisites link to the exact plan/task.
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

- Write observable acceptance criteria, then break the change into coherent, independently verifiable outcomes. Keep implementation, its tests, and necessary documentation together; a task can touch multiple modules. Split by meaningful work boundaries, not by document headings, individual functions, or one file per edit.
- Build an explicit dependency graph. A task depends on another only when it needs that task's decision, interface, verified output, or resolution of a shared-edit conflict. State what each prerequisite supplies; numbering and preferred presentation order are not dependencies.
- Group independent tasks into parallel workstreams instead of making one artificial serial chain. Identify each stream's owned modules/files, inputs, outputs, and integration point. Settle shared contracts in prerequisite tasks; resolve overlapping edits through clear ownership or explicit sequencing before declaring streams parallel-ready. Workstream planning does not itself authorize delegation or concurrent edits.
- When preparing assignments for subagents, consult [subagents](../subagents/SKILL.md) for explicit token/tool-call budgets, ownership, briefs, and coordinator acceptance. A coherent plan task can be one worker assignment when it fits roughly 200k–400k tokens of all-in work, the runtime's available context with headroom, and at most 50 tool calls; split it when those bounds or ownership/prerequisites require it. Preserve this workflow's planning-only scope; planning a delegation does not launch workers or authorize implementation.
- For substantial changes, include the proposed module/package layout, responsibility of each affected boundary, public interfaces, and dependency direction. Name implementations to reuse or consolidate and the callers to migrate; explain when superficially similar behavior should remain separate.
- Prefer a narrow end-to-end path that can be exercised independently. For a pipeline, start with representative input flowing through the actual transformation to its output boundary.
- Scope prerequisite refactoring to the change, including behavior-preserving extractions and module moves needed for coherent organization and reuse. For wide migrations, use expand, migrate, contract when that lets intermediate states remain compatible; otherwise identify the required atomic integration boundary.
- For large efforts, separate investigation tasks from implementation tasks. Give investigations a question, bounded method, and decision/evidence output. Mark implementation that depends on unresolved design as blocked, rather than leaving a less capable implementer to invent the answer.
- Always size each task, including investigation and integration tasks, to fit comfortably within one bounded working context. Aim for roughly 200k–400k tokens of all-in work, or the runtime's smaller available context limit. Budget for instructions, conversation, overview/task/references, source inspection, tool output, implementation, debugging, verification, and recording the result together. Leave headroom for unexpected findings; this range is not a minimum to consume or a precise estimate to claim. This is a per-task sizing guideline, not a cumulative implementation-session budget or a reason to stop after a task. An implementer continues across tasks until the entire authorized plan, required linked subplans, and integrated acceptance are complete. Delegated assignments must also fit the tool-call cap in [subagents](../subagents/SKILL.md).
- Split oversized tasks before marking them ready. Give each smaller task a concrete outcome, bounded required context, independent verification, and an explicit output contract for its consumers. Keep tightly coupled edits together where feasible; if they exceed the task-sizing guideline, introduce a compatible intermediate boundary or a prerequisite investigation/refactor instead of leaving one oversized task. The coordinator may preserve plan state across supported context compaction to continue from task to task; task boundaries and subplans are execution chunks, not automatic session handoffs or approval gates.
- Settle consequential design choices before a task becomes ready. Define domain terms, important interfaces, invariants, error behavior, existing abstractions to reuse, and callers to migrate. Give a short worked example when semantics are subtle, and explain what to report if a prerequisite is false.
- Choose test boundaries from observable contracts and existing tests. Use unit, integration, file-output, or runtime checks where they provide useful evidence. Testing effort should match behavior and risk.
- Discover exact check commands where possible; otherwise state what must be discovered and why. Do not assume a package manager, checker, or coverage target.
- Include integrated acceptance after the component work, normally as the final task for a multi-task plan. Passing individual tasks does not by itself prove the combined behavior.

Use [the overview template](references/plan-template.md) for `README.md` and [the task template](references/task-template.md) for each implementation or investigation file. Omit irrelevant sections, but retain the context and verification needed for an unfamiliar implementer.

**Done when:** each ready task fits one bounded working context and is executable without reconstructing the conversation or inventing consequential decisions, real dependencies and parallel workstreams are explicit, module ownership is clear, and every acceptance criterion has a verification approach. If all work is blocked, name the decision or investigation needed to unblock it.

## 4. Deliver the Plan

- When a saved plan passes the planning-necessity check above and editing is permitted, create the plan directory and return its `README.md` path with a concise summary. For a conversational planning request, return only the detail the task needs; no directory proposal or full template is required. Do not claim an unsaved plan is on disk.
- Review the Markdown for clarity and technical fidelity: can an unfamiliar reader explain the outcome, follow each action, and recognize success? Replace unnecessary jargon and dense phrasing, then check that no requirement, condition, exception, or uncertainty was lost or changed.
- Check that each new or expanded plan has at most nine tasks, every task is indexed, links resolve, dependency IDs exist, the dependency graph is acyclic across linked plans, and each task's required context is explicit. For history links, verify unique entry IDs and matching heading anchors, not just file existence. Document source-path roots and command working directories, especially when the plan and code live in different worktrees.
- Keep the checklist authoritative: use unchecked entries labeled pending, ready, in progress, or blocked; check an entry as completed only with verification evidence. Separate implemented-but-unverified work from completion. Record evidence first, then update the overview and next task; reopen affected entries when changes invalidate earlier evidence.
- Specify the reading sequence: overview, selected task, its checklist-linked history entries, then required references and source. Read linked corrections as needed, without loading unrelated task details or the entire history by default. Whole-plan verification must still cover every required outcome and integrated acceptance.
- Keep one authoritative owner for each task and contract across the parent and linked subplans, and link supporting evidence. Publishing issues or changing tracker state requires user authorization.
- End with the next executable step and any blocking decision. A plan with blockers is usable for its unblocked work, not a claim that every decision is settled.
- Planning-only requests stop here. If implementation was also requested and permissions allow it, load `implement` and continue with the plan.

Skill loading does not change agent mode or permissions. This workflow requires no subagents; use delegation only when explicitly authorized by the user or applicable instructions.
