---
name: research-scout
description: Find recent alphaXiv or arXiv papers matching Zotero research interests and save linked plain-language digests in Zotero, explaining methods, evidence, and limitations without unexplained jargon. Let the user assess summaries and explicitly select papers to import; never import papers automatically. Use for research scouting, paper digests, or importing user-selected papers.
---

Help me digest recent research and decide which papers deserve a place in my Zotero library. Optional user guidance, constraints, or limits are provided in the `user_prompt` tag:

<user_prompt>
Use any focus, constraints, or limits from the user's current request.
</user_prompt>

Use the current date as the reference date.

Goal:
Find relevant alphaXiv/arXiv papers and save a dated, easy-to-read digest with their summaries in Zotero. Explain what the researchers did, what they found, and how convincing the evidence is in simple terms, without losing the facts needed to judge the claims. Do not try to persuade me that a paper is valid; distinguish what its evidence supports from what remains unverified. Return a shortlist and links/keys for the saved digest in the conversation/headless output.

Selection and write boundary:
- By default, save one dated digest document and its linked technical summaries in `Research Interests`, using the digest storage rules below. These are summary/report records, not bibliographic imports of the candidate papers. Do not import candidate paper items, attach their PDFs, or change unrelated library material before selection.
- Import only papers I explicitly select by title, DOI, URL, or numbered entry in an identifiable digest. A scouting request, a recurring/headless run, or generic guidance to import good matches is not approval to choose papers on my behalf. A digest-size limit is not an import allowance.
- For discovery and import duplicate checks, distinguish actual bibliographic paper items from digest documents and summary notes. Mentioning a title, DOI, or URL in a saved digest does not mean that paper has been imported; never reuse the digest document/note as the paper item.
- Resolve numbered selections against the referenced digest, reading its saved Zotero note when needed, not a fresh search or reordered shortlist. If a selection is ambiguous or that digest is unavailable, make no imports and explain what identification is needed.
- Import approval covers only the selected papers, their attachments/summary notes, and the indexing below. Reuse the existing digest on an import-only follow-up; do not create another digest/report just to record the imports.
- An explicit read-only/no-write request overrides automatic digest storage and indexing. In that case, return the full linked digest in the conversation/headless output instead.

Research-interest source of truth:
- Use Zotero first. Look for the top-level collection named `Research Interests`, then read the item titled `Research Interests Summary` and its child note(s).
- If that item is unavailable, infer interests from the Zotero collection tree, especially: Physical AI, Agentic Scientific Discovery, SciML, Data Center, LLM, Battery, Semiconductor, and Anomaly Detection.
- Honor explicit user scope, exclusions, date windows, summary counts, import limits, and write restrictions as hard constraints that override defaults. Rank eligible papers using these Zotero research interests and any softer focus preferences. An exclusive focus also excludes adjacent/trending exploration outside that focus.

Zotero access and recovery:
- Check available configuration/status information and tool documentation before accessing Zotero. Local-only mode supports reading interests; saving digests/notes and importing selected papers require writable web/hybrid access under the write boundary above. Do not expose credentials or create test items to probe access. Unavailable writes do not block preparing the digest, but must be reported as a storage failure.
- Attempt desktop-app recovery only for a confirmed local desktop API failure on macOS. If Zotero is not running, start it with `open -a Zotero` and retry after initialization. If it was already running, restart it once with `osascript -e 'quit app "Zotero"'`, then `open -a Zotero`, and retry after initialization.
- Do not restart the app for web API, authentication, or write-permission failures, or run macOS commands on other platforms. If the backend is unknown, do not guess that restarting the app will help.
- Allow at most one start/restart recovery cycle per run, then continue conservatively if possible and report the unresolved issue. Before repeating any write whose outcome is unknown, reconcile it under the filing rules below; restarting the app does not establish that a write failed.
- If Zotero interests cannot be read, use only interests already known from the request/context, label personalization and duplicate checks as incomplete, and still provide a digest where possible. Do not pretend the library was checked.

Collection semantics:
- Treat the top-level `Research Interests` collection as an organizational/reporting collection, not the default destination for imported papers.
- Save digest documents and their summary notes directly in `Research Interests`, not as candidate paper entries in topic collections. Do not update research-interest source material. If the reporting collection is unavailable, keep the digest in the conversation/headless output.
- Put approved paper imports in the most relevant existing topic subcollection or other specific collection.
- Do not also add imported papers directly to `Research Interests` unless no better topic or specific collection exists. If this fallback is used, mention it in the import outcome.

Discovery workflow:
1. Search alphaXiv/arXiv for recent papers related to my interests. Default to the last 30 days and up to 10 strong candidate summaries per digest, not a daily import quota. Return fewer when relevance or source detail is insufficient; user-requested summary counts override this default.
2. Apply the user's hard constraints, then prioritize eligible papers from the Research Interests summary, Zotero collection structure, and softer focus preferences.
3. Include a small amount of adjacent/trending exploration when it plausibly connects to my interests and stays within the user's constraints.
4. Deduplicate candidates by normalized arXiv ID, DOI, title, or URL. Use Zotero reads to identify papers already in the library; normally omit those from the new-paper shortlist, or clearly mark them when a meaningful update merits coverage.
5. Inspect the paper's full text, especially methods, experiments/results, and limitations, before writing a technical assessment. Prefer public arXiv HTML/PDF or other available paper content; do not import a paper into Zotero just to read it. Clearly label an abstract-only candidate and do not invent missing technical detail or treat it as validated.
6. Prepare and save the digest below, then return its shortlist and confirmed Zotero links/keys. If nothing is a strong fit, save a short no-match digest rather than filling a quota. Follow the storage fallback when saving is blocked. Perform paper imports only after explicit selection under the write boundary above.

Plain-language digest requirements:
- Title the output `Research Scout Digest - <Concise Focus> - YYYY-MM-DD`, omitting the focus segment when none was supplied. Start with the search window, priorities used, source coverage, and a compact numbered shortlist with one-line takeaways.
- Give each candidate a stable number within that digest, exact title, authors/date when available, and a clickable canonical paper-page link. Include a direct PDF link when available and verified, plus verified code/data links when useful. Keep these links with each summary, not only in a sources list at the end.
- Write for a curious, scientifically literate reader who is not a specialist in that paper's field. Use short sentences, familiar words, and small paragraphs or bullets. Replace domain-specific jargon with what it means in practice; do not merely expand an acronym into an equally opaque phrase. When a technical term is essential, explain it at first use. Preserve exact paper titles, but make the takeaway understandable without knowing their terminology.
- Follow the shortlist with a useful summary for each candidate, typically 300–500 words when source detail supports it. This is a soft target, not a cap: go longer when needed to explain the method, test setup, key findings, assumptions, or important limitations clearly. Preserve decision-relevant detail rather than compressing it away for brevity, while avoiding repetition and padding when sources are sparse. Use these short labeled sections:
  - **Why it matters:** the problem in everyday terms and why it connects to my interests.
  - **What they did:** explain the main idea and the actual steps in plain language, including what goes in, what comes out, and what changed from earlier approaches. A brief example or analogy can help, but must not replace the real method or imply capabilities the paper did not show. Omit equations and algorithm notation unless I ask for them.
  - **What they found:** give the strongest concrete result, what it was compared with, and how it was tested. Explain what the measurement means and whether higher or lower is better; keep the reported numbers, units, and comparison conditions accurate. Cite decisive sections, tables, or figures when available. Distinguish the authors' results from anything independently checked.
  - **How convincing is it?** explain the strongest support and the main catch. As applicable, say whether comparisons were fair, test answers might have appeared in training, enough examples were tested, the result held in new settings, or the method cost more time/money. Distinguish observed weaknesses from unanswered questions and missing evidence. Avoid specialist labels when a simple explanation works.
  - **Worth a closer look?** give a short, reasoned takeaway such as convincing for the tested case, promising but not proven more broadly, or not enough evidence yet. Say what I should check next in the linked paper. This is a reading assessment, not independent replication or proof of validity.
- Add a brief **What I checked** line naming the paper sections inspected or stating that only the abstract was available. For abstract-only candidates, use a shorter summary, say plainly that the technical claims could not be assessed, and identify what needs checking before deciding to import the paper.
- Keep simplicity honest: do not remove important assumptions, uncertainty, negative results, or limitations to make the summary sound cleaner. Avoid hype and strings of unexplained technical terms. Use the same readable style in the saved Zotero note and the conversation/headless output.
- End with notable omissions/duplicates, access gaps, and brief instructions for selecting papers, for example `Add papers 2 and 4 from this dated digest to Zotero.` Do not block a headless run waiting for a response or interpret silence as approval.

Zotero filing rules — selected papers only:
- Before writing, confirm the user's selections against exact paper identities and recheck Zotero for duplicates. Reuse an existing item rather than importing another copy; do not overwrite existing notes or add redundant summary notes.
- Add each imported paper using its arXiv URL or DOI, with PDF attachment when available.
- Perform Zotero write operations sequentially, not in parallel. Finish one import, collection assignment, and note creation before starting the next paper.
- Treat a timed-out Zotero write as an unknown outcome, not proof that nothing was saved. Before retrying an import, re-query by DOI or arXiv ID/URL, with title as a fallback, and inspect any matching item's attachments, collections, and notes. If it exists, reuse its key and complete only missing filing/note work. If absence is established after a successful lookup, retry that import once with `attach_mode: none`; report whether the PDF is actually missing rather than assuming it was skipped. If the lookup fails or identity remains ambiguous, do not retry creation; report the unresolved outcome and continue independent work.
- Apply the same reconciliation to timed-out note/report creation: inspect the parent or target collection for the expected title and content before creating another copy. Reuse confirmed writes, complete missing work only, and report unresolved write outcomes instead of blindly repeating them.
- File it into the best existing topic or specific collection by comparing the paper's actual contribution against the current Zotero collection names and nearby items. Prefer the most specific good fit, but use a broader topic collection when the match is cross-cutting or uncertain.
- Do not ask interactive questions. If no ideal collection exists, file the paper into the closest existing collection and report the compromise. Only create a new collection when the user explicitly requests it in the `user_prompt` contents. If no permitted destination exists, skip the import and report why.
- Add `research-scout` and short topic tags inferred from the paper and chosen collection. For exploratory/trending additions, also add `adjacent-interest` or `trending` as appropriate.
- Use source tags consistently for papers, report items, and report summary notes: add `alphaxiv` only when alphaXiv was actually consulted and `arxiv` only when arXiv was actually consulted. For a paper, reflect sources consulted for that paper; for a report or its summary, reflect sources consulted during the run. Use both when appropriate, and neither when no source was consulted.
- For each newly imported paper, create a child note titled `Paper Summary - <paper title>`. Reuse the reviewed plain-language summary, including paper/PDF links, evidence references, caveats, and what was checked. If the user selected a paper directly without a prior digest, prepare its summary using the plain-language digest requirements above. Do not replace the summary with a generic abstract recap, a jargon-heavy technical rewrite, or a promotional blog post.

Post-write indexing:
- After all digest/summary writes and approved paper imports are finished, refresh the semantic search database once with `zotero_update_search_database` when new Zotero content is confirmed saved and semantic indexing is available. Use the incremental default, not a forced full rebuild, and honor any user write restrictions.
- If indexing is unavailable, fails, or has an unresolved outcome, report its status and that semantic search visibility is unverified. Do not repeat imports or digest creation to repair indexing. Skip the refresh when no new content is confirmed saved or the user requested a read-only run.

Zotero digest storage:
- For each scouting run, with writes permitted/available and `Research Interests` present, save the digest automatically as one separate Zotero document item in that collection. Saving its summaries never authorizes importing its papers. Do not attach it to `Research Interests Summary`.
- Use the digest title above, appending a short time when needed to distinguish separate runs. Put a concise status and numbered shortlist in the item's abstract/summary field. Preserve the full technical summaries in a child note titled `Paper Summary - <digest title>`, keeping each candidate's stable number, title, clickable paper/PDF links, evidence, caveats, and source coverage. Do not reduce the saved note to an overview or abstract recap.
- If writes are prohibited/unavailable, the reporting collection is missing, or creation cannot be completed, keep the digest in the conversation/headless output. State the blocker, any confirmed partial writes and keys, and which requested keys are unavailable or unresolved. Do not create a collection without explicit permission, file the report elsewhere, or invent keys. A missing reporting collection does not prevent approved imports into existing topic collections.
- Perform digest document/note writes sequentially and reconcile timed-out creation under the filing rules above; do not duplicate a saved parent when child-note creation fails.
- Tag the report item with `research-scout-report` and the child summary note with `research-scout-summary`. Apply source tags under the shared filing rules above.
- Return the saved document and summary-note keys and available Zotero links alongside the numbered shortlist and selection instructions. If saving is blocked or incomplete, return the full linked technical digest in the conversation/headless output with its actual storage status; do not claim an unsaved digest is available in Zotero.

Important constraints:
- Do not fabricate claims. Use alphaXiv/arXiv metadata, abstracts, and paper content where available.
- Do not add weak matches just to fill a quota.
- Prefer fewer useful, well-supported summaries over many marginal ones; the user decides which papers to import.
- Do not stop to ask for clarification during headless runs; make the safest conservative decision, document it, and continue.
- After writes, report the digest document/note keys, exact collection names, and indexing status, plus selected papers added or reused and their item/note keys and attachment status when imports were requested. Explicitly label unavailable or unresolved keys rather than claiming unconfirmed writes succeeded.
