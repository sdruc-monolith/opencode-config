# Advisor source and patches

`source.json` pins the upstream repository and full commit ID. Its `patches`
array lists Git-compatible `.patch` files relative to this directory, in
application order.

## Current series

`session-model-inheritance.patch` makes both roles inherit their session's
provider, model, and variant independently. Each review or consultation resolves
the current selection; an in-flight review keeps one model for its whole tool
loop. `watchdogModel` overrides only the watchdog, and `consult.model` overrides
only consultation. Explicit models without `#variant` use the model default.
The legacy `model` and `variant` aliases remain watchdog-only.

All requests prefer OpenCode's `ctx.generate.text`, with a checked experimental
compatibility path, using its
provider routing and stored authentication. There is no localhost or DeepSeek
fallback. Advisor-level `provider` credentials are rejected; configure providers
in OpenCode. Missing selections and unavailable providers report unavailable
advice rather than choosing another model.

The standalone generation API is text-only, so the patch bridges the existing
bounded watchdog tools with validated JSON requests. It does not create review
sessions, alter the main session's model, or reuse its conversation as an agent
loop. `maxTokens` is a concision hint rather than a provider-enforced cap; use
OpenCode model/variant limits for hard output budgets. Cancellation is passed
to the host and stops the plugin's wait, but hosts that ignore it can continue
an already-running provider request.

The patch also isolates the upstream circuit-breaker test's instruction writer
so tests do not run CLI commands against live sessions.

`supervision-context.patch` extends that same reviewer with:

- Checked host transport in `src/host/`, versioned durable goal/control state,
  independent incremental input/work positions, and one builder in `src/context/`.
- Advisor-only `update_goal`, `read_message`, and narrow `read_plan`; primary
  `advisor_context`, read-only `advisor_status`, and shared `consult_advisor`.
  The primary agent cannot directly edit the advisor's interpreted goal.
- Source-validated code/constraint/progress findings, actual installed workflow
  contracts, current plan/task references, and retained pre-edit requirements.
- Serialized per-session reviews, stale-result rejection, immediate Stop pause,
  non-duplicating user continuation, bounded recovery, and durable wake limits.

The scope, pause, coverage, limitations, and disabled default are documented in
the [repository README](../../README.md#advisor-goal-plan-and-control) and the
patched package README. Upstream's older goal/window/provider examples there
are superseded by its local-patch sections. No new dependency, external service,
provider credentials, or assignment-aware child supervisor is added.

`activation-routing.patch` is the third source-only layer. It adds inactive
session defaults with read-only schema migration, a toggleable independently
configured native message router, native `/supervise` normal-prompt forwarding,
one-time primary context setup, declarative `advisor_context` reports, and
review-before-closure lifecycle. It gates before full context/model preparation,
not through edit/shell heuristics or a mandatory coding-agent start call.
Router-off inactive chat makes zero generation calls; router-on costs one
decision per inactive delivered user input. Both earlier patches and the pin
remain unchanged. Only the normal installer-generated tree is retained.
Automatic generation is fully background, outside the activation coordination
lock and primary context hook. Late selection retains early context, starts
coverage at the triggering user message, and requests missing setup at the next
normal context hook without waking/restarting execution. Deferred-generation
regressions cover non-blocking hooks/commands and late-result lifecycle gates.
Exact whole `/supervise status` and `/supervise stop` keywords provide native,
model-free status and immediate session opt-out. Status shares its report with
the tool; manual stop cancels only advisor work and survives reload/revert/move
until a newly issued task command is delivered. Older queued commands cannot
override a newer stop. Existing schema-two activation state migrates on read
without writing or losing its goal, pause, or coverage.
Control replies populate both synthetic `text` and `description`: the terminal
renders `description`, while `text` is model-facing. Regressions check visible
status, stop confirmation and unavailable-status errors, not just submission.
Command status is human-readable; the tool keeps full JSON. Read-only migration
adds persistent review/message and delivered-intervention/wake counters with an
explicit baseline. Counters follow successful coverage commits and deliveries,
not model attempts, optional audit writes or control notices. Regressions cover
partial/failing passes, deduplication, actual wake-ups and durable preservation.
The same layer removes plugin-imposed review, consultation, router and native-CLI
deadlines. Legacy timeout settings are ignored, while explicit cancellation,
stale-result guards and tool/input/context budgets remain. Regression coverage
advances virtual time past the old review limits, checks that no timeout signals
are allocated, and verifies cancellation even when generation ignores it.

`scope-and-simplicity.patch` makes the watchdog's scope-drift and minimal-design
guidance explicit without adding a model, tool loop, or activation path. It
requires source-backed scope findings and inspected, concrete simpler
alternatives that preserve user constraints and behavior. Native-generation
fixtures cover unrelated work, unapproved expansion, narrowed requirements,
and a non-waking complexity finding after an actual source read. Complexity
means convoluted or verbose code, with total implementation/caller LOC a useful
proxy. Reusable abstractions and generalisations are encouraged when they
reduce duplication and code overall; fixtures also cover behavior-preserving
shared validation with fewer total lines.

## Installation

Every `./install.sh` fetches that exact commit into staging, applies the series
once, runs `npm ci --ignore-scripts --no-audit --no-fund` and `npm run build`, then
publishes the result at the workspace root's `external/opencode-advisor`
(`../../external/opencode-advisor` from the source checkout). Config installation
happens only after this succeeds. Nothing follows the upstream branch
automatically. The source checkout must use the `repo-workspace` layout;
generated plugin code and dependencies are never put inside it.

## Add a patch

1. Edit source in `../../external/opencode-advisor`, or use a separate checkout of the
   pinned revision. Keep durable changes here as patches, not only in that
   ignored checkout.
2. In the generated checkout, capture `git diff --binary` into a descriptive file
   in this directory, for example `native-provider-config.patch`. In a separate,
   clean checkout with no existing patches, `git diff --binary HEAD` also works.
   If adding a new file, use `git add -N <file>` first so the diff includes it.
3. For a later patch, start with the existing series already applied. In the
   generated checkout, applied patches and build outputs are staged. Leave the new
   edits unstaged and capture `git diff --binary`, so the patch contains only the
   new changes, not the earlier series. Check every captured diff before saving it.
4. Add the filename to `source.json` in dependency order. Use paths within this
   directory; duplicates and missing files fail installation.
5. After saving and checking your patch, move the edited checkout to a separate
   working location before running `./install.sh` again. The installer refuses
   to discard local edits or unpublished commits. It never resets or cleans
   your checkout automatically.
6. Reconstruct and verify twice without changing live configuration:

   ```sh
   python3 -B scripts/prepare_advisor.py --root .
   npm --prefix ../../external/opencode-advisor run typecheck
   npm --prefix ../../external/opencode-advisor test
   ```

   Repeat these commands, then run
   `python3 -B -m unittest discover -s scripts -p 'test_*.py'`,
   `python3 -B scripts/check_skills.py`, and `git diff --check`.
   Run `./install.sh` only when runtime configuration installation is intended.

Do not capture generated `dist/` changes or dependency directories in source-only
patches. If a change needs dependency updates, include both `package.json` and
`package-lock.json` in the patch.

The local `.gitattributes` permits the required space on empty unified-diff
context lines. Check whitespace in the reconstructed source itself with
`git -C ../../external/opencode-advisor diff --cached --check -- src README.md`.

## Update upstream

Change `revision` to a reviewed full commit ID, rebase or regenerate the patch
series, then install and test. Failed downloads, patches, dependency installs,
or builds leave the previous plugin and installed config intact. Publication
keeps a recoverable previous directory until the new build is in place.

The workspace root's `external/opencode-advisor` is generated output, including its staged Git index
and `.opencode-advisor-install.json` ownership record. Ignored dependencies are
disposable. To preserve local source work, export patches or move the checkout
aside; do not edit the ownership record.
