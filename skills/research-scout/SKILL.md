---
name: research-scout
description: Scout recent research matching Zotero interests, save accessible but technically specific digests, and import only user-selected papers. Use for paper discovery, research digests, and selective Zotero curation.
---

Save linked summaries for review; import papers only after explicit selection.
Use the current date and honor the user's constraints, including any
`user_prompt` guidance. A no-write request overrides all saving and indexing.
Default writes are limited to the digest document/note, their tags, and indexing:
no candidate paper items, PDF attachments, or unrelated library changes.

## Default workflow

1. **Learn interests.** Read `Research Interests Summary` and its child notes in
   Zotero's top-level `Research Interests` collection. If missing, infer interests
   from the collection tree, especially Physical AI, Agentic Scientific Discovery,
   SciML, Data Center, LLM, Battery, Semiconductor, and Anomaly Detection. If Zotero
   cannot be read, use known request/context interests and disclose incomplete
   personalization and duplicate checks.
2. **Find new work.** Search alphaXiv/arXiv for papers published or meaningfully
   updated **since the last successful digest for the same scope**, ending at this
   run's start time. Without a reliable checkpoint, use the last **24 hours** and
   disclose that fallback. Honor explicit date-window overrides. Select **up to
   10 strong summaries**, a ceiling rather than a target; do not backfill with
   older papers unless requested. Rank by interests and focus preferences, with
   limited adjacent/trending work only within scope.
3. **Check and read.** Deduplicate by normalized arXiv ID, DOI, title, or URL.
   Skip papers already summarized in earlier digests or already imported, unless
   a meaningful new version falls within the search window; explain what changed.
   Prior summary coverage is not a bibliographic import. Read full-text methods,
   results, and limitations through public HTML/PDF where possible; do not import
   papers just to read them.
4. **Write and save.** Use the format below, save the digest to Zotero, and return
   its numbered shortlist and confirmed links/keys. If nothing qualifies, save a
   short no-match digest. Finish unattended runs without waiting for a response.

## Reader model

Write for a technically knowledgeable reader mapping new work onto existing
knowledge, not studying every paper from scratch.

- Pair general concepts with named implementations inline: “A search algorithm
  (beam search plus backward elimination) explores combinations of LLM-generated
  equation terms.”
- Preserve established terms such as **ablation study**, **least squares**, and
  **holdout**. Briefly explain genuinely unfamiliar concepts; do not substitute
  vaguer paraphrases or hide mechanisms behind “solver,” “agent,” or “optimization.”
- Remove repetition and unnecessary background, not methodological substance.
  Avoid tutorials, unexplained lists of method names, and analogies that replace
  the actual mechanism. Aim for conceptual accessibility with technical specificity.

## Digest format

Title: `Research Scout Digest - <Concise Focus> - YYYY-MM-DD` (omit absent focus).
Start with the scope, exact search-window start/end (ISO 8601 with timezone),
search-completion status, priorities, access gaps, and a numbered shortlist with
one-line takeaways. Keep candidate numbers stable within the digest.

For each paper, give its exact title, available authors/date, a clickable canonical
paper link, a verified PDF link when available, and useful verified code/data links.
Keep these beside the summary, not just in an end-of-report source list.

Aim for **300–500 words per paper**, a soft target rather than a cap. Preserve
important detail even when it needs more space; do not pad sparse sources.

- **Why it matters:** the problem, familiar conceptual connections, and relevance
  to the user's interests.
- **What they did:** established framework → inputs and generated objects →
  named methods and data flow → novel mechanism → output and acceptance conditions.
  Explain what each component receives, does, produces, and passes onward.
  Distinguish generation, search, parameter fitting, selection, and verification;
  separate familiar machinery and implementation choices from the contribution.
- **What they found:** name the comparison or ablation, its conditions, and which
  claim the result supports. Keep metrics such as equation recovery and acceptance
  precision distinct, with accurate numbers, units, and comparison conditions.
  Explain unfamiliar metrics and their direction; cite decisive sections/tables/figures.
- **How convincing is it?** weigh the evidence and limitations: fair baselines,
  leakage, sample size/uncertainty, holdout performance, generalization, compute/cost,
  and assumptions as relevant. Separate observed weaknesses from unanswered questions.
- **Worth a closer look?** give a bounded judgment and the next thing to inspect,
  not a claim of independent replication or proof of validity.
- **What I checked:** name the sections read. If only the abstract is available,
  shorten the summary and mark technical validity unassessed; never invent missing
  methods, controls, or results. Distinguish author-reported findings from independent checks.

End with notable omissions/duplicates and selection instructions, for example:
`Add papers 2 and 4 from this dated digest to Zotero.`

## Zotero actions

### Save each digest

- Create one document item directly in `Research Interests`, never as a child of
  `Research Interests Summary`. Use the digest title, adding a short time to
  distinguish separate runs. Put status and shortlist in its abstract/summary.
- Save the **full linked summaries**, with the same numbering and reader model,
  in a child note titled `Paper Summary - <digest title>`, including scope and
  search-window/completion metadata, not a brief recap.
- Only a fully saved digest with a completed search is a successful checkpoint.
  Partial, failed, or no-write runs do not advance it; the next run covers the
  gap, including weekends or missed runs.
- Tag the document `research-scout-report` and its note `research-scout-summary`.
- If writes are prohibited/unavailable, the collection is missing, or saving is
  incomplete, return the full digest in the conversation/headless output with the
  actual storage status and any confirmed partial-write keys. Do not file it
  elsewhere, invent keys, or change research-interest source material.

### Import selected papers only

- Require explicit titles, DOIs, URLs, or entries from an identifiable digest.
  A scheduled run, generic “import good matches,” or a summary-count limit is not
  selection. Resolve numbers against the original digest/note, not a fresh search.
  If ambiguous or unavailable, import nothing and explain the needed identification.
- Recheck actual bibliographic items for duplicates; never reuse a digest record
  as the paper. Reuse existing paper keys without overwriting or duplicating notes.
- Import selected papers by arXiv URL or DOI, attaching PDFs when available.
  File into the best existing topic/specific collection, using nearby items to
  judge fit. Use a broader collection when uncertain; use `Research Interests`
  only when no better destination exists and disclose that fallback. Skip an
  import with no permitted destination. Create collections only on explicit request.
- For each new paper, create `Paper Summary - <paper title>` as a child note using
  the reviewed summary and links. For directly selected papers without a digest,
  use the same summary format. Tag papers `research-scout` plus useful topic tags
  and `adjacent-interest`/`trending` where applicable.
- An import-only follow-up reuses the existing digest; do not create another
  report or import unselected candidates. A missing digest collection does not
  block approved imports into existing topic collections.

For all saved records, add `alphaxiv`/`arxiv` source tags only for sources actually
consulted for that paper or digest; both or neither may apply.

After all writes finish, if new content was confirmed saved, run one incremental
`zotero_update_search_database` refresh when supported; never force a rebuild.
Skip for no-write runs or no confirmed new content. Report failed/unavailable/
unresolved indexing as unverified semantic visibility; never recreate records to fix it.

Return confirmed document/note keys, available Zotero links, exact collections,
and indexing status; for imports, also give paper/note keys and actual attachment
status. Label unavailable/unresolved outcomes rather than claiming success.

## Write safety and recovery

- Check backend capabilities from configuration/status and tool documentation.
  Local-only mode permits reads; writes require writable web/hybrid access.
  Do not expose credentials or create test items to probe permissions.
- Write sequentially, completing each paper's import, filing, and note before the
  next. A timeout is an **unknown outcome**, not a failed write.
- Before repeating creation, reconcile by DOI/arXiv ID/URL, then title if needed;
  inspect matching attachments, collections, and notes. For digest/note writes,
  inspect the target collection/parent for the expected title and content. Reuse
  confirmed keys and finish only missing work. Failed or ambiguous lookups mean
  no creation retry; report the uncertainty and continue independent work.
- Only after a successful lookup establishes an imported paper is absent, retry
  that import once with `attach_mode: none`; report actual PDF status. Never
  duplicate a saved digest parent because its summary-note creation failed.
- For a confirmed local desktop API failure on macOS only, allow one recovery
  cycle: `open -a Zotero` if stopped, or `osascript -e 'quit app "Zotero"'` followed
  by `open -a Zotero` if already running; retry after initialization. Do not restart
  for web/auth/permission failures, unknown backends, or non-macOS hosts. App
  recovery does not remove the need to reconcile unknown writes.
- Do not ask interactive questions during headless runs. Continue conservatively
  with feasible independent work and disclose blockers.
