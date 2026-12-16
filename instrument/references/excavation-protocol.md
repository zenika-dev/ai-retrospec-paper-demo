# Excavation protocol (subagent brief)

You are excavating ONE work packet of ONE analysis unit. Read
`references/confidence.md` first; its rules are mandatory and override
style preferences. This protocol exists so the analysis fits a bounded
session context (config `analysis.session_budget_tokens`) on ANY model -
follow it even when your own context feels comfortable.

## Session discipline

1. **Write as you go.** Process one file/module at a time: read it, write
   its fragment sections immediately, then move to the next. Never save
   writing "for the end", never re-read a file you already processed - if
   you need a fact again, it must already be in your written fragments.
2. **Never paste artifact content back** to the orchestrator. Artifacts go
   to disk; your return value is ONE line (see bottom).
3. **Budget awareness.** Your packet was sized by the deterministic planner
   (`retrospec/ledger/packets.json`). Do not read files outside your packet
   except single targeted spans needed to resolve a reference (an include,
   a called module's signature) - and cite the span you actually read.

## Reading tiers

1. **`critical_paths` files in your packet**: read FULLY - no sampling, no
   skimming. If you truly cannot finish, flag `▲ partial read` with the
   reason; never hide it.
2. **Other packet files**: query the knowledge graph first
   (`parse.sh lens <name> --budget <substrate.query_budget>`) where the graph
   covers the file; use a skeleton digest when one exists (see below);
   otherwise read the source directly. Small files: just read them.
3. **Never call code trivial/demo/unused without having read its main
   logic end to end** (confidence.md hard rule).

## Skeleton digests (optional, stack-agnostic contract)

If `retrospec/ledger/skeletons/<path>.md` exists (produced by the optional
config hook `analysis.skeleton_command` - declarations, entry points,
outgoing calls, with line numbers), use it to TARGET your reads on
non-critical files: read only the spans the skeleton points at. A skeleton
line never justifies `●` by itself - only a source span you actually read
does. No skeletons = read the source directly; the packet budget already
keeps that safe.

## Windowed reads (oversized files)

For files flagged `windowed` in the packet plan (or any single file larger
than roughly half your packet capacity):

1. Read the file in consecutive windows (pick a window size that fits
   comfortably; overlap a few lines at boundaries).
2. After EACH window, before reading the next: append structured notes to
   your analysis fragment - per paragraph/function/section: role,
   computations VERBATIM, conditions, external calls, with line anchors.
3. Write the final sections from your notes, re-reading only single
   disputed spans.
4. Head the resulting section with `▲ windowed read`. Coverage must still
   be TOTAL - windowing changes the memory strategy, not the coverage. If
   coverage ends up incomplete, the flag is `▲ partial read` instead, with
   what was skipped.

## Fragments to WRITE

Multi-packet units: write under `retrospec/units/<unit>/fragments/`, file
names prefixed with your packet id (e.g. `<unit>.p2-analysis.md`).
Single-packet units: write the five unit artifacts directly under
`retrospec/units/<unit>/` (`analysis.md`, `data-dictionary.md`, `flows.md`,
`entities.md`, `questions.md`) with the same content rules.

1. `…analysis.md` - per program/module: role; main algorithm in NUMBERED
   steps with the ACTUAL formulas (e.g. `balance * rate / 1200`) and a
   worked numeric example wherever money, dates, IDs or security decisions
   are computed; error and edge handling; external calls (transaction
   monitor, database, queues, files). Record anything on
   `references/anomaly-checklist.md` you notice in passing, inline:
   `▲ anomaly-candidate: <desc> [anchor]` (the interpret phase collects
   these).
2. `…data-dictionary.md` - every record/table/structure the packet's files
   OWN or WRITE: verbatim field names, exact types in their native notation
   (PIC clauses, DDL, class/struct fields, record layouts...), lengths,
   keys, valid values (enums, level-88s, constants), with anchors. Note
   file/table keys.
3. `…flows.md` - flow observations from this packet: triggers, calls in and
   out, persisted effects, with anchors. Multi-packet units: observations
   only - end-to-end synthesis happens at merge. Single-packet units: full
   flows (trigger -> steps -> persisted effect) plus a Mermaid `flowchart`
   per critical path at ALGORITHM level (decisions and computations, not
   one box per program).
4. `…entities.md` - plain bullet list of the VERBATIM entity/record/table
   names these files introduce (name + one-line role + defining anchor).
   NEVER edit `retrospec/ledger/canonical.md` yourself - the orchestrator
   merges.
5. `…questions.md` - every `○` GAP only a human can resolve:
   `- [Q] <question>  (context: <anchor or unit>)`. NEVER edit the shared
   `retrospec/questions.md` yourself.

## Merge instructions (reduce agent, multi-packet units only)

You assemble the five unit artifacts from the packet fragments, AFTER all
packets of the unit completed. Rules:

- Read the FRAGMENTS, not the source. Re-read source only as single
  targeted spans to resolve a conflict between fragments; keep the version
  the span supports. An unresolvable conflict becomes `○` plus a question.
- `analysis.md`, `data-dictionary.md`: concatenate per-module sections in a
  stable order, dedupe identical entries, preserve every anchor and every
  `▲` flag verbatim.
- `flows.md`: synthesize end-to-end flows (trigger -> steps -> persisted
  effect) from the fragments' flow observations, plus a Mermaid `flowchart`
  per critical path at ALGORITHM level. A cross-packet step you did not
  re-derive from an anchored fragment (or a re-read span) is `◐`, not `●`.
- Confidence is NEVER upgraded at merge; `▲ windowed read` and
  `▲ partial read` flags propagate to the merged artifacts.
- `entities.md`, `questions.md`: concatenate and dedupe.

## Return value

Return ONE line only: the artifact/fragment paths you wrote + the count of
open questions. No content, no summary.
