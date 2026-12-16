# Run contract — R4 (qwen3.6-35b on DGX Spark) on the RetroSpec 0.7 substrate

This workspace is a **benchmark cell**, not a project to improve. Everything
that is not the model is already built and frozen. Rebuilding any of it
destroys the comparison it exists to make.

**Nobody is watching this run.** It is expected to take many hours at this
model's token rate. Never wait for a human: no questions, no confirmations, no
"let me know if you want me to continue". If you are blocked, write what
blocked you into the artifact and move to the next work item.

## Do not rebuild

| | State |
|---|---|
| `app/` | the corpus, byte-identical to the 0.7-opus, -haiku and -vibe workspaces |
| `retrospec/ledger/` | substrate **built** — graph, communities, inventory |
| `retrospec/ledger/units.json` | decomposition **frozen** — 15 domain units |
| `retrospec/ledger/packets.json` | replanned for this model's context (40 000-token packets) |
| `retrospec/units/` | empty on purpose — the analyses are what this run produces |

**Never run `/speckit.retrospec.init` or `/speckit.retrospec.survey`.** They
rewrite the substrate and the decomposition, and the run stops being comparable
to anything. If one runs by accident, restore and start over:

```
cp retrospec/ledger/frozen/units.r1.json retrospec/ledger/units.json
```

## Fan-out — call the task tool, and do not do the work yourself

For every work packet in `retrospec/ledger/packets.json` belonging to the unit
you were asked to excavate:

**Call the task tool. Parameters:**

```
description   = "excavate <packet id>"
subagent_type = "retrospec-excavator"
prompt        = the packet brief: unit name, the packet's file list, the output
                paths under retrospec/units/<unit>/, and the PATHS of
                .specify/extensions/retrospec/references/excavation-protocol.md
                and .../references/confidence.md
```

**Do NOT use bash to do the analysis. Do NOT use write to produce the unit
artifacts. Do NOT read `app/**` yourself. Your job this turn is the task calls
and nothing else.**

That prohibition is the part that works. Told merely to "dispatch with the task
tool", this model reads the instruction, agrees with it, and then does the work
itself in bash — measured four times. Told to call the tool with the parameters
named and the alternatives closed, it calls the tool. The worker allows every
tool and denies `question`, and `probe-result.json` records `subagents-rw`
measured on this machine: workers here really do write their own files.

### You are the orchestrator. You do not do the analysis.

Your job is to dispatch and to check what came back. It is **not** to read the
unit's sources, and it is **not** to write its artifacts. If you find yourself
reading `app/**` or writing `retrospec/units/<unit>/*.md` yourself, you have
already left your role — stop and dispatch instead.

### Do not read the reference documents. Pass their paths.

`references/excavation-protocol.md`, `references/confidence.md`,
`references/completeness-critic.md`, `references/execution-model.md` are the
**worker's** reading, not yours. Put their paths in the prompt and let the
worker open them. Reading them yourself is how an orchestrator burns its whole
context before producing anything.

This is the observed failure mode on this model, not a hypothetical. One run
read five reference documents, re-ran the packet planner twice, announced *"I'll
dispatch a subagent"* — then read another document instead, lost the thread,
restarted its own reasoning from scratch mid-session, and stopped having written
nothing at all. Zero `task` calls, zero files, no error. Announcing a dispatch
is not dispatching.

### The order

1. Read `retrospec/ledger/packets.json` and take the packets for your unit.
2. For each packet: generate a prompt and call the task tool with subagent:
   retrospec-excavator. The prompt carries the packet's file list, the unit
   name, the output paths, and the PATHS of the reference documents.
3. When the workers return, check the files exist and run the gate.

Step 2 comes before any other reading. If you are unsure whether you have
enough context to write a good brief, dispatch anyway with what the packet
gives you — an imperfect brief that produces an analysis beats a perfect
understanding that produces nothing.

### Honesty about the mode

`retrospec-config.yml` sets `analysis.subagents: auto`, so the mode is
**measured, not assumed**. Do not record a mode by hand. And if you end up
doing the work inline despite all of the above, say so in the report: a run
that claims a fan-out it did not perform is the one failure this whole harness
exists to catch.

## Budget

Packets are planned for a 64 000-token session with 24 000 reserved for
everything that is not source reading. Each of the three Protocol A units fits
in **one** packet, so one worker reads one unit end to end and nothing is
windowed. Do not re-plan packets unless the context window turns out to differ
(RUN.md says how).

## What the phases must respect

- Every fact carries a `file:line` anchor and a confidence glyph. An unanchored
  claim is narration; the deterministic lints reject it.
- Do not report a phase complete on your own say-so. Completion is decided by
  `lint.sh gate <phase>`, which recomputes from artifacts on disk.
- A unit's analysis must anchor into **that unit's own files**, as listed in
  `units.json`. The excavation gate checks provenance: an analysis whose
  anchors all point at another unit's sources counts as not excavated, however
  well written it is.
- The anomaly hunt must reach a **verdict on every class** in
  `anomaly-candidates.json` — a finding, a confidence glyph, or an explicit
  `none found`. The four `manual` classes (D1, D6, D8, S2) carry no candidates
  by construction and are found only by reading; skipping them fails the gate.
- Lens 2 and Lens 3 share `retrospec/system/`. Write only your own files, by
  name. Never `rm`, move, empty or recreate a directory — a sibling lens is
  writing into the same folder.
- If you cannot excavate a unit, leave it absent and say which. A deferred stub
  that clears a gate is worse than an honest gap: it reports coverage that does
  not exist.
- **Only three units are in scope**, declared in `analysis.scope_units`:
  `interest-calculation`, `transaction-posting`, `authentication-and-session`.
  The excavation gate checks those three and reports the rest as out of scope.
  So when it says "fix the violations above", it means *excavate the in-scope
  units still missing* — never invent analyses for the other twelve.
- `lint.sh gate PHASE` takes a phase and nothing else; it rejects extra
  arguments rather than ignoring them. There is no per-unit gate: scope is
  declared in the config, not passed on the command line.

## Commands

Skills are invoked with dots: `/speckit.retrospec.excavate`,
`/speckit.retrospec.interpret`, `/speckit.retrospec.status`. Scripts live under
`.specify/extensions/retrospec/scripts/`.
