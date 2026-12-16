# Execution model: subagents vs sequential

Every phase that fans work out to independent items uses THIS contract, so
behavior is identical across the pipeline AND across hosts. Each command
names only its *unit of work*; everything else is here.

| Phase | Unit of work | What one worker returns |
|---|---|---|
| excavate | packet (map) + unit merge (reduce) | the packet's fragment content (5 sections) |
| interpret | lens (anomalies / knowledge / architecture) | the lens's artifact content |
| specify | one unit's spec set | the unit's spec files' content |
| verify | claim batch (+ consensus verifiers) | verdicts (per claim: proven / refuted + why) |

**ONLY these four phases fan out.** `init`, `survey`, `questions`, `status`,
`site` and `run` are single-context: the orchestrator runs them ITSELF and
NEVER dispatches them to a worker. Delegating a whole phase like `survey` to a
worker is a mistake - and a fatal one on a read-only host, where the worker
cannot create the files the phase must produce.

**A worker NEVER has side effects - regardless of host** (the one exception
being the capability probe below, whose entire job is to try). A worker only
READS, ANALYZES, and RETURNS content. It NEVER creates/edits files, runs
scripts or lints (`packets.sh`, `lint.sh`, `checkpoint.sh`, ...), updates
`state.json`, or commits. Those are the ORCHESTRATOR's steps, done after the
worker returns. If you are about to tell a worker to "create file X", "run the
coverage lint", "update state.json" or "checkpoint", STOP: that is the
orchestrator's job, and a read-only worker (e.g. Vibe's `explore`) simply
cannot do it - it will return a summary and nothing lands on disk. A worker
prompt asks only: "read <inputs>, analyze <task>, RETURN <the content>".

**And the ORCHESTRATOR does not write phase status either.** Workers return
content, the orchestrator writes artifacts, and `scripts/*/checkpoint.*`
writes `state.json phases.*` - status, checkpoint sha and every `claims_*`
counter - after running that phase's gate. The orchestrator's own `completed`
is the last unguarded assertion in the pipeline; 0.5 removes it. See
`references/output-layout.md#state.json`.

## Two capabilities, kept separate

A host's fan-out has two independent capabilities - do NOT conflate them:

1. **Spawn** - can you start independent sub-tasks that run in their OWN
   fresh context? (a task/agent/subagent tool, a parallel-dispatch API,
   spawning worker sessions...)
2. **Write-back** - can those sub-tasks themselves WRITE to disk, or are they
   read-only (they can only RETURN a result to you)?

Many hosts have (1) but not (2) - their subagents are read-only. That is
fine: read-only workers still deliver the two things that matter most - a
fresh context for the heavy reads, and independence (a worker that never saw
the generator's prose can genuinely refute). The orchestrator just persists
what they return.

## Config

`analysis.subagents`: `auto` (default) | `rw` | `ro` | `off`.
(`on` from older configs is accepted as an alias for `ro`.)

**The capability is MEASURED, not configured.** `auto`, `rw` and `ro` all
resolve the same way - through the probe below - and write-back proven on the
host wins: a measured capability outranks a configured preference. The three
values differ only in what they say about intent; `off` is the one value that
changes the outcome (always sequential, no probe).

This changed in 0.6. Before, `ro` capped the mode to read-only everywhere so
that every fan-out host behaved identically and a benchmark measured the model
rather than the host. That comparability now has one explicit cost: two hosts
with different write-back capabilities run in different modes. When a
benchmark needs identical execution across hosts, pin it with `off`
(sequential everywhere) or compare only runs whose recorded
`capabilities.mode` matches - `state.json` and `ledger/probe-result.json`
both carry it, so the comparison is checkable rather than assumed.

## Capability probe: measure it, do not introspect

"Can my subagents write files?" is a question a model answers from its own
documentation, and it gets it wrong in both directions - a read-only worker
returns a confident summary while nothing lands on disk; a write-capable host
spends a whole pipeline in the more expensive mode. **One dispatched worker
settles it in seconds, so the probe is MANDATORY** (once per workspace, at the
start of `run` or of the first fan-out phase; skipped only for
`subagents: off`).

```
.specify/extensions/retrospec/scripts/bash/probe.sh arm      # or powershell/probe.ps1
```

`arm` prints a one-shot token and the exact worker prompt. Dispatch **one**
worker with that prompt - this is the single case where a worker is allowed a
side effect, and it writes nothing but the probe file - then:

```
.specify/extensions/retrospec/scripts/bash/probe.sh check --returned "<the worker's result>"
# no spawn primitive on this host at all:
.specify/extensions/retrospec/scripts/bash/probe.sh check --no-spawn
```

| Evidence | Resolved mode | Exit |
|---|---|---|
| the token is ON DISK | **`subagents-rw`** | 0 |
| the worker RETURNED the token, nothing on disk | **`subagents-ro`** | 0 |
| `--no-spawn` (host has no spawn primitive) | `sequential` + WARN LOUDLY | 0 |
| neither on disk nor returned | **ASK THE USER** | 3 |
| a subscription CLI wrote the token (`probe.sh cli`) | **`cli-worker`** | 0 |

`check` records the outcome in `retrospec/ledger/probe-result.json` (the
ledger is script-computed by design) and deletes the probe directory.

**Exit 3 is the one case that asks a question.** An inconclusive probe means
the capability could not be measured - the spawn call errored, the worker
returned nothing, the harness swallowed the write - and guessing is exactly
what the probe exists to replace. Ask the user which mode to run
(`subagents-rw` / `subagents-ro` / `sequential`), then persist the answer:

```
.specify/extensions/retrospec/scripts/bash/probe.sh record --mode subagents-ro --source user
```

This is the only interactive stop in an otherwise autonomous pipeline, and it
happens at most once per workspace. On a host that cannot ask a human either,
fall back to `sequential` and WARN LOUDLY - never assume write-back.

Then RECORD the resolved mode in `state.json` under the CURRENT phase:
`"execution_mode": "subagents-rw" | "subagents-ro" | "sequential"` plus a
short `"execution_mode_reason"` quoting the probe's reason. Re-probing is not
needed while `probe-result.json` carries a mode: read it
(`probe.sh show`) and reuse it.

WARN LOUDLY = say it in the report and in `execution_mode_reason` ("this host
exposes no spawn primitive; ran <phase> in one context - work is NOT
parallelized, no independent review, the orchestrator carries every item"). A
degraded mode never hard-stops the pipeline; it makes the degradation
impossible to miss.

## The one exception: work that REQUIRES write-back

Degrading loudly is the rule for every phase but one. The substrate's semantic
passes (Passes 2 and 3, `substrate-pipeline.md`) **refuse to run** without a
write-capable mode:

```
.specify/extensions/retrospec/scripts/bash/probe.sh require-write --for "the substrate semantic passes"
# exit 0 -> subagents-rw or cli-worker, proceed
# exit 4 -> refuse
```

This is deliberate, and it is a different judgement from the one above.
Elsewhere, `subagents-ro` costs context and `sequential` costs parallelism -
the work still gets done, just worse. Here it does not: these passes fan out
over hundreds of packets, and funnelling every answer back through the
orchestrator's context overflows it and silently truncates the analysis. A
substrate that quietly covers half the documents is worse than one that says
it covered none, because nothing downstream can tell the difference.

### `cli-worker` - the way out for a host with read-only subagents

A host whose subagents cannot write files is not a dead end. Most assistants
ship a one-shot command that bills against the same subscription:

| Assistant | Shape |
|---|---|
| Mistral Vibe | `vibe -m "<prompt>"` |
| Claude Code | `claude -p "<prompt>"` |
| Codex | `codex exec "<prompt>"` |

If one of those can read a brief and write a file, it is a perfectly good
worker. **ASK THE USER for it - never invent or guess the command.** Only they
know which assistant they pay for and how it is invoked on their machine.
Then measure it, exactly like every other capability here:

```
.specify/extensions/retrospec/scripts/bash/probe.sh cli \
  --command 'vibe -m "Follow the instructions in {brief}"'
```

`{brief}` and `{out}` are substituted per packet. The probe runs the command
for real on a throwaway brief and records `cli-worker` **only if the token
reaches disk** - a command that merely claims success is rejected. Packets
then run through it with `parse.sh dispatch --kind <kind>`.

If the user has no such CLI, set `substrate.semantic: off`, state in the
report that the graph now covers code structure only, and continue. That is a
recorded decision with a visible cost - which is the whole difference from
degrading silently.

## subagents-ro mode - workers return, orchestrator is a scribe

Dispatch items whose dependencies are satisfied in parallel to fresh-context
read-only workers, using YOUR harness's spawn primitive. Each worker:

- receives ONLY its item's inputs plus the PATHS of the references it needs
  (never whole artifacts of other items);
- does the heavy reading/analysis IN ITS OWN context (this is what keeps the
  orchestrator small and gives an independent view);
- RETURNS its output as its result - the distilled artifact/fragment/verdict
  content itself (not a path), which is far smaller than the source it read.

The orchestrator then acts as a **scribe**:

- it WRITES each returned output to its target path **verbatim**, and
  **flush-and-forgets** it (persist immediately, drop from working context;
  compact the transcript if the harness allows);
- it does **NOT re-analyze, re-judge, summarize, or "improve"** what a worker
  returned. Re-interpreting a returned verdict or fragment destroys the
  independence the fan-out bought - especially in verify, where the
  orchestrator wrote the claims and must not grade its own homework. The
  orchestrator only persists, verifies the file exists, and moves on.

## subagents-rw mode (whenever the probe proves it) - workers persist

Same dispatch, but workers WRITE their own outputs to disk and return ONE
line (paths + a count). The orchestrator never sees the content, so this is
the most context-efficient mode, and since 0.6 it is the mode any host that
passes the write-back probe runs in. Everything else (small prompts, no
cross-worker content, parallel dependency order) is identical.

One consequence to keep in mind: a `rw` worker writes the artifact itself, so
nothing has re-read it before the phase's lint runs. That is exactly what the
gate is for - the checkpoint reads the files on disk, not the worker's
one-line report.

## sequential mode (fallback)

Do the same work yourself, one item at a time, in dependency order, same
protocol. No fresh context per item, so this path can overflow - the
guardrail is MANDATORY:

- **One item at a time, write-as-you-go.** An item's outputs MUST be on disk
  before you start the next; drop its source from working context once
  written (re-read targeted spans later if needed). Never hold two items'
  source at once.
- **Windowed reads required even for un-flagged files.** Any file that would
  push the running context past `analysis.session_budget_tokens` is read in
  windows (see `excavation-protocol.md`, "Windowed reads").
- **Intermediate checkpoint after each item** of a multi-item phase, not only
  at phase end, so a stop mid-phase never re-does finished items.

## Resume (all modes)

An item is done when its outputs exist on disk (and pass the phase's lint
where applicable). Re-running the phase SKIPS done items - an interruption
never loses finished work.
