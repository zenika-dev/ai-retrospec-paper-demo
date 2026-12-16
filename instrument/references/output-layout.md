# Output layout and state

Everything RetroSpec writes lives in exactly two places (both git-versioned):
the workspace (default `retrospec/`) and the Spec Kit specs dir (`specs/`).
RetroSpec never modifies the analyzed source.

```
retrospec/
├── state.json                  # phase checkpoints (see below)
├── ledger/
│   ├── inventory.json          # script-computed; the only legal source of counts
│   ├── graph.json              # the substrate knowledge graph (node-link)
│   ├── communities.json        # Leiden communities + god nodes (decomposition seed)
│   ├── specs-graph.json        # SEPARATE graph over the PRODUCED artifacts
│   ├── specs-communities.json  # ... and its communities (specify phase)
│   ├── substrate/              # substrate pipeline internals (disposable, rebuildable)
│   │   ├── files.json          # Étape 0 classification and routing
│   │   ├── pass1-code.json     # deterministic extraction (EXTRACTED)
│   │   ├── parser-coverage.{json,md}  # per-language tiers, degraded languages
│   │   ├── pass-{docs,visual}.json    # merged semantic passes (INFERRED)
│   │   ├── parse-cache.json    # SHA256 content cache
│   │   ├── substrate-report.json      # rolling per-stage summary
│   │   └── packets/<kind>/<id>/{brief.md,schema.json,out.json}
│   ├── systems.json            # detected systems + dependencies
│   ├── units.json              # machine-readable units (coverage lint input)
│   ├── packets.json            # script-computed session-budget packet plan
│   ├── anomaly-candidates.json # script-computed anomaly-scan candidates (interpret Lens 1 triages)
│   ├── judge-plan.json         # script-computed unit-grouped anomaly-judging plan (interpret Lens 1 fan-out)
│   ├── probe-result.json       # script-computed subagent capability probe (spawn / write-back / mode)
│   ├── skeletons/              # optional per-file digests (analysis.skeleton_command)
│   ├── canonical.md            # canonical entity dictionary (verbatim names)
│   └── answers.md              # integrated expert answers (provenance-labeled)
├── survey.md                   # surface map
├── decomposition.md            # units, capabilities, decision record
├── units/<unit>/
│   ├── analysis.md             # algorithms, control flow (anchored)
│   ├── data-dictionary.md      # exact declarations, verbatim names
│   ├── flows.md                # end-to-end flows incl. critical paths
│   ├── entities.md             # per-unit fragment, merged into ledger/canonical.md
│   ├── questions.md            # per-unit GAP fragment, merged into questions.md
│   └── fragments/              # per-packet map outputs (multi-packet units)
├── system/
│   ├── architecture.md         # overview + tech debt table
│   ├── c4-context.md  c4-containers.md  c4-components.md
│   ├── erd.md                  # complete ERD (Mermaid)
│   ├── bounded-contexts.md     # DDD contexts mapped to units
│   ├── rules.md                # cross-cutting business rules (BR-NNN)
│   ├── state-machines.md       # Mermaid stateDiagram per stateful entity
│   └── permissions.md          # role x action matrix, persisted vs runtime
├── adrs/NNNN-<slug>.md         # retroactive ADRs; as-is + debt flagged
├── anomalies.md                # checklist-driven findings (see anomaly-checklist.md)
├── claims/
│   ├── claims.json  disputed.md  verification-report.md
├── questions.md                # open questions lifecycle
├── traceability.yaml           # rule -> requirement -> disposition
├── summary.md                  # executive summary (site phase; the one interpreted site input)
└── index.html                  # self-contained static report (site phase, script-assembled)

specs/NNN-<unit>/               # Spec Kit-native, one per unit
├── spec.md                     # follows .specify/templates/spec-template.md
├── data-model.md
├── research.md                 # pointers into retrospec/ with anchors
└── contracts/                  # interface contracts (OpenAPI, screens, files)
```

## state.json

```json
{
  "version": 1,
  "source_path": ".",
  "substrate": {
    "coverage": "partial",
    "degraded_languages": ["assembler", "ims-dbd"],
    "nodes": 8059, "edges": 8406, "communities": 56, "modularity": 0.51,
    "semantic": "both", "semantic_execution": "subagents-rw"
  },
  "sections": {
    "architecture": true, "c4": false, "erd": true,
    "state_machines": true, "bounded_contexts": true,
    "verify": true, "site": true,
    "sections_source": "user", "decided_at": "<utc>"
  },
  "phases": {
    "init":      {"status": "completed", "checkpoint": "<git sha>"},
    "survey":    {"status": "completed", "checkpoint": "<git sha>"},
    "excavate":  {"status": "in_progress", "execution_mode": "subagents-ro", "execution_mode_reason": "host can spawn; workers read-only -> orchestrator writes", "units_done": ["billing"], "units_remaining": ["auth", "reports"]},
    "interpret": {"status": "pending"},
    "specify":   {"status": "pending"},
    "verify":    {"status": "pending"},
    "site":      {"status": "pending"}
  }
}
```

**`phases.*` is written by the checkpoint script, never by the agent.** This
is not a style rule. `status`, `checkpoint` and every `claims_*` counter are
DERIVED values, and a derived value an agent types is narration: an observed
run wrote `"checkpoint": "verify-completed-all-steps-20260725"` and
`claims_confirmed: 110` over a ledger holding zero verdicts, then published a
site announcing "Trust Level: HIGH" - not by defeating the gates, simply by
never running them and writing `completed` itself.

So the agent's only move on state.json is to run:

```
scripts/bash/checkpoint.sh <phase> "<summary>"     # or powershell/checkpoint.ps1
```

which (1) recomputes every counter from `claims/claims.json` and demotes any
phase whose `completed` rests on a checkpoint that is not a real commit,
(2) runs `lint.py gate <phase>` - every deterministic lint that phase owes,
at the thresholds in `retrospec-config.yml` - plus the prefix rule, (3) on
FAIL records `in_progress` + the failing lints and exits 1, committing
nothing, (4) on PASS commits `retrospec/` + `specs/` as
`retrospec(<phase>): <summary>` and records `completed` with the real sha.

Exit 1 means the phase is NOT complete: fix the violations and run it again.
Do not proceed to the next phase, and do not edit state.json to say otherwise
- `lint.py state` recomputes all of it and `status` re-derives from disk.

The agent still writes the phase's own NON-derived fields (`execution_mode`,
`execution_mode_reason`, `units_done`/`units_remaining`, `artifacts`) and the
top-level `sections` block - recorded DECISIONS, not derived values;
checkpoint preserves them. The one measured fact among them,
`execution_mode`, is copied from `ledger/probe-result.json`, which a script
wrote (see `execution-model.md`, "Capability probe").

The `substrate` block is a mix of MEASURED values (copied from
`ledger/substrate/substrate-report.json`, which the pipeline wrote) and the
recorded decision `semantic`. Like `execution_mode`, none of it is the agent's
own assessment - `lint.py substrate` recomputes the facts from the artifacts on
disk and the `init` gate runs it.

`sections` also carries the answers for the two Tier 3 phases (`verify`,
`site`), but the SCRIPTS resolve those from the config
(`verification.mode: off`, `output.site: false`), because that is what
`lint.py phase_disabled` reads to exempt a disabled phase from the prefix
rule. Both writes are required - see `optional-sections.md`.

## Checkpoints

Run the checkpoint script after each phase (and, inside excavate, after each
unit). A corrupted artifact is recovered with `git checkout`, never
regenerated from memory. `output.git_checkpoints: false` skips the commit but
NOT the gate: the phase status still comes from the script.
