---
description: "Cross-cutting interpretation: anomaly hunt (checklist-driven), business rules, state machines, permissions, C4/DDD architecture, retroactive ADRs."
---

# /speckit.retrospec.interpret

Interpretation: turn excavated facts into system-level knowledge. Three
independent lenses that read the same inputs and write DISJOINT FILES, so they
parallelize safely - each lens is one work-item under the shared execution
model.

**Disjoint files, SHARED directories.** Lens 2 and Lens 3 both write into
`retrospec/system/`; Lens 3 also owns `retrospec/adrs/`. Each lens owns the
FILES listed in its section below and nothing else in those directories. So,
in a worker brief and in your own edits:

- Write only your lens's own files, by name. Never `rm`, move, empty or
  recreate a directory, and never "clean up stale outputs" before writing -
  under write-capable subagents a sibling lens is mid-flight in the same
  folder, and its work disappears. Observed: a Lens 2 worker cleared
  `retrospec/system/` and took Lens 3's artifacts with it.
- A file you did not produce and were not asked to produce is not yours to
  delete, however stale it looks.

## User Input

$ARGUMENTS

Optional: restrict to one lens (`anomalies`, `knowledge`, `architecture`).

## Prerequisites

`excavate: completed`. Inputs: `retrospec/units/**`, `retrospec/ledger/*`,
`retrospec/ledger/graph.json` when present.

## Optional artifacts

Five of this phase's artifacts are switchable (`sections.*` in the config,
answered once at the start of `run`; contract:
`references/optional-sections.md`). Read them BEFORE dispatching:

| Key | Skip when false |
|---|---|
| `sections.architecture` | `system/architecture.md` **and** `adrs/**` |
| `sections.c4` | `system/c4-context.md`, `c4-containers.md`, `c4-components.md` |
| `sections.erd` | `system/erd.md` |
| `sections.state_machines` | `system/state-machines.md` |
| `sections.bounded_contexts` | `system/bounded-contexts.md` |

Everything else here is mandatory and has no toggle: `anomalies.md`,
`rules.md` and `permissions.md` are the universe the traceability gate
measures and a large part of what verification judges - `permissions.md` in
particular stays required even with `c4` off, because anomaly class S2 needs
the enforcement points.

A disabled artifact is simply not produced: do not mention it in the lens
brief, do not leave a placeholder file, and if a lens has NOTHING left enabled
(Lens 3 with `architecture`, `c4`, `erd` and `bounded_contexts` all off) do
not dispatch that lens at all. Name every skipped artifact in the report - an
absent artifact must read as a decision, never as an oversight. The gates are
unaffected: `anchors` and `mermaid` iterate over the files that exist.

## Lens 1 - Anomaly hunt -> `retrospec/anomalies.md`

**Candidate pre-seeding first (recall as a script, not a memory feat).** Run
the deterministic scanner before judging - it turns "find anomalies" into
"judge these candidates", the single biggest recall lever for smaller models:
- bash: `.specify/extensions/retrospec/scripts/bash/anomaly-scan.sh scan`
- powershell: `.specify/extensions/retrospec/scripts/powershell/anomaly-scan.ps1 scan`

It writes `retrospec/ledger/anomaly-candidates.json`: per class (IDs mirror
`anomaly-checklist.md`), the full candidate list (`file:line` + snippet +
strength + unit) with by-strength / by-unit distributions, and each class
tagged `scanned` / `graph` (a query to run) / `manual` (no reliable pattern).
Skip only if the script/catalog is absent (record it).

**Then group the judging by unit (token discipline).** Run the deterministic
grouping planner:
- bash: `.specify/extensions/retrospec/scripts/bash/packets.sh judge`
- powershell: `.specify/extensions/retrospec/scripts/powershell/packets.ps1 judge`

It writes `retrospec/ledger/judge-plan.json`: for each unit, its scanned
anomaly classes bin-packed into **judge-packets** whose union of candidate
files fits the session budget, never merging two units. This is the fan-out
unit for the anomaly hunt below - one worker per judge-packet, not one per
(unit x class). The candidates are already enumerated, so a worker's job is
bounded and its context stays single-unit narrow; grouping just pays the
per-session overhead once per unit instead of ~once per class.

Then apply `.specify/extensions/retrospec/references/anomaly-checklist.md`
literally - all classes, per unit, instantiated for the stack profile in
`retrospec/survey.md#stack-profile`:
- **`scanned` classes**: judge EVERY candidate for the unit - confirm it
  (glyph + anchor) or dismiss it (one-line reason). Triage depth is decided
  from the real volume in the distributions (no fixed cap); if you defer a
  low-strength tail, SAY how many and why - never drop silently.
- **`graph` classes**: run the recorded `graph_query` via
  the substrate lenses (`parse.sh lens find|neighbors|impact`) and judge the
  hits.
- **`manual` classes** (and any `not_scanned`): hunt them actively the hard
  way - the scanner is a recall FLOOR, not a ceiling.
- Also fold in the `▲ anomaly-candidate:` markers left by excavation.

Include the per-class coverage table, distinguishing candidates-judged
(scanned) from manually-found. **Every class in `anomaly-candidates.json` gets
a row, and every row carries a VERDICT**: a finding id, a confidence glyph, or
an explicit `none found`. `lint.py interpretation` gates exactly this, so a
class you leave out fails the phase.

A verdict is not a mention. Naming a class in a "deferred" sentence at the end
of the report reads as coverage and is not - observed: a run judged five of
twelve classes, wrote *"D6 loop-tail issues identified but not in scanned
classes"*, and passed every lint. If you genuinely cannot judge a class, its
row says so in the row, and the report says how many were left and why.

The `manual` classes are the ones this protects. They carry no candidates by
construction - "the flush never runs", "this action has no check" are defined
by ABSENCE and no grep finds them - so they are both the easiest to skip and
the likeliest to hold the defect that matters. A `none found` on a manual class
is a claim you made by reading, and verification will test it as one.

Anomalies are findings about the AS-IS code: they feed the rewrite (bug-for-bug
parity decisions) and the security assessment.

## Lens 2 - Business knowledge -> `retrospec/system/`

Following `references/confidence.md`:

- **`rules.md`**: cross-cutting business rules `BR-NNN` (statement,
  implementing anchors, units affected). Source: unit analyses + the
  capability layer of `decomposition.md`. Rules must be behavioral and
  testable ("interest = balance x rate / 1200, computed monthly per
  account"), not descriptive prose.
- **`state-machines.md`** (switchable, `sections.state_machines`): one Mermaid
  stateDiagram per entity whose state is persisted and mutated (account, card,
  user...). Transitions carry the triggering program + anchor. Unobserved
  transitions are `○`, not omitted.
- **`permissions.md`**: role x action matrix from the PERSISTED role field
  (cite it) and every enforcement point; flag divergences between persisted
  and runtime role data, and actions lacking any check (feeds S2).

## Lens 3 - Architecture -> `retrospec/system/` + `retrospec/adrs/`

Every item in this lens is switchable (see "Optional artifacts" above);
produce only the enabled ones.

- **`architecture.md`**: overview, module map, technology debt table (each
  debt item anchored - debt is a first-class output, not an afterthought).
- **`c4-context.md` / `c4-containers.md` / `c4-components.md`**: Mermaid C4.
  Actors come from evidence (roles in permissions, job schedulers, external
  systems in interfaces) - never invent personas. The diagram-type keyword is
  **case-sensitive** (`C4Context`/`C4Container`/`C4Component`, not `c4context`)
  and the body is mermaid's call-style DSL, NOT Structurizr. Copy these exact
  skeletons and fill them in - do not invent syntax:

  ```mermaid
  C4Context
      title <system> - System Context
      Person(op, "Operator", "role from permissions")
      System_Ext(ext, "External System", "from interfaces")
      System(sys, "<system>", "one line")
      Rel(op, sys, "uses", "channel")
      Rel(sys, ext, "calls", "protocol")
  ```

  ```mermaid
  C4Container
      title <system> - Containers
      Container(app, "App", "tech", "one line")
      ContainerDb(db, "Store", "tech", "one line")
      Rel(app, db, "reads/writes", "protocol")
  ```

  ```mermaid
  C4Component
      title <system> - Components
      Container_Boundary(app, "App") {
          Component(c1, "C1", "tech", "one line")
          Component(c2, "C2", "tech", "one line")
      }
      Rel(c1, c2, "calls", "protocol")
  ```

  After writing the three files, `lint.sh mermaid retrospec/system` must PASS
  before you continue (it flags wrong-case keywords and Structurizr syntax).
- **`erd.md`**: complete ERD (Mermaid) from the data dictionaries;
  cardinalities need an anchor (the code that enforces or assumes them) or
  a `◐`.
- **`bounded-contexts.md`**: DDD reading - map units to bounded contexts,
  identify the shared kernel and the context relationships (conformist,
  ACL, ...), naming the ubiquitous language actually found in the code.
- **`adrs/NNNN-<slug>.md`**: retroactive ADRs for the significant decisions
  visible in the code (storage choices, auth model, integration styles...).
  Status `retro-documented`; each ADR states consequences AS OBSERVED,
  including negative ones, and links to debt/anomalies when the decision is
  the cause. An ADR that only praises the status quo is a smell.

## Execution model

**The action, before the contract: CALL YOUR SUBAGENT TOOL once per lens.**
State the call's parameters explicitly - the worker name, and a prompt carrying
that lens's brief plus the PATHS below.

**Do NOT use your shell to write the artifacts. Do NOT write `retrospec/system/**`,
`retrospec/adrs/**` or `anomalies.md` yourself. Do NOT read the unit analyses
yourself.** The lens calls are your only action until the workers return.

The prohibition is load-bearing. Told merely to "dispatch", a 35B model read
the instruction, agreed with it, and did the work in its own shell instead -
four sessions running, zero subagent calls. Told to call the tool with its
parameters named and the alternatives explicitly closed, it called it. Leaving
a simpler path open is the same as not asking.

Follow `.specify/extensions/retrospec/references/execution-model.md` (config
`analysis.subagents` `auto`(default)/`rw`/`ro`/`off`, the MEASURED capability
probe, `execution_mode` recorded in `state.json`, sequential guardrail,
resume). **Unit of work here = the lens.** The three lenses run as three
parallel workers (disjoint files, no ordering constraint); each worker gets
only its lens brief above + the PATHS of `references/confidence.md`,
`references/anomaly-checklist.md` (Lens 1) and the inputs. Doing the
Mermaid-heavy architecture work (Lens 3) IN A WORKER's context is exactly
what keeps the orchestrator small - do NOT produce it inline when a spawn
primitive exists.

- **subagents-ro:** each lens worker RETURNS its artifact content;
  the orchestrator writes it verbatim to `retrospec/system/**`,
  `retrospec/adrs/**` or `retrospec/anomalies.md` and flush-and-forgets.
  **subagents-rw:** the worker writes those files itself, returns one line.
- Sequential fallback: checkpoint after EACH lens
  (`retrospec(interpret): <lens>`), not only at phase end.

**Finer fan-out inside the heavy lenses, grouped by unit (recall + token
discipline).** A lens is the coarse work item, but the anomaly hunt (Lens 1)
and rule extraction (Lens 2) sub-fan-out further - the unit of that sub-fan-out
is the **judge-packet** from `judge-plan.json` (a single unit's scanned classes
grouped under the session budget), and **one worker per unit for rules**. A
worker still judges ONE unit's candidates in a narrow, single-unit context -
where a smaller model performs - but judges all that unit's classes in one
session, so the fan-out pays its per-session overhead once per unit instead of
once per (unit x class). Earlier finer-than-unit fan-out multiplied that
overhead across ~a dozen classes for no recall gain (the candidates are
pre-enumerated). Merge the returned findings into `anomalies.md` / `rules.md`.

**Ensemble (`analysis.ensemble`, default 1).** For the highest-variance
findings - security classes (S*) and any `critical_path` unit - run
`analysis.ensemble` independent workers on that unit's security/critical
slice and **union + dedup** their findings (same anchor + class = one). Small
models have high variance; ensembling raises recall on the findings that
matter. `ensemble: 1` disables it; it multiplies token cost, so keep it
targeted (the judge-packet grouping is what frees the budget for it).

Resume: a lens is done when its ENABLED artifacts exist and are non-empty
(Lens 2/3: their `system/` + `adrs/` files, minus whatever `sections.*`
switched off; Lens 1: `anomalies.md`); re-running skips a done lens - never
regenerate an artifact already on disk. Re-enabling a section later is a
re-run of THIS phase only: excavation is untouched by the toggles.

## Steps

1. Read the `sections.*` toggles (above) and run the anomaly-scan candidate
   pre-seeding, then the `packets.sh judge` grouping (Lens 1).
2. Resolve and record the execution mode (from `ledger/probe-result.json` -
   the probe, not an introspection; see `references/execution-model.md`), then
   dispatch the three lenses per the execution model - skipping any lens
   already complete on disk and any artifact switched off - with the
   per-judge-packet (unit-grouped) fan-out for Lens 1 and per-unit for Lens 2.
3. **Completeness pass** on the enumerating lenses (anomalies, rules): run the
   critic loop in `.specify/extensions/retrospec/references/completeness-critic.md`
   until dry. Findings it surfaces are judged and merged like any other.
4. Verify every listed artifact exists and is non-empty; run the lint
   script `anchors` subcommand on `retrospec/system/`, `retrospec/adrs/`,
   `retrospec/anomalies.md`.
5. Run `scripts/bash/checkpoint.sh interpret "<lenses>"`: it runs the
   `anchors` and `mermaid` gates and records `interpret: completed` itself -
   never write that status by hand. A per-lens intermediate commit uses
   `--progress`. Exit 1 = the phase is not complete (a wrong-case or
   Structurizr-syntax C4 diagram renders blank; fix it and re-run).

## Report

Anomaly count by severity (and candidates judged vs manually found), BR
count, contexts identified, ADR count, ensemble/critic rounds run, lint
results, **every artifact skipped by a `sections.*` toggle**, next command:
`/speckit.retrospec.specify`.
